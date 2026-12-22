"""Die Urteilssätze: jede Art (Wert der Beobachtung zu klein, Schwelle erreicht das Optimum, knapp darunter, zu früh, zu spät) und jede Zahl darin."""

import blf_charts as V
import blf_evaluation as E
import blf_lauf as L
import blf_schwelle as S
import rw_pomdp as M


def test_wert_der_beobachtung_zu_klein_wird_direkt_gemeldet():
    q = 0.55                                                       # außerhalb der Reglerstufen: D = 0,19
    P = M.tiger(q)
    v, blind = S.loese(P).wert(), M.wert_blind(P)
    assert 0.18 < v - blind < 0.2
    art, text = E.verdict_schwelle("Die Regel", v - 0.01, v, blind)
    assert art == "info" and "höchstens 0,19 Ertragspunkte" in text and "fast ohne Folgen" in text


def test_schwelle_erreicht_das_optimum():
    art, text = E.verdict_schwelle("Die Regel", 19.371368, 19.371359, -20.0)
    assert art == "success" and "Die Regel bringt 19,37" in text and "Belief-optimal (19,37" in text


def test_schwelle_knapp_unter_dem_optimum():
    art, text = E.verdict_schwelle("Die Regel", 33.0, 34.0, 17.0)
    assert art == "warning" and "1,00 weniger" in text
    art, text = E.verdict_schwelle("Die Regel", 27.409823, 27.410105, 17.7309)
    assert art == "info" and "knapp unter" in text and "(27,4101): Abstand 0,0003 (Folge des Rasters von 1 %)" in text and "27,4098" in text


def test_zu_frueh_und_zu_spaet():
    art, text = E.verdict_schwelle("Abliefern schon ab 50 %", 26.103414, 34.063824, 17.730867, "frueher")
    assert art == "warning" and text.startswith("Zu früh:") and "7,96 weniger" in text and "0,49" in text
    art, text = E.verdict_schwelle("Abliefern erst ab 99 %", 26.013694, 34.063824, 17.730867, "spaeter")
    assert art == "warning" and text.startswith("Zu spät:") and "8,05 weniger" in text
    assert "schlechter als ganz ohne Sensor" not in text


def test_schlechter_als_ohne_sensor():
    art, text = E.verdict_schwelle("Abliefern schon ab 50 %", -17.95, 22.15, 17.73, "frueher")
    assert art == "warning" and "schlechter als ganz ohne Sensor" in text and "17,73" in text


def test_flaches_stueck_gilt_als_optimal():
    art, _ = E.verdict_schwelle("Abliefern ab 90 %", 34.063824, 34.063824, 17.73, "frueher")
    assert art == "success"


def test_urteile_tiger_standard():
    bestes, frueher, spaeter = E.urteile_tiger(E.tiger_daten(0.85))
    assert bestes[0] == "success" and "Vorsprung 2 (97,0 % sicher)" in bestes[1]
    assert frueher[0] == "warning" and "Vorsprung 1 (85,0 % sicher)" in frueher[1] and "−73,59" in frueher[1]
    assert spaeter[0] == "warning" and "Vorsprung 3 (99,5 % sicher)" in spaeter[1] and "16,26" in spaeter[1]


def test_urteile_tiger_sehr_gutes_gehoer_frueher_ist_ohne_hoeren():
    bestes, frueher, _ = E.urteile_tiger(E.tiger_daten(0.99))
    assert bestes[0] == "success" and "Vorsprung 1 (99,0 % sicher)" in bestes[1]
    assert "Sofort öffnen, ohne zu hören" in frueher[1] and "−900,00" in frueher[1]


def test_urteile_gang_standard_und_knapper_fall():
    bestes, frueher, spaeter = E.urteile_gang(E.gang_daten(0.9))
    assert bestes[0] == "success" and "90 bis 94 %" in bestes[1]
    assert frueher[0] == "warning" and spaeter[0] == "warning"
    bestes, _, _ = E.urteile_gang(E.gang_daten(0.8))
    assert bestes[0] == "info" and "knapp unter" in bestes[1] and "Folge des Rasters von 1 %" in bestes[1]


def test_der_knappe_fall_ist_eine_folge_des_rasters():
    """Bei q = 0,8 erreicht eine Schwelle zwischen den Rasterpunkten (91,5 %) Belief-optimal."""
    v_stern = E.gang_daten(0.8)["v_stern"]                         # das Optimum selbst rechnet test_properties nach
    assert M.wert_politik(M.gang(q=0.8), S.pol_gang(0.915)) >= v_stern - 2e-4


def test_bilder_schreiben_dezimalkomma():
    d = E.gang_daten(0.9)
    assert V.gang_kurve(d).layout.separators == ",."
    assert V.tiger_kurve(E.tiger_daten(0.85)).layout.separators == ",."


def test_satz_unter_dem_lauf():
    assert L.bericht_text("tiger", L.lauf("tiger", 0.85, 2, 3)) == "In diesem Lauf: 8-mal geöffnet, davon 8-mal die richtige Tür."
    assert L.bericht_text("tiger", L.lauf("tiger", 0.6, 8, 3)) == "In diesem Lauf wurde in 30 Schritten nie geöffnet."
    assert L.bericht_text("gang", L.lauf("gang", 0.9, 0.92, 3)) == "In diesem Lauf: 7-mal abgeliefert, davon 7-mal am Ziel."


def test_zahlenformat():
    assert E.zahl(-0.000001) == "0,00"
    assert E.zahl(-586.885246) == "−586,89"
    assert E.sicherheit_text(0.9999999) == "über 99,9 %"
    assert E.sicherheit_text(0.969799) == "97,0 %"
    assert E.bereich_text([(0.9, 0.94)]) == "90 bis 94 %"
    assert E.bereich_text([(0.92, 0.92)]) == "92 %"
