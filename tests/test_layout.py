"""Layout: fester Kopf, Schnellstart oben in der Seitenleiste, aktives Preset hervorgehoben. Ein Preset legt Welt, Sensorgüte und Zufalls-Seed fest; der
Haken für den wahren Zustand ist Anzeige und gehört nicht dazu."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import blf_constants as C

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app() -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _typen(at) -> dict:
    return {b.label: b.proto.type for b in at.sidebar.button if b.label in C.PRESETS}


def _aktive(at):
    return [n for n, typ in _typen(at).items() if typ == "primary"]


def test_presets_stehen_in_der_seitenleiste_und_nicht_im_hauptbereich():
    at = _app()
    assert [b.label for b in at.sidebar.button][: len(C.PRESETS)] == list(C.PRESETS)
    assert not [b for b in at.main.button if b.label in C.PRESETS]


def test_titel_steht_im_festen_kopf():
    at = _app()
    assert "st-key-kopf" in " ".join(h.proto.body for h in at.get("html"))
    assert at.title[0].value


def test_regler_der_seitenleiste_sind_welt_und_guete():
    at = _app()
    assert [w.key for w in at.sidebar.radio] == ["welt"] and [w.key for w in at.sidebar.select_slider] == ["w_q_tiger"]
    assert not at.sidebar.slider and not at.sidebar.toggle


def test_beim_start_ist_genau_das_standard_preset_hervorgehoben():
    assert _aktive(_app()) == [next(iter(C.PRESETS))]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_angeklicktes_preset_ist_hervorgehoben_und_setzt_seine_werte(name):
    at = _app()
    at.slider(key="seed").set_value(17).run()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    assert at.slider(key="seed").value == C.SEED_STANDARD
    assert _aktive(at) == [name]
    at.run()
    assert _aktive(at) == [name]


def test_jede_aenderung_hebt_die_hervorhebung_auf():
    at = _app()
    at.sidebar.select_slider(key="w_q_tiger").set_value(0.9).run()
    assert _aktive(at) == []
    at = _app()
    at.slider(key="seed").set_value(9).run()
    assert _aktive(at) == []
    at = _app()
    at.sidebar.radio(key="welt").set_value("gang").run()
    assert _aktive(at) == ["Gang, Standard (0,9)"]                  # Gang mit Standardwerten ist selbst ein Preset
    at.sidebar.select_slider(key="w_q_gang").set_value(0.7).run()
    assert _aktive(at) == []


def test_der_haken_laesst_das_preset_markiert():
    at = _app()
    at.toggle(key="zeige_wahr").set_value(True).run()
    assert _aktive(at) == [next(iter(C.PRESETS))]
