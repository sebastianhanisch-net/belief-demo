"""Eigenschaften über viele Werte: Beliefs sind Verteilungen, keine Regel schlägt das Optimum, der beste Vorsprung erreicht es, die Grenze b* bleibt
in einem engen Band, die Breitenmessung lässt sich nachrechnen."""

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

import blf_constants as C
import blf_evaluation as E
import blf_lauf as L
import blf_schwelle as S
import rw_pomdp as M

WURZEL = Path(__file__).resolve().parent.parent


def _breite_modul():
    spec = importlib.util.spec_from_file_location("blf_breite_tool", WURZEL / "tools" / "blf_breite.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def tiger_tab():
    return E.lade("blf_tiger.json")["tabelle"]


@pytest.mark.parametrize("welt,q", [("tiger", 0.6), ("tiger", 0.99), ("gang", 0.7), ("gang", 1.0)])
def test_beliefs_sind_verteilungen(welt, q):
    for seed in range(1, 8):
        d = L.lauf(welt, q, 2 if welt == "tiger" else 0.9, seed)
        assert np.allclose(d["b"].sum(axis=1), 1) and d["b"].min() >= 0
        assert len(d["a"]) == C.SCHRITTE_LAUF and len(d["b"]) == C.SCHRITTE_LAUF + 1


@pytest.mark.parametrize("q", C.Q_STUFEN["tiger"])
def test_keine_regel_schlaegt_das_optimum_und_die_beste_erreicht_es(q):
    v = S.loese(M.tiger(q)).wert()
    werte = [S.kette_tiger(q, n) for n in range(C.VORSPRUNG_SUCHE + 1)]
    assert max(werte) <= v + 1e-4
    assert S.bester_vorsprung(q)[1] == pytest.approx(v, abs=1e-4)


def test_noetiger_vorsprung_faellt_nicht_wenn_q_sinkt(tiger_tab):
    qs = [z["q"] for z in tiger_tab]
    assert qs == sorted(qs)
    ns = [z["n_stern"] for z in tiger_tab]
    assert all(a >= b for a, b in zip(ns, ns[1:]))


def test_grenze_in_einem_engen_band(tiger_tab):
    for z in tiger_tab:
        if z["q"] >= 0.6:
            assert 0.949 <= z["b_grenze"] <= 0.962, z["q"]
    for z in tiger_tab:
        # die Grenze liegt zwischen der Sicherheit mit einer Meldung weniger und der mit dem nötigen Vorsprung
        unten = S.b_n(z["q"], z["n_stern"] - 1)
        assert unten - 1e-3 < z["b_grenze"] <= z["b_n"] + 1e-3, z["q"]


@pytest.mark.parametrize("q", [0.65, 0.85, 0.97])
def test_vorgerechnete_grenze_gleich_neu_berechnet(tiger_tab, q):
    z = next(e for e in tiger_tab if e["q"] == q)
    L_ = S.loese(M.tiger(q))
    assert S.grenze_hoeren(L_) == pytest.approx(z["b_grenze"], abs=2e-3)
    assert L_.wert() == pytest.approx(z["v_stern"], abs=2e-4)


def test_zaehler_stimmt_mit_dem_filter_ueberein():
    q = 0.95                                                      # hier liegen b_7 und b_8 näher als 1e-6 beieinander
    P = M.tiger(q)
    folge = [(0, 1)] * 8 + [(0, 0)] * 3
    for t, b in enumerate(M.belief_folge(P, folge)):
        soll = min(t, 8) - max(0, t - 8)
        assert S.zaehler(b, q)[0] == soll


@pytest.mark.parametrize("q", C.Q_STUFEN["gang"])
def test_gang_kurve_nie_ueber_dem_optimum_und_die_beste_regel_nah(q):
    d = E.gang_daten(q)
    assert max(d["kurve"] + d["unten"]) <= d["v_stern"] + 2e-4
    assert (d["v_stern"] - d["v_regel"]) / (d["v_stern"] - d["v_blind"]) <= 1e-4     # verfehlter Anteil höchstens 0,0001
    assert d["anteile"][0] == 0                                   # die optimale Politik fährt nie nach links


@pytest.mark.parametrize("q", C.Q_STUFEN["gang"])
def test_gang_werte_gleich_neu_berechnet(q):
    d = E.gang_daten(q)
    P = M.gang(q=q)
    assert S.loese(P).wert() == pytest.approx(d["v_stern"], abs=2e-4)
    assert M.wert_blind(P) == pytest.approx(d["v_blind"], abs=2e-4)
    assert M.beste_fenster(P, 1).wert == pytest.approx(d["v_reaktiv"], abs=1e-6)
    for s in (0.5, 0.75, 0.9, 0.92, 0.99):
        v = M.wert_politik(P, S.pol_gang(s), max_knoten=30_000)
        assert v == pytest.approx(E.wert_bei(d, s), abs=1e-2 if q == 0.7 else 1e-3)
    for s, i in ((0.0, 0), (0.45, 45)):
        assert M.wert_politik(P, S.pol_gang(s), max_knoten=30_000) == pytest.approx(d["unten"][i], abs=1e-2 if q == 0.7 else 1e-3)


@pytest.mark.parametrize("q", C.Q_STUFEN["tiger"])
def test_reaktiv_ist_hier_so_gut_wie_blind(q):
    P = M.tiger(q)
    assert M.beste_fenster(P, 1).wert == pytest.approx(M.wert_blind(P), abs=1e-3)


def test_most_likely_state_ist_sofort_oeffnen():
    P = M.tiger(0.85)
    assert M.wert_politik(P, M.pol_mls(P)) == pytest.approx(S.kette_tiger(0.85, 0), abs=1e-6) == pytest.approx(-900, abs=1e-6)


def test_beliefs_tabelle_tiger_und_gang():
    z = E.lade("blf_gang.json")["beliefs"]
    assert [e["beliefs"]["10"] for e in z["tiger"]][3:] == [5] * 9
    assert [e["vorgeschichten"] for e in z["gang"]] == [2 ** t for t in range(1, 13)]


def test_gang_hat_nach_12_schritten_4096_verschiedene_beliefs():
    """Plattformfest über den kleinsten Abstand, nicht über eine Rundung: alle 4096 Beliefs liegen weiter als 1e-12 auseinander."""
    P = M.gang()
    L_ = S.loese(P)
    stufe = P.b0[None, :]
    for _ in range(12):
        akt = np.argmax(L_.politik(stufe), axis=1)
        stufe = np.array([M.belief_schritt(P, b, int(a), o)[0] for b, a in zip(stufe, akt) for o in range(2)])
    assert len(stufe) == 4096
    assert min(np.abs(stufe[i + 1:] - stufe[i]).max(1).min() for i in range(len(stufe) - 1)) > 1e-12


@pytest.mark.slow
def test_breite_stichprobe_tiger_neu_berechnet():
    B = _breite_modul()
    daten = json.loads((WURZEL / "daten" / "blf_breite.json").read_text(encoding="utf-8"))
    for i in range(0, B.ANZAHL_TIGER, 10):
        neu, alt = B.tiger_fall(i), daten["tiger"][i]
        assert neu["ok"] == alt["ok"] and neu["n"] == alt["n"], i
        assert neu["v_stern"] == pytest.approx(alt["v_stern"], abs=1e-3)
        assert neu["v_regel"] == pytest.approx(alt["v_regel"], abs=1e-6)


@pytest.mark.slow
def test_breite_stichprobe_gang_neu_berechnet():
    B = _breite_modul()
    daten = json.loads((WURZEL / "daten" / "blf_breite.json").read_text(encoding="utf-8"))
    kandidaten = [e["nr"] for e in daten["gang"] if e["ok"] and e["n"] == 3][::6]
    for nr in kandidaten:
        neu, alt = B.gang_fall(nr), daten["gang"][nr]
        for k in ("v_stern", "v_blind", "v_regel"):
            assert neu[k] == pytest.approx(alt[k], abs=2e-3), (nr, k)
        assert neu["w"] == pytest.approx(alt["w"], abs=2e-3), nr


@pytest.mark.slow
def test_rechengrenze_der_ungeloesten_varianten(monkeypatch):
    """"Ungelöst" heißt: mehr als 600 Vektoren oder mehr als 24 000 in einer Zwischenmenge. Nachgestellt an der schnellsten ungelösten Variante;
    der Grund steht in der Meldung des Kerns, die hier mitgeschrieben wird (die Zeitgrenze ist es nicht)."""
    B = _breite_modul()
    n, p, fehl, q = B.VARIANTEN[63]
    gruende, schritt = [], M.bellman_schritt

    def mitschreiben(*a, **k):
        try:
            return schritt(*a, **k)
        except M.Grenze as e:
            gruende.append(str(e))
            raise

    monkeypatch.setattr(M, "bellman_schritt", mitschreiben)
    loesung = M.loese(M.gang(n=n, ziel=n - 1, q=q, p=p, fehl=fehl), max_sek=B.MAX_SEK, max_vektoren=B.MAX_VEKTOREN)
    assert not loesung.ok
    if gruende:
        assert gruende[0].startswith("Kreuzsumme") and "(Obergrenze 24000)" in gruende[0]
    else:
        assert len(loesung.G) > B.MAX_VEKTOREN
