"""Ränder: Reglergrenzen beider Welten, Schwellen 50 % und 99 %, Vorsprung 0, Zählerstände, Permalink mit unsinnigen Werten."""

import numpy as np
import pytest

import blf_constants as C
import blf_evaluation as E
import blf_lauf as L
import blf_presets as P
import blf_schwelle as S


@pytest.mark.parametrize("q", [C.Q_STUFEN["tiger"][0], C.Q_STUFEN["tiger"][-1]])
def test_reglergrenzen_tiger(q):
    d = E.tiger_daten(q)
    assert d["v_stern"] - d["v_blind"] > C.D_MINDEST               # der verfehlte Anteil ist an beiden Rändern definiert
    assert 1 <= d["n_stern"] <= C.VORSPRUNG_BILD                    # der beste Vorsprung liegt im Bild
    for urteil in E.urteile_tiger(d):
        assert urteil[0] in ("success", "info", "warning") and urteil[1]


@pytest.mark.parametrize("q", [C.Q_STUFEN["gang"][0], C.Q_STUFEN["gang"][-1]])
def test_reglergrenzen_gang(q):
    d = E.gang_daten(q)
    assert d["v_stern"] - d["v_blind"] > C.D_MINDEST
    assert d["bereiche"] and all(0.5 <= a <= b <= 0.99 for a, b in d["bereiche"])
    assert E.wert_bei(d, 0.5) == d["kurve"][0] and E.wert_bei(d, 0.99) == d["kurve"][-1]


def test_vorsprung_null_oeffnet_sofort_eine_zufaellige_tuer():
    pr = S.pol_tiger(0.85, 0)(np.array([[0.5, 0.5]]))
    assert pr.tolist() == [[0.0, 0.5, 0.5]]
    assert S.kette_tiger(0.85, 0) == pytest.approx(-900)


def test_schwelle_ist_inklusiv():
    pol = S.pol_gang(0.5)
    pr = pol(np.array([[0.0, 0.25, 0.25, 0.5], [0.0, 0.3, 0.2001, 0.4999]]))
    assert pr[0].tolist() == [0, 0, 1] and pr[1].tolist() == [0, 1, 0]
    assert S.pol_tiger(0.85, 2)(np.array([[1 - 289 / 298, 289 / 298]]))[0].tolist() == [0, 1, 0]


def test_bester_bereich_bei_zwei_inseln_und_nur_einem_punkt():
    oben, bereiche, mitte = S.bester_bereich([0.5, 0.6, 0.7, 0.8, 0.9], [1.0, 3.0, 2.0, 3.0, 3.0])
    assert oben == 3.0 and bereiche == [(0.6, 0.6), (0.8, 0.9)] and mitte == 0.9
    assert S.bester_bereich([0.5], [1.0]) == (1.0, [(0.5, 0.5)], 0.5)


def test_erster_schritt_ohne_meldung_und_nach_dem_oeffnen_keine_mit_aussage():
    d = L.lauf("tiger", 0.85, 2, 3)
    m = L.meldungen("tiger", d)
    assert m[0] is None
    for t in range(1, len(d["a"])):
        assert (m[t] is None) == (d["a"][t - 1] != 0)
    g = L.meldungen("gang", L.lauf("gang", 0.9, 0.92, 3))
    assert g[0] is None and all(x is not None for x in g[1:])


@pytest.mark.parametrize("wert,erwartet", [("0.7", 0.7), ("7", 0.99), ("-1", 0.6), ("0.875", 0.85)])
def test_guete_rastet_ein(wert, erwartet):
    assert P.SETTING_SPECS["q_tiger"].caster(wert) == erwartet


@pytest.mark.parametrize("wert,erwartet", [("999", C.SEED_MAX), ("-5", C.SEED_MIN), ("7.4", 7)])
def test_seed_wird_begrenzt(wert, erwartet):
    assert P.SETTING_SPECS["seed"].caster(wert) == erwartet


@pytest.mark.parametrize("key", ["welt", "q_tiger", "q_gang", "seed"])
def test_unlesbares_wird_abgelehnt(key):
    with pytest.raises(ValueError):
        P.SETTING_SPECS[key].caster("nan" if key != "welt" else "nix")
