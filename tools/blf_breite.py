"""Breite: wie gut ist "handle, sobald du sicher genug bist" außerhalb der beiden Welten der App? Schreibt `daten/blf_breite.json`.

A) 200 zufällige Tiger (Dauerbetrieb): beste Zählerstand-Regel (n = 0 bis 40, dazu "nie öffnen") gegen Belief-optimal.
B) 81 Gang-Varianten mit Ziel an der Wand: "rechts, bis P(Zielzelle) >= s, dann abliefern", 14 Schwellen s, gegen Belief-optimal und blind.
C) Für die drei Varianten mit dem größten verfehlten Anteil ein feines Raster s = 0,90 bis 0,995 in Schritten von 0,005.

Gelöst heißt: die exakte Lösung konvergiert innerhalb der Rechengrenze (höchstens MAX_VEKTOREN Vektoren und höchstens 40 mal so viele in einer
Zwischenmenge, hier 24 000). Diese Grenzen hängen nicht am Rechner; die Zeitgrenze ist nur ein Notanker.

Aufruf: `python tools/blf_breite.py`. Vorhandene Einträge in der JSON bleiben stehen, gerechnet wird nur Fehlendes (und das feine Raster); ein
Abbruch lässt sich so fortsetzen. Für eine volle Neurechnung vorher `daten/blf_breite.json` löschen (auf dem Entwicklungsrechner gut 20 Minuten)."""

import os
import sys

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

ORDNER = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ORDNER))

import blf_schwelle as S  # noqa: E402
import rw_pomdp as M  # noqa: E402
import rw_rng as rng  # noqa: E402

ZIEL = ORDNER / "daten" / "blf_breite.json"
SEED_TIGER, STROM_TIGER = 777011, 50
ANZAHL_TIGER = 200
N_MAX = 40
SS = (0.5, 0.6, 0.7, 0.75, 0.8, 0.84, 0.86, 0.88, 0.9, 0.92, 0.94, 0.96, 0.98, 0.99)
SS_FEIN = tuple(round(0.9 + 0.005 * i, 3) for i in range(20))
VARIANTEN = tuple((n, p, fehl, q) for n in (3, 4, 5) for p in (0.0, 0.1, 0.3) for fehl in (-10.0, -30.0, -100.0) for q in (0.8, 0.9, 1.0))
MAX_VEKTOREN, MAX_SEK, MAX_KNOTEN = 600, 300, 30_000


def zufalls_tiger(i):
    """q in [0,5; 1], c logarithmisch in [0,05; 20], Strafe in [-200; -20], Gewinn in [5; 30]."""
    u = rng.uniform(SEED_TIGER, STROM_TIGER, i, [0, 1, 2, 3])
    return float(0.5 + 0.5 * u[0]), float(0.05 * (20 / 0.05) ** u[1]), float(-20 - 180 * u[2]), float(5 + 25 * u[3])


def tiger_fall(i):
    q, c, strafe, gewinn = zufalls_tiger(i)
    L = M.loese(M.tiger(q, c, gewinn=gewinn, strafe=strafe), max_sek=MAX_SEK)
    if not L.ok:
        return dict(i=i, ok=False)
    n, wert = S.bester_vorsprung(q, N_MAX, c=c, gewinn=gewinn, strafe=strafe)
    nie = -c / (1 - 0.95)                                        # nie öffnen, immer hören
    best_n = None if nie >= wert - 1e-9 else n
    return dict(i=i, ok=True, q=round(q, 6), c=round(c, 6), strafe=round(strafe, 4), gewinn=round(gewinn, 4), n=best_n,
                v_stern=round(L.wert(), 6), v_regel=round(max(wert, nie), 6))


def gang_fall(nummer, schwellen=SS):
    n, p, fehl, q = VARIANTEN[nummer]
    P = M.gang(n=n, ziel=n - 1, q=q, p=p, fehl=fehl)
    out = dict(nr=nummer, n=n, p=p, fehl=fehl, q=q)
    L = M.loese(P, max_sek=MAX_SEK, max_vektoren=MAX_VEKTOREN)
    if not L.ok:
        return dict(out, ok=False)
    _, anteile = M.wert_politik(P, L.politik, anteile=True, max_knoten=MAX_KNOTEN)
    w = ertraege(nummer, schwellen)
    i = max(range(len(w)), key=lambda k: w[k])
    return dict(out, ok=True, v_stern=round(L.wert(), 6), v_blind=round(M.wert_blind(P), 6), s_beste=schwellen[i], v_regel=round(w[i], 6),
                anteil_links=round(float(anteile[0]), 6), w=[round(x, 6) for x in w])


def ertraege(nummer, schwellen=SS):
    """Ertrag der Schwellenregel für jedes s (ohne die exakte Lösung)."""
    n, p, fehl, q = VARIANTEN[nummer]
    P = M.gang(n=n, ziel=n - 1, q=q, p=p, fehl=fehl)
    return [M.wert_politik(P, S.pol_gang(s, n - 1), max_knoten=MAX_KNOTEN) for s in schwellen]


def fein_fall(nummer):
    n, p, fehl, q = VARIANTEN[nummer]
    P = M.gang(n=n, ziel=n - 1, q=q, p=p, fehl=fehl)
    w = [M.wert_politik(P, S.pol_gang(s, n - 1), max_knoten=MAX_KNOTEN) for s in SS_FEIN]
    i = max(range(len(w)), key=lambda k: w[k])
    return dict(nr=nummer, s_beste=SS_FEIN[i], v_regel=round(w[i], 6))


def verfehlt(e):
    return (e["v_stern"] - e["v_regel"]) / (e["v_stern"] - e["v_blind"])


def groesste_drei(gang):
    nutz = [e for e in gang if e["ok"] and e["v_stern"] - e["v_blind"] > 1.0]
    return [e["nr"] for e in sorted(nutz, key=verfehlt, reverse=True)[:3]]


def speichern(daten):
    ZIEL.parent.mkdir(exist_ok=True)
    tmp = ZIEL.with_suffix(".tmp")
    tmp.write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    tmp.replace(ZIEL)


def main():
    t0 = time.time()
    daten = json.loads(ZIEL.read_text(encoding="utf-8")) if ZIEL.exists() else dict(tiger=[], gang=[], fein=[])
    daten["grenzen"] = dict(max_vektoren=MAX_VEKTOREN, seed_tiger=SEED_TIGER, strom_tiger=STROM_TIGER, s=list(SS), s_fein=list(SS_FEIN))
    for i in range(len(daten["tiger"]), ANZAHL_TIGER):
        daten["tiger"].append(tiger_fall(i))
        if i % 20 == 19:
            speichern(daten)
            print(f"Tiger {i + 1} nach {time.time() - t0:.0f} s", flush=True)
    speichern(daten)
    for nr in range(len(daten["gang"]), len(VARIANTEN)):
        ts = time.time()
        daten["gang"].append(gang_fall(nr))
        speichern(daten)
        print(f"Gang {nr} {VARIANTEN[nr]} ok={daten['gang'][-1]['ok']} {time.time() - ts:.0f} s (gesamt {time.time() - t0:.0f} s)", flush=True)
    for e in daten["gang"]:                                      # Erträge je s nachtragen, falls sie in der JSON noch fehlen
        if e["ok"] and "w" not in e:
            e["w"] = [round(x, 6) for x in ertraege(e["nr"])]
            speichern(daten)
    daten["fein"] = [fein_fall(nr) for nr in groesste_drei(daten["gang"])]
    speichern(daten)
    print(f"fertig nach {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
