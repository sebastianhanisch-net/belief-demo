"""Wie sicher muss man sein? Entscheiden mit dem Belief - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Reihe „Teilbeobachtbare Entscheidungen“. Man sieht den Zustand nicht, nur unzuverlässige Meldungen. Was muss man sich merken, und wie entscheidet man damit?

Lauffähig mit: streamlit run app.py
"""
# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)

import os

# BLAS auf einen Thread: muss vor dem ersten numpy-Import stehen.
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import blf_charts as V
import blf_constants as C
import blf_evaluation as E
import blf_lauf as L
import blf_presets as P
import blf_texte as T
from blf_layout import dunkles_design, kopf_css

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title=f"{C.KURZ_TITEL} – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _datei(name):
    return E.lade(name)


@st.cache_data(show_spinner="Belief-optimale Politik wird berechnet …", max_entries=20)
def _tiger(q):
    return E.tiger_daten(q)


@st.cache_data(show_spinner=False, max_entries=20)
def _gang(q):
    return E.gang_daten(q, _datei("blf_gang.json"))


@st.cache_data(show_spinner=False, max_entries=60)
def _lauf(welt, q, schwelle, seed):
    return L.lauf(welt, q, schwelle, seed)


def _urteil(urteil):
    art, text = urteil
    getattr(st, art)(text)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in blf_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title(f"🚪 {C.APP_TITLE}")
st.markdown(T.INTRO)

with st.expander("So funktioniert die Demo", expanded=True):
    st.markdown(T.AUFBAU)

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Beispiel zu teilen.")

P.load_permalink_settings()
P.init_session_state_defaults()

with st.sidebar:
    P.sidebar_presets()
    st.header("⚙️ Einstellungen")
    welt = st.radio("Welt", list(C.WELTEN), format_func=C.WELT_NAMEN.get, key="welt")
    q = P.q_regler(welt)

daten = _tiger(q) if welt == "tiger" else _gang(q)

st.subheader("Wie sicher muss man sein, bevor man handelt?")
tab1, tab2 = st.tabs(["1 · Wie sicher muss man sein?", "2 · Der Belief unterwegs"])

# --- Reiter 1 ---------------------------------------------------------------------------------------------------------------------------------
with tab1:
    if welt == "tiger":
        n = daten["n_stern"]
        sicher = E.sicherheit_text(q ** n / (q ** n + (1 - q) ** n))
        st.markdown(T.TAB1_TIGER)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Nötiger Vorsprung", f"{n} Meldungen" if n != 1 else "1 Meldung", help="Der beste Vorsprung n unter 0 bis 40.")
        m2.metric("Sicherheit beim Öffnen", sicher, help="Belief, den man mit diesem Vorsprung mindestens hat.")
        m3.metric("Ertrag der Regel", E.zahl(daten["v_regel"]))
        m4.metric("Belief-optimal", E.zahl(daten["v_stern"]), help="Beste Politik überhaupt, ohne Annahme über ihre Form.")
        st.plotly_chart(V.tiger_kurve(daten), width="stretch", key="bild_tiger", config={"displayModeBar": False})
        bestes, frueher, spaeter = E.urteile_tiger(daten)
    else:
        st.markdown(T.TAB1_GANG)
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Abliefern ab", E.bereich_text(daten["bereiche"]), help="Die besten Schwellen s auf dem Raster von 1 %.")
        m2.metric("Ertrag der Regel", E.zahl(daten["v_regel"]))
        m3.metric("Belief-optimal", E.zahl(daten["v_stern"]), help="Beste Politik überhaupt, ohne Annahme über ihre Form.")
        m4.metric("Blind (ohne Ortung)", E.zahl(daten["v_blind"]))
        st.plotly_chart(V.gang_kurve(daten), width="stretch", key="bild_gang", config={"displayModeBar": False})
        bestes, frueher, spaeter = E.urteile_gang(daten)
    _urteil(bestes)
    c1, c2 = st.columns(2)
    with c1:
        _urteil(frueher)
    with c2:
        _urteil(spaeter)
    if welt == "tiger":
        st.caption(f"Nie hören und sofort öffnen (Vorsprung 0) bringt {E.zahl(daten['werte'][0])} und steht deshalb nicht im Bild.")
        st.subheader("🔬 Das Hörgebiet: Ändert die Sensorgüte, wie sicher man sein muss?")
        tabelle = _datei("blf_tiger.json")["tabelle"]
        st.plotly_chart(V.hoergebiet(tabelle, q), width="stretch", key="bild_hoergebiet", config={"displayModeBar": False})
        st.caption(T.hoergebiet_text(tabelle))
    else:
        st.caption(f"{T.unten_text(daten)} {T.links_text(daten)} {T.raster_text(daten)}".rstrip())

# --- Reiter 2 ---------------------------------------------------------------------------------------------------------------------------------
with tab2:
    st.markdown(T.TAB2_TIGER if welt == "tiger" else T.TAB2_GANG)
    c1, c2 = st.columns([3, 1])
    seed = c1.slider("Zufalls-Seed", C.SEED_MIN, C.SEED_MAX, key="seed", help="Anderer Zufalls-Seed, anderer Lauf.")
    zeige = c2.toggle("Wahren Zustand zeigen", key="zeige_wahr", help="Den kennt nur die Demo, nicht der Entscheider.")
    if welt == "tiger":
        schwelle = daten["n_stern"]
        d = _lauf(welt, q, schwelle, seed)
        st.markdown(f"**Schwellenregel: öffnen ab Vorsprung {schwelle}**, {C.SCHRITTE_LAUF} Schritte.")
        st.plotly_chart(V.tiger_lauf(d, daten["b_grenze"], zeige), width="stretch", key="bild_lauf_tiger", config={"displayModeBar": False})
    else:
        schwelle = daten["s_mitte"]
        d = _lauf(welt, q, schwelle, seed)
        st.markdown(f"**Schwellenregel: rechts, bis P(Zielzelle) ≥ {E.prozent(schwelle)}, dann abliefern**, {C.SCHRITTE_LAUF} Schritte.")
        st.plotly_chart(V.gang_lauf(d, schwelle, zeige), width="stretch", key="bild_lauf_gang", config={"displayModeBar": False})
    st.caption(L.bericht_text(welt, d))
    with st.expander("Schritt für Schritt als Tabelle"):
        st.dataframe(L.zeilen(welt, d, zeige), hide_index=True, width="stretch")

P.sync_query_params({"welt": welt, "q_tiger": st.session_state["q_tiger"], "q_gang": st.session_state["q_gang"], "seed": seed})

st.markdown("---")
st.markdown(T.REIHENSATZ)

with st.expander("🔬 Fachteil: Belief fortschreiben, Zahl der Beliefs, Begriffe"):
    st.markdown(T.BELIEF_RECHNUNG)
    beliefs = _datei("blf_gang.json")["beliefs"]
    st.markdown("**Wie viele verschiedene Beliefs entstehen?** Unter der Belief-optimalen Politik, auf 10 Stellen gerundet:")
    st.markdown(T.beliefs_tabelle(beliefs))
    st.caption(T.beliefs_raster_text(beliefs))
    st.markdown(T.BEGRIFFE)

with st.expander("🚧 Wo die Annahmen enden"):
    st.markdown(T.GRENZEN)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(T.MATHE)

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
