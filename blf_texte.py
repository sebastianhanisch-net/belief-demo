"""Die festen Texte der App und die Sätze, die aus Daten entstehen (ohne Streamlit)."""

import blf_constants as C
import blf_evaluation as E

GITHUB = "https://github.com/sebastianhanisch-net/"
GESCHWISTER = (
    ("verdeckter-zustand-demo", "Reicht die letzte Meldung?"),
    ("belief-wertfunktion-demo", "Was ist ein Belief wert?"),
    ("punktbasiert-demo", "Abkürzungen beim Entscheiden unter Unsicherheit"),
    ("gedaechtnis-fenster-demo", "Wie weit zurück?"),
    ("pomdp-lernen-demo", "Lernen, ohne alles zu sehen"),
    ("pomdp-verfahrenswahl-demo", "Welches Verfahren wann?"),
)
HMM = "https://github.com/sebastian-hanisch/hmm-decode-demo"

REIHENSATZ = (f"Teil der Reihe „{C.REIHE}“: "
              + ", ".join(f"[{titel}]({GITHUB}{repo})" for repo, titel in GESCHWISTER[:-1])
              + f" und [{GESCHWISTER[-1][1]}]({GITHUB}{GESCHWISTER[-1][0]}).")

INTRO = """
Ein Lagerroboter sieht nicht, in welcher Zelle er steht, und wer vor zwei Türen steht, weiß nicht, hinter welcher der Tiger wartet. Beide bekommen nur
**unzuverlässige Meldungen**. Was muss man sich davon merken, und wie entscheidet man damit? Bei bekanntem Modell genügt je möglichem Zustand eine Zahl,
der **Belief**: seine Wahrscheinlichkeit nach allem, was gemeldet wurde und was man selbst getan hat. In diesen beiden Welten reicht dafür eine einfache
Regel: **handle, sobald du sicher genug bist.** Details stehen in den Klapptexten am Ende der Seite.
"""

AUFBAU = """
**Tiger.** Hinter einer von zwei Türen steht ein Tiger. In jedem Schritt wird gehört (kostet 1) oder eine Tür geöffnet: die richtige bringt +10, die
Tigertür −100. Das Gehör stimmt mit der Sensorgüte q. Nach dem Öffnen liegt der Tiger neu, mit gleicher Wahrscheinlichkeit hinter jeder Tür.

**Lagerroboter im Gang.** Vier Zellen, das Ziel ist Zelle 3 an der Wand. Fahren (links oder rechts, −1) gelingt in 90 % der Fälle, sonst bleibt er stehen.
„Abliefern“ bringt am Ziel +10 (danach neuer Auftrag in einer zufälligen Zelle) und sonst −30. Die Ortung meldet nach jeder Aktion „Stirnwand“ (Zellen 0
und 3) oder „Regalgang“ (Zellen 1 und 2) und stimmt mit der Sensorgüte q. Eine Aktion, die nur Information kauft, gibt es hier nicht.

**Bewertung.** Die Aufgabe läuft immer weiter (Dauerbetrieb): jeder spätere Schritt zählt 0,95-mal so viel wie der davor. Am Anfang ist jeder Zustand
gleich wahrscheinlich. Der **Ertrag** ist die erwartete Summe; er wird berechnet, nicht aus Stichproben geschätzt.

**Zum Vergleich:** **Belief-optimal** ist die beste Politik überhaupt, exakt berechnet, ohne Annahme über ihre Form. **Blind** ist die beste Politik ganz
ohne Meldungen. **Reaktiv** wählt je letzter Meldung eine feste Aktion. Der **verfehlte Anteil** ist (Belief-optimal − Regel) / (Belief-optimal − blind):
0 = so gut wie das Optimum, 1 = so, als gäbe es den Sensor nicht, über 1 schlechter als ohne Sensor.
"""

TAB1_TIGER = ("Geöffnet wird die Gegentür, sobald eine Seite **n Meldungen mehr** hat als die andere (nach dem Öffnen beginnt die Zählung neu). "
              "Mehr Vorsprung heißt: man wartet länger und ist sicherer.")
TAB1_GANG = ("Rechts fahren, bis die Wahrscheinlichkeit für die Zielzelle mindestens **s** ist, dann abliefern. Diese Regel schaut nur auf eine Zahl "
             "des Beliefs. Die Kurve ist vorgerechnet (s in Schritten von 1 %); das grüne Band sind die besten Schwellen.")
TAB2_TIGER = ("Die Linie ist der Belief, dass der Tiger rechts ist. In der blauen Mitte wird gehört, in den orangen Rändern geöffnet. Darunter steht die "
              "Meldung, die vor der Entscheidung ankam (L = links, R = rechts, – = keine mit Aussage), und die Aktion (H = hören, ◀ = links öffnen, ▶ = rechts öffnen).")
TAB2_GANG = ("Oben der Belief über die vier Zellen (je dunkler, desto wahrscheinlicher), in der Mitte die eine Zahl, nach der entschieden wird: "
             "P(Zielzelle). Darunter Meldung (S = Stirnwand, G = Regalgang) und Aktion (→ rechts, ▼ abliefern).")


def hoergebiet_text(tabelle):
    """Satz unter dem Band über q, aus den vorgerechneten Grenzen (q >= 0,6)."""
    z = [e for e in tabelle if e["q"] >= 0.6 - 1e-9]
    b = [e["b_grenze"] for e in z]
    n = [e["n_stern"] for e in z]
    klein = next(e for e in tabelle if abs(e["q"] - 0.55) < 1e-9)
    return (f"Für die berechneten q von 60 % bis 99 % liegt die Grenze b\\*, ab der die optimale Politik öffnet, zwischen {E.prozent(min(b), 1)} und "
            f"{E.prozent(max(b), 1)}. "
            f"Was sich mit q ändert, ist der nötige Vorsprung: {max(n)} Meldungen bei q = {E.prozent(z[n.index(max(n))]['q'])}, "
            f"nur {min(n)} bei q = {' und '.join(E.prozent(e['q']) for e in z if e['n_stern'] == min(n))}. "
            "Die nötige Sicherheit ist also fast dieselbe, nur wird sie bei gutem Gehör "
            f"schneller erreicht. Bei schwächerem Gehör liegt die Grenze etwas tiefer (q = 55 %: {E.prozent(klein['b_grenze'], 1)}). "
            "Gilt für den Preis 1 je Hören, +10 für die richtige und −100 für die Tigertür und den Faktor 0,95; ändert sich der Preis, ändert sich die Grenze.")


def unten_text(daten):
    """Satz zu den Schwellen unter 50 %, die nicht in der Kurve stehen."""
    unten = daten["unten"]
    verlauf = ("fällt der Ertrag auf dem Raster von 1 % mit s nirgends (er steigt oder bleibt gleich)" if E.faellt_nirgends(unten)
               else "schwankt der Ertrag")
    return (f"Unter 50 %, links vom Bild, {verlauf}: von {E.zahl(unten[0])} bei s = 0 (immer sofort abliefern) "
            f"bis {E.zahl(unten[-1])} bei s = 49 %.")


def raster_text(daten):
    """Hinweis, wenn die Beliefs für die Regelbewertung gröber als auf 0,0001 zusammengelegt wurden (sonst leer)."""
    if daten["raster"] <= 1e-4:
        return ""
    stellen = f"{daten['raster']:g}".replace(".", ",")
    return f"Bei dieser Ortungsgüte sind die Beliefs für die Regelbewertung auf {stellen} zusammengelegt (sonst 0,0001)."


def links_text(daten):
    if daten["anteile"][0] == 0:
        return "Die optimale Politik fährt bei dieser Ortungsgüte nie nach links."
    return f"Die optimale Politik fährt bei dieser Ortungsgüte zu {E.prozent(daten['anteile'][0], 1)} nach links."


def beliefs_tabelle(beliefs):
    """Markdown: Vorgeschichten aus Meldungen gegen verschiedene Beliefs (10 Nachkommastellen) unter der optimalen Politik."""
    ts = [2, 4, 6, 8, 10, 12]
    zeile = lambda name, werte: f"| {name} | " + " | ".join(str(w) for w in werte) + " |"
    tiger = {e["t"]: e for e in beliefs["tiger"]}
    gang = {e["t"]: e for e in beliefs["gang"]}
    return "\n".join([
        "| Schritte t | " + " | ".join(str(t) for t in ts) + " |",
        "|---|" + "---|" * len(ts),
        zeile("Vorgeschichten aus Meldungen (2ᵗ)", [tiger[t]["vorgeschichten"] for t in ts]),
        zeile("Tiger q = 0,85: verschiedene Beliefs", [tiger[t]["beliefs"]["10"] for t in ts]),
        zeile("Gang q = 0,9: verschiedene Beliefs", [gang[t]["beliefs"]["10"] for t in ts]),
    ])


def beliefs_raster_text(beliefs):
    g = beliefs["gang"][-1]["beliefs"]
    return (f"Beim Gang hängt die Zahl am Runden: nach 12 Schritten sind es auf 2 / 4 / 6 / 10 Stellen {g['2']} / {g['4']} / {g['6']} / {g['10']}. "
            "Alle 4096 Beliefs sind verschieden, die meisten aber nur knapp.")


BELIEF_RECHNUNG = f"""
**Belief fortschreiben, in zwei Zeilen.** Nach Aktion a und Meldung o:

1. Vorhersage: b̃(s') = Σₛ P(s' | s, a) · b(s)
2. Korrektur: b'(s') = P(o | s', a) · b̃(s') / Σ P(o | ·, a) · b̃(·)

Das ist der diskrete Bayes-Filter; er ist in [HMM-Dekodieren]({HMM}) Schritt für Schritt erklärt. Hier ist der Belief nicht Ergebnis, sondern der
**Zustand, über dem entschieden wird**.

**Beim Tiger genügt ein Zähler:** Zwei entgegengesetzte Meldungen heben sich auf; nach k Meldungen Vorsprung ist b = qᵏ / (qᵏ + (1 − q)ᵏ).

**Sofort gegen nachhören:** Allein den nächsten Schritt betrachtet ist Öffnen oberhalb von b = 0,9 besser als Hören (110 b − 100 > −1). Die optimale Politik
wartet bei q = 0,85 trotzdem bis etwa 0,960, weil eine weitere Meldung den Schritt wert ist.
"""

BEGRIFFE = """
* **Belief:** Wahrscheinlichkeit jedes Zustands nach allen Meldungen und eigenen Aktionen.
* **Schwellenregel:** handeln, sobald eine Zahl des Beliefs eine Schwelle erreicht (Tiger: Vorsprung n; Gang: P(Zielzelle) ≥ s).
* **Grenze b\\*:** kleinste Wahrscheinlichkeit für eine Seite, ab der die Belief-optimale Politik beim Tiger öffnet. Zwischen 1 − b\\* und b\\* liegt das Hörgebiet.
* **Most-likely-State:** so handeln, als läge der wahrscheinlichste Zustand vor. Beim Tiger öffnet das auch am Start, wo beide Seiten gleich wahrscheinlich
  sind, und nach jedem Öffnen: es ist „sofort öffnen, nie hören“.
* **Belief-optimal, blind, reaktiv, verfehlter Anteil:** wie oben in „So funktioniert die Demo“.
"""

GRENZEN = """
* Das Modell (Übergänge, Meldungen, Belohnungen) ist **bekannt**. Lernen ohne Modell ist ein eigenes Thema der Reihe.
* Die Schwellenform ist für den Tiger und den Gang mit **Ziel an der Wand** gezeigt. Läge das Ziel in der Mitte, wäre „rechts, bis“ keine sinnvolle Regel; das wurde nicht gemessen.
* Die „beste Schwelle“ im Gang ist eine Zahl auf einem Raster (hier 1 %).
* Die Grenze b\\* von rund 96 % gehört zum Preis 1 je Hören, +10 für die richtige und −100 für die Tigertür und dem Dauerbetrieb mit Faktor 0,95. Sie ist kein allgemeiner Wert.
* Was passiert, wenn man ein **falsches q** annimmt, wird nicht untersucht.
* Ein Lauf im zweiten Reiter ist ein Beispiel mit einem Zufalls-Seed, keine Messung.
"""

MATHE = """
**Lesehilfe.** Gegeben: Zustände, Aktionen, Meldungen, die Übergangs- und Meldungswahrscheinlichkeiten und die Belohnungen. Gesucht: eine Politik, die aus dem
Belief eine Aktion macht und den erwarteten Ertrag im Dauerbetrieb maximiert.

| Symbol | Bedeutung |
|---|---|
| s, a, o | Zustand, Aktion, Meldung |
| T, Z, R | Übergangswahrscheinlichkeit, Meldungswahrscheinlichkeit, Belohnung |
| b | Belief (Wahrscheinlichkeit je Zustand) |
| γ = 0,95 | Gewicht je Schritt |
| q | Sensorgüte |

Belief-optimaler Ertrag (Bellman-Gleichung über dem Belief), mit b'ₐₒ aus der Fortschreibung:

$$V^*(b)=\\max_a\\Big[\\sum_s b(s)R(s,a)+\\gamma\\sum_o P(o\\mid b,a)\\,V^*(b'_{a,o})\\Big]$$

Schwellenregel beim Tiger (Zähler k, Vorsprung n):

$$\\pi(k)=\\begin{cases}\\text{hören} & |k|<n\\\\ \\text{Gegentür öffnen} & |k|\\ge n\\end{cases}\\qquad b_n=\\frac{q^n}{q^n+(1-q)^n}$$

Ertrag der Regel: lineares Gleichungssystem über die Zählerstände −n … n (nach dem Öffnen zurück auf 0), unabhängig vom Belief-optimalen Löser.

Schwellenregel im Gang: rechts, solange b(Zielzelle) < s, sonst abliefern.
"""
