"""Jede Zahl der README gegen die vorgerechneten Daten bzw. gegen die Rechnung; die Sätze der App, die aus Daten entstehen, gegen dieselben Daten."""

import importlib.util
import json
from pathlib import Path

import pytest

import blf_constants as C
import blf_evaluation as E
import blf_schwelle as S
import blf_texte as T
import rw_pomdp as M

WURZEL = Path(__file__).resolve().parent.parent
README = (WURZEL / "README.md").read_text(encoding="utf-8")


def _zeile(*zellen):
    return "| " + " | ".join(str(z) for z in zellen) + " |"


def _q(q):
    return f"{q:g}".replace(".", ",")


def test_tabelle_vorsprung_beim_tiger():
    for n in range(5):
        zeile = _zeile(n, E.sicherheit_text(S.b_n(0.85, n)), E.zahl(S.kette_tiger(0.85, n)))
        assert zeile in README, zeile


def test_tabelle_ueber_die_sensorguete():
    tabelle = E.lade("blf_tiger.json")["tabelle"]
    assert [z["q"] for z in tabelle] == list(C.Q_TABELLE)
    for z in tabelle:
        zeile = _zeile(_q(z["q"]), z["n_stern"], E.prozent(z["b_n"], 1), E.prozent(z["b_grenze"], 1), E.zahl(z["v_stern"]))
        assert zeile in README, zeile
    eng = [z["b_grenze"] for z in tabelle if z["q"] >= 0.6]
    assert f"zwischen {E.prozent(min(eng), 1)} und {E.prozent(max(eng), 1)}" in README
    assert f"zwischen {E.prozent(min(eng), 1)} und {E.prozent(max(eng), 1)}" in T.hoergebiet_text(tabelle)


def test_tabelle_gang():
    for q in C.Q_STUFEN["gang"]:
        d = E.gang_daten(q)
        text = E.bereich_text(d["bereiche"])
        zeile = _zeile(_q(q) if q < 1 else "1,0", E.zahl(d["v_stern"]), E.zahl(d["v_blind"]), text, E.zahl(d["v_regel"]),
                       E.zahl(E.wert_bei(d, 0.5)), E.zahl(E.wert_bei(d, 0.75)), E.zahl(E.wert_bei(d, 0.99)))
        assert zeile in README, zeile
        assert d["v_reaktiv"] == pytest.approx(-20, abs=1e-6)


def test_saetze_zu_den_schwellen_unter_50_prozent():
    flach = {}
    for q in C.Q_STUFEN["gang"]:
        d = E.gang_daten(q)
        assert len(d["unten"]) == 50
        assert E.faellt_nirgends(d["unten"]), q                     # Satz der README: "fällt ... bei keinem der fünf q"
        assert "fällt der Ertrag auf dem Raster von 1 % mit s nirgends (er steigt oder bleibt gleich)" in T.unten_text(d)
        flach[q] = sum(abs(b - a) <= C.TOL_GLEICH for a, b in zip(d["unten"], d["unten"][1:]))
    assert flach == {0.7: 4, 0.8: 1, 0.9: 0, 0.95: 1, 1.0: 26}
    assert "zwischen s = 0 und 49 % fällt der Ertrag bei keinem der fünf q (Raster von 1 %)" in README
    assert f"bei q = 1,0 in {flach[1.0]} von 49 Schritten gleich" in README
    assert f"sind es {E.zahl(E.gang_daten(0.9)['unten'][0])}" in README


def test_aufloesung_bei_q_07():
    """Bei q = 0,7 ist die Regelbewertung auf 0,001 zusammengelegt; die in der README genannten Werte ändern sich mit 0,0001 nicht."""
    raster = {q: E.gang_daten(q)["raster"] for q in C.Q_STUFEN["gang"]}
    assert raster == {0.7: 0.001, 0.8: 1e-4, 0.9: 1e-4, 0.95: 1e-4, 1.0: 1e-4}
    d = E.gang_daten(0.7)
    P = M.gang(q=0.7)
    for s, grob in ((0.0, d["unten"][0]), (0.5, E.wert_bei(d, 0.5)), (0.75, E.wert_bei(d, 0.75)), (0.92, d["v_regel"]), (0.99, E.wert_bei(d, 0.99))):
        fein = M.wert_politik(P, S.pol_gang(s), aufloesung=1e-4, max_knoten=200_000)
        assert E.zahl(fein) == E.zahl(grob), s
    assert d["bereiche"] == [(0.92, 0.92)]
    assert "Bei q = 0,7 sind die Beliefs für die Regelbewertung auf 0,001 zusammengelegt (sonst 0,0001)" in README
    assert "auf 0,001 zusammengelegt" in T.raster_text(d) and T.raster_text(E.gang_daten(0.9)) == ""


def test_grenze_zwischen_den_berechneten_guetegraden():
    """Zwischen den Rasterpunkten liegt b* etwas höher als das Maximum der Tabelle: bei q = 0,8325 (Raster 0,0025 von 0,6 bis 0,99 das Maximum)."""
    b = S.grenze_hoeren(S.loese(M.tiger(0.8325)))
    assert E.prozent(b, 1) == "96,2 %"
    assert b > max(z["b_grenze"] for z in E.lade("blf_tiger.json")["tabelle"])
    assert "auf einem feineren Raster in Schritten von 0,0025 bis 96,2 %" in README
    assert "Bei den berechneten q von 0,6 bis 0,99" in README
    assert "Für die berechneten q von 60 % bis 99 %" in T.hoergebiet_text(E.lade("blf_tiger.json")["tabelle"])


def test_voraussetzungen_der_grenze_nennen_den_gewinn():
    for text in (README, T.hoergebiet_text(E.lade("blf_tiger.json")["tabelle"]), T.GRENZEN):
        assert "+10 für die richtige und −100 für die Tigertür" in text


def test_kernaussage():
    d = E.gang_daten(0.9)
    assert f"bringt Öffnen nach der ersten Meldung (85 % sicher) {E.zahl(S.kette_tiger(0.85, 1))}" in README
    assert f"bringt {E.zahl(S.kette_tiger(0.85, 2))} und damit so viel wie Belief-optimal" in README
    assert S.loese(M.tiger(0.85)).wert() == pytest.approx(S.kette_tiger(0.85, 2), abs=2e-4)
    assert f"bringt Abliefern schon ab 50 % {E.zahl(E.wert_bei(d, 0.5))}, ab {E.bereich_text(d['bereiche'])} dagegen {E.zahl(d['v_regel'])}" in README


def test_blind_und_reaktiv_beim_tiger():
    P = M.tiger(0.85)
    assert E.zahl(M.wert_blind(P)) == E.zahl(M.beste_fenster(P, 1).wert) == "−20,00"
    assert "Blind und reaktiv (feste Aktion je letzter Meldung) bringen hier −20,00" in README


def test_sofort_oeffnen_gegen_nachhoeren():
    assert 110 * 0.9 - 100 == pytest.approx(-1)                     # bei 0,9 sind beide gleich, erst darüber ist Öffnen besser
    assert 110 * 0.901 - 100 > -1
    assert "oberhalb von b = 0,9 besser als Hören (110 b − 100 > −1)" in README
    assert "oberhalb von b = 0,9 besser als Hören" in T.BELIEF_RECHNUNG
    assert E.zahl(E.lade("blf_tiger.json")["tabelle"][list(C.Q_TABELLE).index(0.85)]["b_grenze"], 3) == "0,960"


def test_tabelle_der_beliefs():
    beliefs = E.lade("blf_gang.json")["beliefs"]
    for zeile in T.beliefs_tabelle(beliefs).splitlines():
        assert zeile.replace(" q = 0,9:", " q = 0,9:") in README, zeile
    g = beliefs["gang"][-1]["beliefs"]
    assert f"sind es {g['2']} / {g['4']} / {g['6']})" in README


def test_handzahlen_der_readme():
    assert "(9/200, 1/20, 1/20, 171/200)" in README and "(1/392, 13/56, 25/98, 25/49)" in README
    assert "17/20 → 289/298" in README


def test_breite_tiger():
    T_ = json.loads((WURZEL / "daten" / "blf_breite.json").read_text(encoding="utf-8"))["tiger"]
    assert len(T_) == 200 and all(e["ok"] for e in T_)
    assert max(abs(e["v_stern"] - e["v_regel"]) for e in T_) <= 1e-4
    ns = [e["n"] for e in T_]
    assert (min(n for n in ns if n is not None), max(n for n in ns if n is not None)) == (0, 37)
    assert ns.count(0) == 3 and ns.count(None) == 1
    assert "von 0 bis 37; in 3 Fällen ist „sofort öffnen“ am besten, in 1 Fall „nie öffnen“" in README


def test_breite_gang():
    daten = json.loads((WURZEL / "daten" / "blf_breite.json").read_text(encoding="utf-8"))
    G = daten["gang"]
    geloest = [e for e in G if e["ok"]]
    offen = [e["n"] for e in G if not e["ok"]]
    assert (len(G), len(geloest), len(offen), offen.count(4), offen.count(5)) == (81, 65, 16, 4, 12)
    assert "65 Varianten sind gelöst, 16 nicht (4 mit vier, 12 mit fünf Zellen)" in README
    assert "Rechengrenze (mehr als 600 Vektoren oder mehr als 24 000 in einer Zwischenmenge)" in README
    assert daten["grenzen"]["max_vektoren"] == 600                  # die 24 000 = 40 * 600 prüft test_properties am Kern
    assert all(e["q"] < 1 for e in G if not e["ok"]) and "Alle 16 ungelösten haben eine fehlerhafte Ortung (q < 1)" in README
    nutz = [e for e in geloest if e["v_stern"] - e["v_blind"] > C.D_MINDEST]
    assert len(geloest) - len(nutz) == 1 and "Bei 1 der 65" in README

    def anteil(e, v_regel):
        return max(0.0, e["v_stern"] - v_regel) / (e["v_stern"] - e["v_blind"])

    grob = [anteil(e, e["v_regel"]) for e in nutz]
    assert sum(g <= 0.001 for g in grob) == 55 and E.zahl(max(grob), 3) == "0,031"
    assert "Von den übrigen 64 verfehlt die beste Schwelle bei 55 höchstens den Anteil 0,001 und bei allen 64 höchstens 0,031" in README
    perfekt = [anteil(e, e["v_regel"]) for e in nutz if e["q"] == 1.0]
    fehlerhaft = [anteil(e, e["v_regel"]) for e in nutz if e["q"] < 1.0]
    assert (len(perfekt), sum(g <= 0.001 for g in perfekt), len(fehlerhaft), sum(g <= 0.001 for g in fehlerhaft)) == (27, 27, 37, 28)
    assert "27 der 64 haben eine fehlerfreie Ortung (q = 1,0), dort verfehlt keine mehr als 0,001; bei q < 1 sind es 28 von 37" in README
    fein = sorted(daten["fein"], key=lambda f: -anteil(G[f["nr"]], G[f["nr"]]["v_regel"]))
    werte = [E.zahl(anteil(G[f["nr"]], max(f["v_regel"], G[f["nr"]]["v_regel"])), 3) for f in fein]
    assert f"auf {werte[0]}, {werte[1]} und {werte[2]}" in README
    ss = daten["grenzen"]["s"]
    assert all(max(e["w"]) == e["v_regel"] for e in geloest)
    beste = [[s for s, w in zip(ss, e["w"]) if w >= max(e["w"]) - C.TOL_ERREICHT] for e in nutz]
    kleinste = [b[0] for b in beste]
    assert f"zwischen {E.zahl(100 * min(kleinste), 0)} und {E.prozent(max(kleinste))}; " in README
    je_s = [sum(s in b for b in beste) for s in ss]
    assert max(je_s) == 28 and f"kein s gehört bei mehr als {max(je_s)} der 64 zu den besten" in README
    assert "Eine Zufallsstichprobe (Tiger) und ein Raster von Varianten (Gang)" in README
    assert all(e["anteil_links"] == 0 for e in geloest) and "In keiner der 65 fährt die optimale Politik je nach links" in README


def test_befehl_zum_neurechnen_rechnet_nur_fehlendes(tmp_path, monkeypatch):
    """"rechnet nur fehlende Einträge": Mit der vollständigen JSON wird keine Aufgabe neu gelöst, und die Datei bleibt, wie sie ist."""
    spec = importlib.util.spec_from_file_location("blf_breite_claims", WURZEL / "tools" / "blf_breite.py")
    B = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(B)
    alt = json.loads((WURZEL / "daten" / "blf_breite.json").read_text(encoding="utf-8"))
    ziel = tmp_path / "blf_breite.json"
    ziel.write_text(json.dumps(alt), encoding="utf-8")

    def verboten(*a, **k):
        raise AssertionError("vorhandener Eintrag wird neu gerechnet")

    monkeypatch.setattr(B, "ZIEL", ziel)
    for name in ("tiger_fall", "gang_fall", "ertraege"):
        monkeypatch.setattr(B, name, verboten)
    monkeypatch.setattr(B, "fein_fall", lambda nr: next(f for f in alt["fein"] if f["nr"] == nr))
    B.main()
    assert json.loads(ziel.read_text(encoding="utf-8")) == alt
    assert "rechnet nur fehlende Einträge; für eine volle Neurechnung vorher daten/blf_breite.json löschen" in README


def test_reihenname_und_links():
    assert "Teil der Reihe „Teilbeobachtbare Entscheidungen“" in README
    assert T.REIHENSATZ in README
    assert "https://github.com/sebastianhanisch-net/belief-demo" in README
    assert "https://sebastianhanisch-belief-demo.streamlit.app/" in README
