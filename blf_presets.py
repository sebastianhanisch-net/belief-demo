"""Permalink (Begrenzen, Einrasten) und Schnellstart. Ein Preset setzt Welt, Sensorgüte dieser Welt und den Zufalls-Seed; der Haken für den
wahren Zustand ist reine Anzeige und gehört nicht dazu.

Die Sensorgüte steht je Welt in einem eigenen Schlüssel (`q_tiger`, `q_gang`), der Regler selbst hat den Schlüssel `w_...`: Streamlit löscht den
Zustand eines Reglers, der in einem Lauf nicht gezeichnet wird, die eingestellte Güte soll beim Wechsel der Welt aber erhalten bleiben."""

import math
from dataclasses import dataclass
from typing import Callable

import streamlit as st

import blf_constants as C


@dataclass(frozen=True)
class SettingSpec:
    url_param: str
    caster: Callable
    default: object


def _aus(werte):
    """Nur einer der erlaubten Werte; alles andere ist ungültig und wird ignoriert."""
    def cast(value):
        if value in werte:
            return value
        raise ValueError(value)
    return cast


def _naechster(werte):
    """Auf den nächsten erlaubten Wert einrasten (kleinerer Wert bei Gleichstand)."""
    def cast(value):
        x = float(value)
        if not math.isfinite(x):
            raise ValueError(value)
        return min(werte, key=lambda w: (abs(w - x), w))
    return cast


def _seed(value):
    x = float(value)
    if not math.isfinite(x):
        raise ValueError(value)
    return int(min(C.SEED_MAX, max(C.SEED_MIN, round(x))))


SETTING_SPECS = {
    "welt": SettingSpec("welt", _aus(C.WELTEN), C.WELTEN[0]),
    "q_tiger": SettingSpec("qt", _naechster(C.Q_STUFEN["tiger"]), C.Q_STANDARD["tiger"]),
    "q_gang": SettingSpec("qg", _naechster(C.Q_STUFEN["gang"]), C.Q_STANDARD["gang"]),
    "seed": SettingSpec("seed", _seed, C.SEED_STANDARD),
}


def init_session_state_defaults():
    for key, spec in SETTING_SPECS.items():
        if key not in st.session_state:
            st.session_state[key] = spec.default


def load_permalink_settings():
    """Einmal je Sitzung: Werte aus der Adresszeile übernehmen, eingerastet; Unlesbares wird ignoriert."""
    if "permalink_loaded" in st.session_state:
        return
    qp = st.query_params
    for key, spec in SETTING_SPECS.items():
        if spec.url_param in qp:
            try:
                st.session_state[key] = spec.caster(qp[spec.url_param])
            except (ValueError, TypeError):
                continue
    st.session_state["permalink_loaded"] = True


def sync_query_params(values):
    """`values`: {state_key: aktueller Wert}; die Adresszeile spiegelt die Konfiguration."""
    try:
        for key, value in values.items():
            st.query_params[SETTING_SPECS[key].url_param] = str(value)
    except Exception:
        pass


def q_regler(welt):
    """Regler für die Sensorgüte der gewählten Welt; er wird aus `q_<welt>` befüllt und schreibt dorthin zurück."""
    key, widget = f"q_{welt}", f"w_q_{welt}"
    if widget not in st.session_state:
        st.session_state[widget] = st.session_state[key]
    q = st.select_slider("Sensorgüte q", options=list(C.Q_STUFEN[welt]), key=widget, format_func=lambda v: f"{100 * v:.0f} %",
                         help="Wie oft die Meldung stimmt: beim Tiger das Gehör, im Gang die Ortung.")
    st.session_state[key] = q
    return q


def preset_werte(name):
    """Was ein Preset setzt: {Zustandsschlüssel: Wert} (ohne Eintrag: der Standardwert)."""
    p = C.PRESETS[name]
    return {"welt": p["welt"], f"q_{p['welt']}": p["q"], "seed": p.get("seed", C.SEED_STANDARD)}


def apply_preset(name):
    for key, wert in preset_werte(name).items():
        st.session_state[key] = wert
    for welt in C.WELTEN:                                # Regler neu aus q_<welt> befüllen
        st.session_state.pop(f"w_q_{welt}", None)


def aktives_preset():
    """Name des Presets, dessen Werte genau den aktuellen Einstellungen entsprechen, sonst None."""
    def stand(key):
        if key.startswith("q_") and f"w_{key}" in st.session_state:
            return st.session_state[f"w_{key}"]
        return st.session_state.get(key, SETTING_SPECS[key].default)

    for name in C.PRESETS:
        if all(stand(k) == w for k, w in preset_werte(name).items()):
            return name
    return None


def sidebar_presets():
    st.header("🎯 Schnellstart")
    st.caption("Ein Beispiel laden:")
    aktiv = aktives_preset()
    for name in C.PRESETS:
        st.button(name, width="stretch", on_click=apply_preset, args=(name,), help=C.PRESET_HELP.get(name, ""), key=f"preset_{name}",
                  type="primary" if aktiv == name else "secondary")
