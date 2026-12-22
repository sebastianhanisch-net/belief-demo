"""Ein Lauf zum Anschauen (Reiter 2): die Schwellenregel auf dem Belief, Schritt für Schritt. Der Zufall kommt aus SplitMix64 (rw_rng), ein Lauf
ist mit seinem Zufalls-Seed bitgenau wiederholbar. Aus Läufen wird nie ein Ertrag berechnet."""

import blf_constants as C
import blf_schwelle as S
import rw_pomdp as M

MELDUNG_KURZ = {"tiger": ("L", "R"), "gang": ("S", "G")}
MELDUNG_NAMEN = {"tiger": ("hört links", "hört rechts"), "gang": ("Stirnwand", "Regalgang")}
AKTION_KURZ = {"tiger": ("H", "◀", "▶"), "gang": ("←", "→", "▼")}
AKTION_NAMEN = {"tiger": ("hören", "links öffnen", "rechts öffnen"), "gang": ("links", "rechts", "abliefern")}
ZUSTAND_NAMEN = {"tiger": ("Tiger links", "Tiger rechts"), "gang": ("Zelle 0", "Zelle 1", "Zelle 2", "Zelle 3")}
OHNE = "–"                                       # keine Meldung (Start) oder eine ohne Aussage (nach dem Öffnen)


def welt_modell(welt, q):
    return M.tiger(q) if welt == "tiger" else M.gang(q=q)


def lauf(welt, q, schwelle, seed, schritte=C.SCHRITTE_LAUF):
    """schwelle: beim Tiger der nötige Vorsprung n, im Gang die Schwelle s. Rückgabe: Felder a, o, r (je `schritte`), s und b (je `schritte` + 1)."""
    pol = S.pol_tiger(q, int(schwelle)) if welt == "tiger" else S.pol_gang(float(schwelle))
    return M.lauf(welt_modell(welt, q), pol, schritte, seed=int(seed))


def meldungen(welt, d):
    """Je Entscheidung t die Meldung, die davor ankam: Index oder None (Start; beim Tiger auch nach dem Öffnen, dann sagt sie nichts)."""
    out = [None]
    for t in range(1, len(d["a"])):
        stumm = welt == "tiger" and d["a"][t - 1] != 0
        out.append(None if stumm else int(d["o"][t - 1]))
    return out


def bericht(welt, d):
    """(Zahl der Versuche, davon richtig): Öffnungen beim Tiger, Ablieferungen im Gang."""
    versuche = d["a"] != 0 if welt == "tiger" else d["a"] == 2
    return int(versuche.sum()), int((d["r"][versuche] == C.GEWINN).sum())


def bericht_text(welt, d):
    """Ein Satz unter dem Bild: wie oft in diesem Lauf gehandelt wurde und wie oft richtig."""
    versuche, richtig = bericht(welt, d)
    if versuche == 0:
        return f"In diesem Lauf wurde in {len(d['a'])} Schritten nie {'geöffnet' if welt == 'tiger' else 'abgeliefert'}."
    if welt == "tiger":
        return f"In diesem Lauf: {versuche}-mal geöffnet, davon {richtig}-mal die richtige Tür."
    return f"In diesem Lauf: {versuche}-mal abgeliefert, davon {richtig}-mal am Ziel."


def zeilen(welt, d, mit_zustand):
    """Tabelle des Laufs: je Entscheidung Schritt, letzte Meldung, Belief, Aktion (und der wahre Zustand)."""
    out = []
    for t, m in enumerate(meldungen(welt, d)):
        b = d["b"][t]
        z = {"Schritt": t + 1, "Meldung davor": OHNE if m is None else MELDUNG_NAMEN[welt][m]}
        if welt == "tiger":
            z["Belief P(Tiger rechts)"] = f"{100 * b[1]:.1f} %".replace(".", ",")
        else:
            z["Belief Zellen 0 bis 3"] = " / ".join(f"{100 * x:.0f}" for x in b) + " %"
        z["Aktion"] = AKTION_NAMEN[welt][int(d["a"][t])]
        if mit_zustand:
            z["Wahrer Zustand"] = ZUSTAND_NAMEN[welt][int(d["s"][t])]
        out.append(z)
    return out
