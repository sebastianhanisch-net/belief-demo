# Wie sicher muss man sein? Entscheiden mit dem Belief

Man sieht den Zustand nicht, sondern bekommt nur unzuverlässige Meldungen. Was muss man sich merken, und wie entscheidet man damit? Bei bekanntem Modell genügt der **Belief** (die Wahrscheinlichkeit jedes Zustands nach allem, was gemeldet wurde und was man getan hat), und in zwei kleinen Welten reicht dafür eine einfache Regel: **handle, sobald du sicher genug bist**.

**[→ Demo live ausprobieren](https://sebastianhanisch-belief-demo.streamlit.app/)** · [GitHub](https://github.com/sebastianhanisch-net/belief-demo)

Teil der Reihe „Teilbeobachtbare Entscheidungen“: [Reicht die letzte Meldung?](https://github.com/sebastianhanisch-net/verdeckter-zustand-demo), [Was ist ein Belief wert?](https://github.com/sebastianhanisch-net/belief-wertfunktion-demo), [Abkürzungen beim Entscheiden unter Unsicherheit](https://github.com/sebastianhanisch-net/punktbasiert-demo), [Wie weit zurück?](https://github.com/sebastianhanisch-net/gedaechtnis-fenster-demo), [Lernen, ohne alles zu sehen](https://github.com/sebastianhanisch-net/pomdp-lernen-demo) und [Welches Verfahren wann?](https://github.com/sebastianhanisch-net/pomdp-verfahrenswahl-demo).

## Was man sieht

1. **Wie sicher muss man sein?** Der Ertrag der Schwellenregel über der verlangten Sicherheit, mit Linien für Belief-optimal und blind. Beim Tiger dazu das **Hörgebiet**: die Belief-Grenze b\*, ab der geöffnet wird, über der Sensorgüte.
2. **Der Belief unterwegs:** ein Lauf von 30 Schritten, Belief je Schritt, darunter Meldung und Aktion, der wahre Zustand abschaltbar.
3. **Fachteil:** Fortschreibung des Belief (der Bayes-Filter selbst ist in [HMM-Dekodieren](https://github.com/sebastian-hanisch/hmm-decode-demo) erklärt), die Zahl verschiedener Beliefs, Begriffe.

Zwei Welten: **Tiger** (hören kostet 1, die richtige Tür bringt +10, die Tigertür −100, nach dem Öffnen liegt der Tiger neu) und **Lagerroboter im Gang** (vier Zellen, Ziel an der Wand, Bewegung gelingt in 90 % der Fälle, Schritt −1, Abliefern am Ziel +10, sonst −30, die Ortung meldet „Stirnwand“ oder „Regalgang“). Sensorgüte q = Wahrscheinlichkeit, dass die Meldung stimmt. Alle Werte gelten im **Dauerbetrieb** (jeder spätere Schritt zählt 0,95-mal so viel) mit gleichverteiltem Start-Belief und werden berechnet, nicht aus Stichproben geschätzt.

## Kernaussage

Entschieden wird nicht danach, was gerade am wahrscheinlichsten ist, sondern danach, wie sicher man ist; der Belief sagt, wie sicher.

Beim Tiger (q = 0,85, Preis 1 je Hören, Fehlöffnung −100) bringt Öffnen nach der ersten Meldung (85 % sicher) −73,59; bei zwei Meldungen Vorsprung (97 % sicher) zu öffnen bringt 19,37 und damit so viel wie Belief-optimal. Im Gang (q = 0,9) bringt Abliefern schon ab 50 % 26,10, ab 90 bis 94 % dagegen 34,06, so viel wie Belief-optimal.

## Zahlen

**Tiger, q = 0,85.** „Vorsprung n“: die Gegentür öffnen, sobald eine Seite n Meldungen mehr hat.

| Vorsprung n | Sicherheit beim Öffnen | Ertrag |
|---|---|---|
| 0 | 50,0 % | −900,00 |
| 1 | 85,0 % | −73,59 |
| 2 | 97,0 % | 19,37 |
| 3 | 99,5 % | 16,26 |
| 4 | 99,9 % | 8,64 |

Vorsprung 0 heißt „sofort öffnen, nie hören“; so verhält sich Most-likely-State (immer so handeln, als läge der wahrscheinlichste Zustand vor) beim Tiger, weil beide Seiten am Start und nach jedem Öffnen gleich wahrscheinlich sind. Blind und reaktiv (feste Aktion je letzter Meldung) bringen hier −20,00.

**Tiger über die Sensorgüte.** b\* ist die Belief-Grenze, ab der die Belief-optimale Politik öffnet; n\* der nötige Vorsprung, b_n\* die Sicherheit, die er gibt.

| q | n\* | b_n\* | b\* | Belief-optimal |
|---|---|---|---|---|
| 0,55 | 14 | 94,3 % | 93,7 % | −19,81 |
| 0,58 | 10 | 96,2 % | 94,8 % | −18,91 |
| 0,6 | 8 | 96,2 % | 95,2 % | −17,81 |
| 0,65 | 6 | 97,6 % | 95,8 % | −13,75 |
| 0,7 | 4 | 96,7 % | 96,0 % | −7,69 |
| 0,75 | 3 | 96,4 % | 96,1 % | −0,50 |
| 0,8 | 3 | 98,5 % | 96,1 % | 8,97 |
| 0,85 | 2 | 97,0 % | 96,0 % | 19,37 |
| 0,9 | 2 | 98,8 % | 95,9 % | 33,14 |
| 0,95 | 2 | 99,7 % | 96,0 % | 43,15 |
| 0,96 | 2 | 99,8 % | 96,0 % | 44,72 |
| 0,97 | 1 | 97,0 % | 95,7 % | 55,03 |
| 0,99 | 1 | 99,0 % | 95,0 % | 76,46 |

Bei den berechneten q von 0,6 bis 0,99 liegt b\* zwischen 95,0 % und 96,1 % (auf einem feineren Raster in Schritten von 0,0025 bis 96,2 %): Die nötige Sicherheit hängt dort kaum an q, nur der Weg dorthin (8 Meldungen Vorsprung bei q = 0,6, eine bei q = 0,97). Bei kleinerem q liegt die Grenze tiefer. Diese Grenze gehört zum Preis 1 je Hören, +10 für die richtige und −100 für die Tigertür und dem Faktor 0,95.

Betrachtet man nur den nächsten Schritt, ist Öffnen oberhalb von b = 0,9 besser als Hören (110 b − 100 > −1); die optimale Politik wartet bei q = 0,85 trotzdem bis etwa 0,960.

**Gang (Ziel an der Wand).** Regel: rechts fahren, bis P(Zielzelle) ≥ s, dann abliefern. Die besten s stammen aus einem Raster von 1 %.

| q | Belief-optimal | blind | beste s | Ertrag dort | s = 50 % | s = 75 % | s = 99 % |
|---|---|---|---|---|---|---|---|
| 0,7 | 22,15 | 17,73 | 92 % | 22,15 | −17,95 | 17,47 | 16,40 |
| 0,8 | 27,41 | 17,73 | 91 % | 27,41 | 3,42 | 15,36 | 20,59 |
| 0,9 | 34,06 | 17,73 | 90 bis 94 % | 34,06 | 26,10 | 29,20 | 26,01 |
| 0,95 | 39,10 | 17,73 | 88 bis 90 % | 39,10 | 36,17 | 37,76 | 29,55 |
| 1,0 | 46,61 | 17,73 | 88 bis 89 % | 46,61 | 15,52 | 46,39 | 43,85 |

Der verfehlte Anteil (Belief-optimal − Regel) / (Belief-optimal − blind) der besten Schwelle ist bei diesen fünf q höchstens 0,0001, und die optimale Politik fährt nie nach links. Reaktiv bringt in allen fünf Fällen −20,00. Bei s = 0, also immer sofort abliefern, sind es −586,89; zwischen s = 0 und 49 % fällt der Ertrag bei keinem der fünf q (Raster von 1 %): Er steigt oder bleibt gleich (bei q = 1,0 in 26 von 49 Schritten gleich).

Bei q = 0,7 sind die Beliefs für die Regelbewertung auf 0,001 zusammengelegt (sonst 0,0001); an den hier genannten Stellen ändert das nichts.

## Wie breit gilt das?

Eine Zufallsstichprobe (Tiger) und ein Raster von Varianten (Gang), gespeichert in `daten/blf_breite.json`. Die Zahlen gelten für diese Ziehung und dieses Raster, nicht allgemein.

**200 zufällige Tiger** (q gleichverteilt zwischen 0,5 und 1, Preis je Hören logarithmisch zwischen 0,05 und 20, Tigertür −200 bis −20, richtige Tür 5 bis 30; Dauerbetrieb). Alle 200 sind gelöst, und bei allen 200 erreicht die beste Zählerstand-Regel (Vorsprung n von 0 bis 40, dazu „nie öffnen“) Belief-optimal (Unterschied höchstens 0,0001). Der nötige Vorsprung reicht in dieser Ziehung von 0 bis 37; in 3 Fällen ist „sofort öffnen“ am besten, in 1 Fall „nie öffnen“.

**81 Gang-Varianten** (3, 4 oder 5 Zellen, Ziel an der Wand; die Bewegung misslingt mit Wahrscheinlichkeit 0, 0,1 oder 0,3; Fehlabliefern −10, −30 oder −100; q = 0,8, 0,9 oder 1,0), 14 Schwellen s zwischen 50 und 99 %:

* 65 Varianten sind gelöst, 16 nicht (4 mit vier, 12 mit fünf Zellen): Dort überschreitet die exakte Lösung die Rechengrenze (mehr als 600 Vektoren oder mehr als 24 000 in einer Zwischenmenge). Über die ungelösten sagt die Messung nichts.
* Die gelösten sind eher die leichten Fälle: Alle 16 ungelösten haben eine fehlerhafte Ortung (q < 1).
* Bei 1 der 65 ist der Sensor höchstens 1 Ertragspunkt wert; dort wird kein verfehlter Anteil angegeben.
* Von den übrigen 64 verfehlt die beste Schwelle bei 55 höchstens den Anteil 0,001 und bei allen 64 höchstens 0,031. 27 der 64 haben eine fehlerfreie Ortung (q = 1,0), dort verfehlt keine mehr als 0,001; bei q < 1 sind es 28 von 37.
* Für die drei Varianten mit dem größten Anteil sinkt er mit einem feineren Raster (0,90 bis 0,995 in Schritten von 0,005) auf 0,012, 0,005 und 0,000. Alle diese Anteile sind obere Schranken, weil nur Raster durchsucht wurden.
* Die kleinste beste Schwelle liegt auf dem groben Raster zwischen 60 und 98 %; kein s gehört bei mehr als 28 der 64 zu den besten.
* In keiner der 65 fährt die optimale Politik je nach links.

## Wie viele verschiedene Beliefs entstehen

Unter der Belief-optimalen Politik, Beliefs auf 10 Stellen gerundet:

| Schritte t | 2 | 4 | 6 | 8 | 10 | 12 |
|---|---|---|---|---|---|---|
| Vorgeschichten aus Meldungen (2ᵗ) | 4 | 16 | 64 | 256 | 1024 | 4096 |
| Tiger q = 0,85: verschiedene Beliefs | 3 | 5 | 5 | 5 | 5 | 5 |
| Gang q = 0,9: verschiedene Beliefs | 4 | 16 | 64 | 256 | 1024 | 4096 |

Beim Tiger sind es wenige, weil nur der Vorsprung zählt. Im Gang entsteht nach 12 Schritten für jede der 4096 Vorgeschichten ein eigener Belief (beim Runden auf 2 / 4 / 6 Stellen sind es 96 / 766 / 2807), und entschieden wird trotzdem nach einer Zahl: P(Zielzelle).

## Von Hand mitrechnen

**Gang, q = 0,9, zweimal „rechts“.** Start (1/4, 1/4, 1/4, 1/4).

1. Nach „rechts“: (1/40, 1/4, 1/4, 19/40). Meldung „Stirnwand“: (9/200, 1/20, 1/20, 171/200), also P(Zielzelle) = 0,855.
2. Nach „rechts“: (9/2000, 91/2000, 1/20, 9/10). Meldung „Regalgang“: (1/392, 13/56, 25/98, 25/49), also P(Zielzelle) = 0,510.

Eine einzige unpassende Meldung senkt P(Zielzelle) von vorhergesagten 0,90 auf 0,51: noch nicht abliefern.

**Tiger, q = 17/20**, b = P(Tiger rechts). Zweimal „hört rechts“: b = 1/2 → 17/20 → 289/298; ein „hört links“ danach führt zurück auf 17/20. Zwei entgegengesetzte Meldungen heben sich auf, deshalb genügt der Zähler. Die Brüche stehen in `tests/test_oracle_belief.py`.

## Grenzen

* Das Modell (Übergänge, Meldungen, Belohnungen) ist bekannt. Lernen ohne Modell ist ein eigenes Thema der Reihe.
* Die Schwellenform ist für den Tiger und den Gang mit **Ziel an der Wand** gezeigt. Mit dem Ziel in der Mitte wäre „rechts, bis“ keine sinnvolle Regel; das wurde nicht gemessen.
* Die besten Schwellen im Gang sind Zahlen eines Rasters.
* Die Grenze von rund 96 % ist kein allgemeiner Wert; sie gehört zu den Kosten oben.
* Ein falsch angenommenes q wird nicht untersucht.

## Literatur

* K. J. Åström, [Optimal control of Markov processes with incomplete state information I](https://lup.lub.lu.se/record/8867084), Journal of Mathematical Analysis and Applications 10 (1965), S. 174–205. Bei endlich vielen Schritten hängt die optimale Regel in jedem Schritt nur von den bedingten Zustandswahrscheinlichkeiten (dem Belief) und der Schrittnummer ab, und der Wert erfüllt eine Rekursion darüber (Satz 1, S. 184).
* L. P. Kaelbling, M. L. Littman, A. R. Cassandra, [Planning and acting in partially observable stochastic domains](https://people.csail.mit.edu/lpk/papers/aij98-pomdp.pdf), Artificial Intelligence 101 (1998), S. 99–134. Abschnitt 5.1 beschreibt das Tiger-Problem mit den hier benutzten Zahlen (0,85, −1, −100, +10), Abschnitt 5.4 die Regel, zu horchen, bis eine Seite zwei Meldungen Vorsprung hat.
* A. R. Cassandra, L. P. Kaelbling, M. L. Littman, [Acting optimally in partially observable stochastic domains](https://cdn.aaai.org/AAAI/1994/AAAI94-157.pdf), AAAI 1994: dieselbe Regel beim Tiger mit Gehörgüte 0,85.

Die Schwellenregel beim Tiger ist also bekannt; diese Demo beansprucht daran nichts Neues.

## Verwandte Demos

* [HMM-Dekodieren](https://github.com/sebastian-hanisch/hmm-decode-demo): derselbe Filter, aber er schätzt nur, er entscheidet nicht.
* [Werkzeugwechsel](https://github.com/sebastianhanisch-net/werkzeugwechsel-demo): Filter mit Risikoschwelle bei unscharfer Messung.
* [Verfahrenswahl bei Entscheidungen](https://github.com/sebastian-hanisch/entscheidung-verfahrenswahl-demo) und [Diagnose-Testfolge](https://github.com/sebastian-hanisch/diagnose-testfolge-demo): Belief und Aufhören bei einer einzelnen Entscheidung. Hier hat die Welt eine eigene Dynamik (Neustart, Bewegung, neuer Auftrag), und der Betrieb läuft weiter.
* [Bandit-Optimum](https://github.com/sebastianhanisch-net/bandit-optimum-demo): ein Belief über unbekannte Erfolgsquoten, ohne Zustandswechsel.

## Lokal starten

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Tests und Neurechnen

```bash
pip install -r requirements-dev.txt
pytest tests/ -q
```

Die Suite hat 153 Tests (Handrechnung und zweite Rechenwege, Eigenschaften, Urteilssätze, App mit AppTest, Zahlen dieser README gegen `blf_gang.json`, `blf_tiger.json` und `daten/blf_breite.json`).

Vorgerechnete Werte neu rechnen:

```bash
python blf_precompute.py     # Werte des Gangs und die Grenze b* (etwa vier Minuten)
python tools/blf_breite.py   # die Breitenmessung: rechnet nur fehlende Einträge; für eine volle Neurechnung vorher daten/blf_breite.json löschen (dann gut 20 Minuten)
```

## Aufbau

| Datei | Inhalt |
|---|---|
| `app.py` | Streamlit-Oberfläche |
| `rw_pomdp.py`, `rw_rng.py` | gemeinsamer Kern der Reihe: Modelle, Belief-Filter, exakte Lösung, Bewertung, Zufall (SplitMix64) |
| `blf_schwelle.py` | Schwellenregeln, Zählerkette, Grenze b\* |
| `blf_lauf.py` | ein Lauf für den zweiten Reiter |
| `blf_evaluation.py`, `blf_texte.py`, `blf_charts.py` | Urteile und Zahlenformat, Texte, Bilder |
| `blf_presets.py`, `blf_constants.py`, `blf_layout.py` | Schnellstart und Permalink, feste Werte, fester Kopf |
| `blf_precompute.py`, `blf_gang.json`, `blf_tiger.json` | vorgerechnete Werte |
| `tools/blf_breite.py`, `daten/blf_breite.json` | Breitenmessung |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
