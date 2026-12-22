"""Unabhängige Rechenwege gegen Kern und Demo: Filter gegen Vollaufzählung der Zustandswege (Brüche), Handzahlen, Tiger-Optimum auf dem
Zählergitter, Schwellenregeln gegen eigene Simulation und gegen eigene Gleichungssysteme in Brüchen."""

from fractions import Fraction as F
from itertools import product

import numpy as np
import pytest

import blf_lauf as L
import blf_schwelle as S
import rw_pomdp as M
import rw_rng as rng

Q = F(17, 20)


# ------------------------------------------------------------------ Filter

def _p_obs(a, s2, o):
    return (Q if o == s2 else 1 - Q) if a == 0 else F(1, 2)


def _p_uebergang(a, s, s2):
    return F(int(s == s2)) if a == 0 else F(1, 2)


def _aufzaehlen(folge):
    """P(Tiger rechts) nach den Paaren (a, o) durch Aufzählung aller Zustandswege."""
    tot = [F(0), F(0)]
    for weg in product((0, 1), repeat=len(folge) + 1):
        p = F(1, 2)
        for t, (a, o) in enumerate(folge):
            p *= _p_uebergang(a, weg[t], weg[t + 1]) * _p_obs(a, weg[t + 1], o)
        tot[weg[-1]] += p
    return tot[1] / (tot[0] + tot[1])


def test_filter_gegen_vollaufzaehlung():
    P = M.tiger()
    paare = ((0, 0), (0, 1), (1, 0), (2, 1))
    anzahl = 0
    for laenge in range(1, 5):
        for folge in product(paare, repeat=laenge):
            assert float(M.belief_folge(P, folge)[-1][1]) == pytest.approx(float(_aufzaehlen(folge)), abs=1e-12)
            anzahl += 1
    assert anzahl == 4 + 16 + 64 + 256


def test_handzahlen_tiger_belief():
    assert _aufzaehlen([(0, 1)]) == Q
    assert _aufzaehlen([(0, 1), (0, 1)]) == F(289, 298)
    assert _aufzaehlen([(0, 1), (0, 1), (0, 0)]) == Q          # zwei entgegengesetzte Meldungen heben sich auf
    assert S.b_n(float(Q), 2) == pytest.approx(289 / 298, abs=1e-12)


def test_handzahlen_gang_belief():
    """Zweimal „rechts“ mit den Meldungen Stirnwand, Regalgang (q = 9/10, Bewegung mit 9/10)."""
    def rechts(b):
        n = [F(0)] * 4
        for s in range(4):
            n[min(s + 1, 3)] += F(9, 10) * b[s]
            n[s] += F(1, 10) * b[s]
        return n

    def meldung(b, stirn):
        w = [b[s] * (F(9, 10) if (s in (0, 3)) == stirn else F(1, 10)) for s in range(4)]
        return [x / sum(w) for x in w]

    v1 = rechts([F(1, 4)] * 4)
    assert v1 == [F(1, 40), F(1, 4), F(1, 4), F(19, 40)]
    b1 = meldung(v1, True)
    assert b1 == [F(9, 200), F(1, 20), F(1, 20), F(171, 200)]
    v2 = rechts(b1)
    assert v2 == [F(9, 2000), F(91, 2000), F(1, 20), F(9, 10)]          # P(Zielzelle) vorher 0,9
    b2 = meldung(v2, False)
    assert b2 == [F(1, 392), F(13, 56), F(25, 98), F(25, 49)]
    kern = M.belief_folge(M.gang(), [(1, 0), (1, 1)])[-1]
    assert kern == pytest.approx([float(x) for x in b2], abs=1e-12)


# ------------------------------------------------------------------ Schwellenregel Tiger

def _bruch_loesen(A, r):
    n = len(r)
    T = [row[:] + [r[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = next(k for k in range(i, n) if T[k][i] != 0)
        T[i], T[p] = T[p], T[i]
        T[i] = [x / T[i][i] for x in T[i]]
        for k in range(n):
            if k != i and T[k][i] != 0:
                T[k] = [x - T[k][i] * y for x, y in zip(T[k], T[i])]
    return [T[i][n] for i in range(n)]


def _wert_bruch(q, n):
    g = F(19, 20)
    ks = list(range(-n, n + 1))
    A = [[F(int(i == j)) for j in range(len(ks))] for i in range(len(ks))]
    r = [F(0)] * len(ks)
    for i, k in enumerate(ks):
        bk = 1 / (1 + ((1 - q) / q) ** k)
        if abs(k) == n:
            sicher = max(bk, 1 - bk)
            r[i] = 10 * sicher - 100 * (1 - sicher)
            A[i][n] -= g
        else:
            pr = bk * q + (1 - bk) * (1 - q)
            r[i] = F(-1)
            A[i][i + 1] -= g * pr
            A[i][i - 1] -= g * (1 - pr)
    return _bruch_loesen(A, r)[n]


def test_schwellenregel_tiger_in_bruechen():
    assert _wert_bruch(Q, 1) == F(-2870, 39)                     # nach jeder Meldung öffnen
    assert _wert_bruch(Q, 2) == F(4063900, 209789)               # Vorsprung 2
    for n in (1, 2, 3, 5):
        assert S.kette_tiger(float(Q), n) == pytest.approx(float(_wert_bruch(Q, n)), abs=1e-9)


@pytest.mark.parametrize("q", [0.6, 0.7, 0.85, 0.9, 0.99])
def test_kette_gleich_bewertung_des_kerns(q):
    """Zweiter Weg für die Regelwerte: die Regler-Bewertung des Kerns auf dem Belief."""
    P = M.tiger(q)
    for n in (1, 2, 3):
        v = M.wert_politik(P, S.pol_tiger(q, n), aufloesung=1e-7)
        assert v == pytest.approx(S.kette_tiger(q, n), abs=1e-6)


@pytest.mark.parametrize("q", [0.6, 0.85, 0.95])
def test_optimum_tiger_auf_dem_zaehlergitter(q):
    """V* unabhängig vom Kern: Wertiteration über die Zählerstände -K..K (Öffnen setzt auf 0 zurück)."""
    K = 40
    k = np.arange(-K, K + 1)
    b = 1.0 / (1.0 + ((1 - q) / q) ** k.astype(float))
    pr = b * q + (1 - b) * (1 - q)                               # P(nächste Meldung "hört rechts")
    hoch, tief = np.minimum(k + K + 1, 2 * K), np.maximum(k + K - 1, 0)
    V = np.zeros(2 * K + 1)
    for _ in range(900):
        hoeren = -1 + 0.95 * (pr * V[hoch] + (1 - pr) * V[tief])
        oeffnen = np.maximum(10 * b - 100 * (1 - b), 10 * (1 - b) - 100 * b) + 0.95 * V[K]
        V = np.maximum(hoeren, oeffnen)
    assert V[K] == pytest.approx(S.loese(M.tiger(q)).wert(), abs=2e-4)


# ------------------------------------------------------------------ Schwellenregel Gang: eigene Simulation

def _simuliere_gang(s, q, seed, n=20_000, h=200):
    p = 0.1
    T = np.zeros((3, 4, 4))
    for z in range(4):
        T[0, z, max(z - 1, 0)] += 1 - p
        T[0, z, z] += p
        T[1, z, min(z + 1, 3)] += 1 - p
        T[1, z, z] += p
        T[2, z, z] = 1
    T[2, 3, :] = 0.25
    p_stirn = np.array([q, 1 - q, 1 - q, q])
    R = np.tile([-1.0, -1.0, -30.0], (4, 1))
    R[3, 2] = 10
    ep = np.arange(n)
    z = np.minimum((rng.uniform(seed, 70, 0, ep) * 4).astype(int), 3)
    B = np.full((n, 4), 0.25)
    ertrag, disk = np.zeros(n), 1.0
    for t in range(h):
        a = np.where(B[:, 3] >= s - 1e-12, 2, 1)
        ertrag += disk * R[z, a]
        disk *= 0.95
        z = np.minimum((rng.uniform(seed, 71, 0, ep * h + t)[:, None] >= np.cumsum(T[a, z], axis=1)).sum(1), 3)
        meld = (rng.uniform(seed, 72, 0, ep * h + t) >= p_stirn[z]).astype(int)          # 0 Stirnwand, 1 Regalgang
        for act in (1, 2):
            w = a == act
            v = B[w] @ T[act] * np.where(meld[w, None] == 0, p_stirn[None, :], 1 - p_stirn[None, :])
            B[w] = v / v.sum(1, keepdims=True)
    return ertrag.mean(), ertrag.std(ddof=1) / np.sqrt(n)


@pytest.mark.parametrize("s", [0.5, 0.92, 0.99])
def test_schwellenregel_gang_gegen_simulation(s):
    v = M.wert_politik(M.gang(), S.pol_gang(s))
    mittel, se = _simuliere_gang(s, 0.9, seed=4711)
    assert abs(mittel - v) < 3 * se + 0.01


# ------------------------------------------------------------------ Lauf: feste Referenz (Bitgleichheit)

REFERENZ = {                                                     # (Aktionen, Meldungen) eines Laufs mit 30 Schritten
    ("tiger", 0.85, 2, 3): ("002000010020000200100200002002", "000101110011000011100110001000"),
    ("gang", 0.9, 0.92, 3): ("111121121111121121121112111112", "011000001111010000001000011100"),
}


@pytest.mark.parametrize("schluessel", list(REFERENZ))
def test_lauf_bitgleich(schluessel):
    welt, q, schwelle, seed = schluessel
    d = L.lauf(welt, q, schwelle, seed)
    assert ("".join(str(int(x)) for x in d["a"]), "".join(str(int(x)) for x in d["o"])) == REFERENZ[schluessel]
