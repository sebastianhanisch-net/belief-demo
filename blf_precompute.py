"""Vorrechnung: `blf_gang.json` (Gang: Ertrag über die Schwelle s, Vergleichslinien, Zahl der Beliefs) und `blf_tiger.json` (Tiger über q:
Grenze b*, nötiger Vorsprung). Neu rechnen: `python blf_precompute.py` (auf dem Entwicklungsrechner etwa vier Minuten)."""

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import json  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import blf_constants as C  # noqa: E402
import blf_schwelle as S  # noqa: E402
import rw_pomdp as M  # noqa: E402

ORDNER = Path(__file__).resolve().parent
MAX_KNOTEN = 30_000


def r(x, n=6):
    return round(float(x), n)


def ertrag_gang(P, s):
    info = {}
    v = M.wert_politik(P, S.pol_gang(s), info=info, max_knoten=MAX_KNOTEN)
    return v, info


def gang_q(q):
    P = M.gang(q=q)
    L = S.loese(P)
    _, anteile = M.wert_politik(P, L.politik, anteile=True, max_knoten=MAX_KNOTEN)
    kurve, raster = [], 0.0
    for s in C.S_BILD:
        v, info = ertrag_gang(P, s)
        kurve.append(r(v))
        raster = max(raster, info["aufloesung"])
    unten = [r(ertrag_gang(P, s)[0]) for s in C.S_UNTEN]
    return dict(q=q, v_stern=r(L.wert()), v_blind=r(M.wert_blind(P)), v_reaktiv=r(M.beste_fenster(P, 1).wert), v_mdp=r(M.wert_mdp(P)),
                anteile=[r(a) for a in anteile], kurve=kurve, unten=unten, raster=raster)


def beliefs_zaehlen(P, t_max=12, stellen=(2, 4, 6, 10)):
    """Unter der Belief-optimalen Politik: je Schritt die möglichen Vorgeschichten aus Meldungen und die verschiedenen Beliefs (gerundet).
    Bei Gleichstand wird die erste Aktion genommen."""
    L = S.loese(P)
    stufe = P.b0[None, :]
    zeilen = []
    for t in range(1, t_max + 1):
        akt = np.argmax(L.politik(stufe), axis=1)
        neu = []
        for b, a in zip(stufe, akt):
            for o in range(P.O):
                b2, po = M.belief_schritt(P, b, int(a), o)
                if po > 1e-15:
                    neu.append(b2)
        stufe = np.array(neu)
        zeilen.append(dict(t=t, vorgeschichten=len(stufe), beliefs={str(n): int(len(np.unique(np.round(stufe, n), axis=0))) for n in stellen}))
    return zeilen


def tiger_q(q):
    P = M.tiger(q)
    L = S.loese(P)
    n, wert = S.bester_vorsprung(q, nmax=80)
    return dict(q=q, b_grenze=r(S.grenze_hoeren(L)), n_stern=n, b_n=r(S.b_n(q, n)) if n else 0.5, wert_regel=r(wert), v_stern=r(L.wert()),
                v_blind=r(M.wert_blind(P)))


def main():
    t0 = time.time()
    tiger = [tiger_q(q) for q in C.Q_TABELLE]
    (ORDNER / "blf_tiger.json").write_text(json.dumps(dict(tabelle=tiger), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Tiger fertig nach {time.time() - t0:.0f} s", flush=True)
    welten = []
    for q in C.Q_STUFEN["gang"]:
        welten.append(gang_q(q))
        print(f"Gang q={q} fertig nach {time.time() - t0:.0f} s", flush=True)
    daten = dict(s=list(C.S_BILD), welten=welten, beliefs=dict(tiger=beliefs_zaehlen(M.tiger()), gang=beliefs_zaehlen(M.gang())))
    (ORDNER / "blf_gang.json").write_text(json.dumps(daten, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"fertig nach {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
