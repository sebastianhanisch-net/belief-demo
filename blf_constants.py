"""Feste Werte der Demo: die beiden Welten, Reglerstufen, Presets und Farben."""

APP_TITLE = "Wie sicher muss man sein? Entscheiden mit dem Belief"
KURZ_TITEL = "Wie sicher muss man sein?"
REIHE = "Teilbeobachtbare Entscheidungen"

GAMMA = 0.95                                   # Dauerbetrieb
PREIS = 1.0                                    # Preis c des Hörens beim Tiger (hier fest)
GEWINN, STRAFE = 10.0, -100.0                  # richtige Tür, Tiger hinter der Tür

WELTEN = ("tiger", "gang")
WELT_NAMEN = {"tiger": "Tiger (hören oder öffnen)", "gang": "Lagerroboter im Gang"}

# Sensorgüte q: Wahrscheinlichkeit, dass die Meldung stimmt
Q_STUFEN = {"tiger": (0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 0.99), "gang": (0.7, 0.8, 0.9, 0.95, 1.0)}
Q_STANDARD = {"tiger": 0.85, "gang": 0.9}
Q_TABELLE = (0.55, 0.58, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 0.96, 0.97, 0.99)     # vorgerechnet: Grenze b*, nötiger Vorsprung

VORSPRUNG_BILD = 10                            # Reiter 1 beim Tiger: n = 1 bis 10
VORSPRUNG_SUCHE = 40                           # beste Zählerstand-Regel: n = 0 bis 40
ZIELZELLE = 3
S_BILD = tuple(round(0.5 + 0.01 * i, 2) for i in range(50))       # Schwellen s der Kurve im Gang: 0,50 bis 0,99
S_UNTEN = tuple(round(0.01 * i, 2) for i in range(50))           # unter 50 % (0,00 bis 0,49): nur als Zahlen, nicht in der Kurve
TOL_ERREICHT = 2e-4                            # bis zu diesem Abstand zählt ein Ertrag als "so viel wie Belief-optimal"
TOL_GLEICH = 1e-6                              # bis zu diesem Abstand gelten zwei Erträge der Schwellenregel als gleich
D_MINDEST = 1.0                                # Wert der Beobachtung, unter dem der verfehlte Anteil nicht angegeben wird

SCHRITTE_LAUF = 30
SEED_MIN, SEED_MAX, SEED_STANDARD = 1, 200, 3

PRESETS = {
    "Tiger, Standard (0,85): Vorsprung 2": {"welt": "tiger", "q": 0.85},
    "Tiger, schwaches Gehör (0,65): Vorsprung 6": {"welt": "tiger", "q": 0.65},
    "Tiger, sehr gutes Gehör (0,99): eine Meldung genügt": {"welt": "tiger", "q": 0.99},
    "Gang, Standard (0,9)": {"welt": "gang", "q": 0.9},
}
PRESET_HELP = {
    "Tiger, Standard (0,85): Vorsprung 2": "Das Gehör stimmt in 85 % der Fälle. Geöffnet wird, sobald eine Seite zwei Meldungen Vorsprung hat.",
    "Tiger, schwaches Gehör (0,65): Vorsprung 6": "Das Gehör stimmt in 65 % der Fälle. Für dieselbe Sicherheit braucht es sechs Meldungen Vorsprung.",
    "Tiger, sehr gutes Gehör (0,99): eine Meldung genügt": "Das Gehör stimmt in 99 % der Fälle. Schon nach der ersten Meldung ist man sicher genug.",
    "Gang, Standard (0,9)": "Vier Zellen, das Ziel an der Wand, die Ortung stimmt in 90 % der Fälle. Abgeliefert wird ab einer Wahrscheinlichkeit für die Zielzelle.",
}

FARBE_REGEL = "#0072B2"
FARBE_OPT = "#009E73"
FARBE_BLIND = "#7f7f7f"
FARBE_REAKTIV = "#D55E00"
FARBE_HOEREN = "rgba(0, 114, 178, 0.14)"
FARBE_OEFFNEN = "rgba(213, 94, 0, 0.16)"
