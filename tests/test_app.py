"""Die ganze App mit AppTest: jedes Preset, die Ränder der Regler, beide Welten, der Haken, der Seed, der Permalink, die Kennzahlen."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import blf_constants as C
import blf_evaluation as E

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def _app(**query) -> AppTest:
    at = AppTest.from_file(APP, default_timeout=180)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metrik(at, label):
    return next(m.value for m in at.metric if m.label == label)


def _alle_urteile(at):
    return [x.value for x in list(at.success) + list(at.info) + list(at.warning)]


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset(name):
    at = _app()
    at.sidebar.button(key=f"preset_{name}").click().run()
    assert not at.exception
    p = C.PRESETS[name]
    assert at.sidebar.radio(key="welt").value == p["welt"]
    assert at.sidebar.select_slider(key=f"w_q_{p['welt']}").value == p["q"]
    if p["welt"] == "tiger":
        d = E.tiger_daten(p["q"])
        assert _metrik(at, "Ertrag der Regel") == E.zahl(d["v_regel"])
        assert _metrik(at, "Nötiger Vorsprung").startswith(f"{d['n_stern']} ")
        bestes = E.urteile_tiger(d)[0]
    else:
        d = E.gang_daten(p["q"])
        assert _metrik(at, "Ertrag der Regel") == E.zahl(d["v_regel"])
        assert _metrik(at, "Abliefern ab") == E.bereich_text(d["bereiche"])
        bestes = E.urteile_gang(d)[0]
    assert bestes[1] in _alle_urteile(at)


@pytest.mark.parametrize("welt,q", [("tiger", C.Q_STUFEN["tiger"][0]), ("tiger", C.Q_STUFEN["tiger"][-1]), ("gang", C.Q_STUFEN["gang"][0]),
                                    ("gang", C.Q_STUFEN["gang"][-1])])
def test_raender_der_regler(welt, q):
    at = _app(welt=welt, **{("qt" if welt == "tiger" else "qg"): str(q)})
    assert at.sidebar.select_slider(key=f"w_q_{welt}").value == q
    assert at.slider(key="seed").value == C.SEED_STANDARD


@pytest.mark.parametrize("welt", C.WELTEN)
def test_haken_und_seed(welt):
    at = _app(welt=welt)
    at.toggle(key="zeige_wahr").set_value(True).run()
    assert not at.exception
    tab = at.dataframe[0].value
    assert "Wahrer Zustand" in tab.columns and len(tab) == C.SCHRITTE_LAUF
    at.slider(key="seed").set_value(C.SEED_MAX).run()
    assert not at.exception


def test_wechsel_der_welt_behaelt_die_guete():
    at = _app()
    at.sidebar.select_slider(key="w_q_tiger").set_value(0.65).run()
    at.sidebar.radio(key="welt").set_value("gang").run()
    at.sidebar.select_slider(key="w_q_gang").set_value(0.7).run()
    at.sidebar.radio(key="welt").set_value("tiger").run()
    assert not at.exception
    assert at.sidebar.select_slider(key="w_q_tiger").value == 0.65
    at.sidebar.radio(key="welt").set_value("gang").run()
    assert at.sidebar.select_slider(key="w_q_gang").value == 0.7


def test_permalink_wird_eingerastet_und_unlesbares_ignoriert():
    at = _app(welt="nix", qt="0.67", qg="x", seed="1000")
    assert at.sidebar.radio(key="welt").value == "tiger"
    assert at.sidebar.select_slider(key="w_q_tiger").value == 0.65
    assert at.slider(key="seed").value == C.SEED_MAX


def test_adresszeile_spiegelt_die_einstellungen():
    at = _app()
    at.sidebar.radio(key="welt").set_value("gang").run()
    assert at.query_params["welt"] in ("gang", ["gang"])
    assert at.query_params["qg"] in ("0.9", ["0.9"])


def test_reiter_und_die_drei_klapptexte_am_ende():
    at = _app()
    assert [t.label for t in at.tabs] == ["1 · Wie sicher muss man sein?", "2 · Der Belief unterwegs"]
    labels = [e.label for e in at.expander]
    assert labels[0] == "So funktioniert die Demo"
    assert labels[-3:] == ["🔬 Fachteil: Belief fortschreiben, Zahl der Beliefs, Begriffe", "🚧 Wo die Annahmen enden", "📐 Mathematische Formulierung"]


def test_reihensatz_mit_allen_sechs_geschwistern():
    at = _app()
    satz = next(m.value for m in at.markdown if m.value.startswith("Teil der Reihe „Teilbeobachtbare Entscheidungen“"))
    for repo in ("verdeckter-zustand-demo", "belief-wertfunktion-demo", "punktbasiert-demo", "gedaechtnis-fenster-demo", "pomdp-lernen-demo",
                 "pomdp-verfahrenswahl-demo"):
        assert f"https://github.com/sebastianhanisch-net/{repo}" in satz
