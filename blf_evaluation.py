"""Kennzahlen je Welt und Sensorgüte, Zahlenformat und die Urteilssätze der App (reine Funktionen: verdict_* -> (Art, Text))."""

import json
from pathlib import Path

import numpy as np

import blf_constants as C
import blf_schwelle as S
import rw_pomdp as M

ORDNER = Path(__file__).resolve().parent


# ------------------------------------------------------------------ Zahlenformat

def zahl(x, n=2):
    """Deutsche Schreibweise mit Komma und echtem Minuszeichen; -0,00 wird 0,00."""
    text = f"{float(x):.{n}f}"
    if text.startswith("-") and float(text) == 0:
        text = text[1:]
    return text.replace("-", "−").replace(".", ",")


def prozent(x, n=0):
    return f"{zahl(100 * x, n)} %"


def sicherheit_text(b):
    """Sicherheit als Prozentzahl; nie "100 %", solange nicht wirklich sicher."""
    return "über 99,9 %" if b > 0.9995 else prozent(b, 1)


def bereich_text(bereiche):
    """[(von, bis), ...] -> "90 bis 94 %"."""
    teile = [prozent(a) if a == b else f"{zahl(100 * a, 0)} bis {prozent(b)}" for a, b in bereiche]
    return " und ".join(teile)


# ------------------------------------------------------------------ Daten je Welt

def lade(name):
    return json.loads((ORDNER / name).read_text(encoding="utf-8"))


def tiger_daten(q):
    """Alles, was Reiter 1 beim Tiger zeigt (live gerechnet, etwa eine Sekunde)."""
    P = M.tiger(q)
    L = S.loese(P)
    werte = [S.kette_tiger(q, n) for n in range(C.VORSPRUNG_SUCHE + 1)]
    n_stern = int(np.argmax(werte))
    return dict(q=q, v_stern=L.wert(), v_blind=M.wert_blind(P), v_reaktiv=M.beste_fenster(P, 1).wert, werte=werte[:C.VORSPRUNG_BILD + 1],
                n_stern=n_stern, v_regel=werte[n_stern], b_grenze=S.grenze_hoeren(L))


def gang_daten(q, datei=None):
    """Vorgerechnete Werte des Gangs bei der Sensorgüte q, dazu der beste Schwellenbereich."""
    datei = datei or lade("blf_gang.json")
    z = next(w for w in datei["welten"] if abs(w["q"] - q) < 1e-9)
    oben, bereiche, s_mitte = S.bester_bereich(datei["s"], z["kurve"])
    return dict(z, s=datei["s"], v_regel=oben, bereiche=bereiche, s_mitte=s_mitte)


def wert_bei(daten, s):
    """Ertrag der Schwelle s aus der vorgerechneten Kurve (s auf dem Raster 0,50 bis 0,99)."""
    return daten["kurve"][daten["s"].index(round(s, 2))]


def faellt_nirgends(unten):
    """Fällt der Ertrag auf dem Raster unter 50 % mit s an keiner Stelle (er steigt oder bleibt gleich, bis auf die Rechengenauigkeit)?"""
    return bool(np.all(np.diff(unten) >= -C.TOL_GLEICH))


# ------------------------------------------------------------------ Urteile

def verdict_schwelle(name, wert, v_stern, v_blind, lage="beste"):
    """Urteil über eine Schwelle. lage: "beste" (die beste gefundene), "frueher" oder "spaeter" (Vergleichsschwellen)."""
    d = v_stern - v_blind
    if d <= C.D_MINDEST:
        return "info", (f"Der Sensor bringt hier höchstens {zahl(d)} Ertragspunkte gegenüber „blind“; "
                        "die Frage nach der Schwelle ist dann fast ohne Folgen.")
    abstand = max(0.0, v_stern - wert)
    anteil = M.anteil_verfehlt(min(wert, v_stern), v_stern, v_blind, C.D_MINDEST)
    if abstand <= C.TOL_ERREICHT:
        return "success", f"{name} bringt {zahl(wert)} Ertragspunkte, so viel wie Belief-optimal ({zahl(v_stern)}, Abstand unter {zahl(C.TOL_ERREICHT, 4)})."
    if lage == "beste":
        if anteil <= 0.05:                          # kommt nur im Gang vor: der Tiger-Vorsprung ist eine ganze Zahl
            return "info", (f"{name} bringt {zahl(wert, 4)} Ertragspunkte, knapp unter Belief-optimal ({zahl(v_stern, 4)}): "
                            f"Abstand {zahl(abstand, 4)} (Folge des Rasters von 1 %).")
        return "warning", f"{name} bringt {zahl(wert)} Ertragspunkte, {zahl(abstand)} weniger als Belief-optimal ({zahl(v_stern)})."
    kopf = "Zu früh" if lage == "frueher" else "Zu spät"
    text = f"{kopf}: {name} bringt {zahl(wert)} Ertragspunkte, {zahl(abstand)} weniger als Belief-optimal (verfehlter Anteil {zahl(anteil)})."
    if anteil > 1:
        text += f" Das ist schlechter als ganz ohne Sensor („blind“: {zahl(v_blind)})."
    return "warning", text


def urteile_tiger(d):
    """(beste, früher, später) als (Art, Text) für Reiter 1 beim Tiger."""
    q, n = d["q"], d["n_stern"]

    def regel(k):
        if k == 0:
            return "Sofort öffnen, ohne zu hören,"
        return f"Öffnen ab Vorsprung {k} ({sicherheit_text(S.b_n(q, k))} sicher)"

    frueher = S.kette_tiger(q, n - 1)
    spaeter = S.kette_tiger(q, n + 1)
    return (verdict_schwelle(regel(n), d["v_regel"], d["v_stern"], d["v_blind"]),
            verdict_schwelle(regel(n - 1), frueher, d["v_stern"], d["v_blind"], "frueher"),
            verdict_schwelle(regel(n + 1), spaeter, d["v_stern"], d["v_blind"], "spaeter"))


def urteile_gang(d):
    """(beste, früher, später): beste Schwelle gegen s = 0,50 und s = 0,99."""
    regel = f"Abliefern ab P(Zielzelle) von {bereich_text(d['bereiche'])}"
    return (verdict_schwelle(regel, d["v_regel"], d["v_stern"], d["v_blind"]),
            verdict_schwelle("Abliefern schon ab 50 %", wert_bei(d, 0.5), d["v_stern"], d["v_blind"], "frueher"),
            verdict_schwelle("Abliefern erst ab 99 %", wert_bei(d, 0.99), d["v_stern"], d["v_blind"], "spaeter"))
