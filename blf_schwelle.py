"""Die Schwellenregeln: "handle, sobald du sicher genug bist".

Tiger: Vorsprung n = Zahl der "hört rechts"-Meldungen minus Zahl der "hört links"-Meldungen seit dem letzten Öffnen; bei |Vorsprung| >= n wird die
Gegentür geöffnet. Gang (Ziel an der Wand): rechts fahren, bis P(Zielzelle) >= s, dann abliefern.

`kette_tiger` rechnet den Ertrag der Tiger-Regel ohne den Kern als lineares Gleichungssystem über den Zählerstand. Die Politiken (`pol_tiger`,
`pol_gang`) haben die Form, die der Kern erwartet: pol(B, rest) -> Wahrscheinlichkeiten (n x A)."""

import numpy as np

import blf_constants as C
import rw_pomdp as M


def b_n(q, n):
    """Sicherheit (Wahrscheinlichkeit der gemeldeten Seite) bei n Meldungen Vorsprung."""
    return q ** n / (q ** n + (1 - q) ** n)


def kette_tiger(q, n, c=C.PREIS, gewinn=C.GEWINN, strafe=C.STRAFE, gamma=C.GAMMA):
    """Ertrag der Regel "öffne ab Vorsprung n" ab dem Start (Vorsprung 0), Dauerbetrieb. n = 0: sofort öffnen, nie hören (zufällige Tür).
    Zustände sind die Zählerstände -n .. n; nach dem Öffnen geht es bei 0 weiter."""
    if n == 0:
        return 0.5 * (gewinn + strafe) / (1 - gamma)
    ks = list(range(-n, n + 1))
    A = np.eye(len(ks))
    r = np.zeros(len(ks))
    for i, k in enumerate(ks):
        bk = 1.0 / (1.0 + ((1 - q) / q) ** k)                 # P(Tiger rechts) beim Zählerstand k
        if abs(k) == n:
            sicher = max(bk, 1 - bk)
            r[i] = gewinn * sicher + strafe * (1 - sicher)
            A[i, n] -= gamma
        else:
            p_re = bk * q + (1 - bk) * (1 - q)                # P(nächste Meldung "hört rechts")
            r[i] = -c
            A[i, i + 1] -= gamma * p_re
            A[i, i - 1] -= gamma * (1 - p_re)
    return float(np.linalg.solve(A, r)[n])


def bester_vorsprung(q, nmax=C.VORSPRUNG_SUCHE, **kw):
    """(n*, Ertrag) der besten Zählerstand-Regel unter n = 0 .. nmax (bei Gleichstand der kleinste n)."""
    werte = [kette_tiger(q, n, **kw) for n in range(nmax + 1)]
    n = int(np.argmax(werte))
    return n, werte[n]


def zaehler(B, q):
    """Zählerstand (ganze Zahl) aus Beliefs B (m, 2): b = q^k / (q^k + (1-q)^k), also k = ln(b_rechts / b_links) / ln(q / (1-q)).
    Die Entscheidung fällt auf der ganzen Zahl, nicht auf dem Gleitkomma-Belief."""
    B = np.atleast_2d(np.asarray(B, float))
    return np.rint(np.log(B[:, 1] / B[:, 0]) / np.log(q / (1 - q))).astype(int)


def pol_tiger(q, n):
    """Schwellenregel als Politik (Aktionen 0 hören, 1 links öffnen, 2 rechts öffnen)."""
    def pol(B, rest=None):
        k = zaehler(B, q)
        pr = np.zeros((len(k), 3))
        offen = np.abs(k) >= n
        pr[~offen, 0] = 1
        pr[offen & (k > 0), 1] = 1                            # Tiger wahrscheinlich rechts: links öffnen
        pr[offen & (k < 0), 2] = 1
        gleich = offen & (k == 0)                             # nur bei n = 0: beide Türen je zur Hälfte
        pr[gleich, 1] = pr[gleich, 2] = 0.5
        return pr
    return pol


def pol_gang(s, ziel=C.ZIELZELLE):
    """Schwellenregel im Gang (Aktionen 0 links, 1 rechts, 2 abliefern): rechts, bis P(Zielzelle) >= s, dann abliefern."""
    def pol(B, rest=None):
        liefern = B[:, ziel] >= s - 1e-12
        pr = np.zeros((len(B), 3))
        pr[liefern, 2] = 1
        pr[~liefern, 1] = 1
        return pr
    return pol


def grenze_hoeren(L, schritte=50):
    """Belief-Grenze b* der optimalen Politik L beim Tiger: kleinstes P(Tiger rechts) oberhalb 0,5, ab dem sie nicht mehr hört (Bisektion)."""
    lo, hi = 0.5, 1.0 - 1e-9
    for _ in range(schritte):
        m = 0.5 * (lo + hi)
        lo, hi = (m, hi) if L.politik(np.array([[1 - m, m]]))[0, 0] > 0.5 else (lo, m)
    return hi


def bester_bereich(s_werte, ertraege, tol=C.TOL_ERREICHT):
    """Die Schwellen mit dem höchsten Ertrag (bis auf tol) und daraus zusammenhängende Bereiche. Gibt (Höchstwert, [(von, bis), ...],
    mittlere Schwelle des längsten Bereichs)."""
    w = np.asarray(ertraege, float)
    oben = float(w.max())
    idx = np.flatnonzero(w >= oben - tol)
    bloecke = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
    bereiche = [(float(s_werte[b[0]]), float(s_werte[b[-1]])) for b in bloecke]
    laengster = max(bloecke, key=len)
    return oben, bereiche, float(s_werte[laengster[len(laengster) // 2]])


def loese(P):
    """Belief-optimal im Dauerbetrieb; nicht fertig wird gemeldet statt still benutzt."""
    L = M.loese(P, max_sek=300)
    if not L.ok:
        raise M.Grenze(f"{P.name}: nicht konvergiert (Schranke {L.schranke:.3g})")
    return L
