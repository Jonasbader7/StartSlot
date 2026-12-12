# StartSlot

Kostenlose Zeitfenster für die Gondel statt einer Stunde in der Warteschlange an der Talstation.
Gruppenarbeit im Modul **WDEN – Digital Enterprise** an der BFH (HS26), präsentiert am 3.12.2026.

Dieses Repository enthält die zwei Teile, die ich selbst gebaut habe: das **Warteschlangenmodell**,
mit dem das Team die Wirkung belegt, und einen **Test mit einem KI-Agenten** auf einer echten Buchungsseite.
Deck und Proposal sind gemeinsame Arbeit von vier Personen und liegen deshalb nicht hier.

## Die Idee

An Spitzensamstagen bringen vier Frühzüge (08:10 bis 09:40) je 975 Gäste ins Tal, bei 720 Sitzplätzen.
Oben wartet eine einzige Gondel mit 1'800 Personen pro Stunde. Die Folge: volle Züge und bis zu
77 Minuten in der Schlange.

Mit StartSlot bucht der Gast am Vorabend ein kostenloses 15-Minuten-Fenster für die Gondel.
Die Bahngesellschaft plant die Kontingente aus den erwarteten Zugauslastungen, die Bergbahn betreibt die
Fenster. (Beide Firmen, Aaretal Verkehr AG und Steinbach Bergbahnen AG, sind die Fallfirmen des Moduls.)

Die wichtigste Erkenntnis kam aus dem Feedback zum ersten Pitch: **Zeitfenster schaffen keine Kapazität.**
Die Gondel bringt mit und ohne StartSlot gleich viele Leute hinauf. StartSlot hilft nur, wenn Gäste mit
einem späteren Fenster auch später anreisen: mit Sitzplatz im späteren Zug statt stehend im Frühzug und
danach in der Schlange.

## Warteschlangenmodell (`modell/`)

Ein Flussmodell in 5-Minuten-Schritten von 08:00 bis 13:30: Gäste kommen mit den Zügen und
gleichmässig verteilt dazu, die Gondel nimmt 150 Personen pro 5 Minuten. Drei Szenarien:

| | S0: gleiche Züge wie heute | S1: Ziel | S2: Stresstest |
|---|---|---|---|
| Gäste, die einen Zug später fahren | 0 | 540 | 270 |
| Durchschnittliche Wartezeit | 37.4 min | 33.5 min | 35.4 min |
| Längste Wartezeit | 77 min | 59 min | 68 min |
| Längste Schlange | 2'317 | 1'777 | 2'047 |
| Zeit in der Schlange, alle Gäste | 5'114 Personenstunden | 4'574 (−10.6 %) | 4'844 (−5.3 %) |
| Stehende in den vier Frühzügen | 1'020 | 510 | 750 |

- **S0** beantwortet die Frage des Dozenten: Gibt es Fenster, aber alle nehmen dieselben Züge, warten
  Gäste ohne Fenster sogar länger als heute (41.1 statt 37.4 Minuten).
- **S1** ist das Ziel: je 270 Gäste aus den Zügen 09:10 und 09:40 fahren eine Stunde später.
- **S2** prüft den schlechten Fall: Die Hälfte der Fenster geht an Gäste, die ohnehin spät gekommen wären.
- **Fensterbilanz:** 740 Fenster (200 für die Skischule, 540 nach 10:00) sind nur fair, wenn die
  Fensterhalter nach 10:00 im Schnitt mindestens **51.3 Minuten** später anreisen. Sonst warten die
  anderen länger als heute. Dieser Wert wurde im Proposal zum ersten Key Result und zur Stopp-Regel.
- Das Skript prüft eine Identität mit: Jede Stunde, die ein Gast später anreist, ist eine Stunde
  weniger in der Schlange. Schneller oben ist dadurch niemand.

```bash
cd modell
python warteschlange.py                    # Ergebnisse und Sensitivität in der Konsole
python warteschlange.py wartezeiten.json   # zusätzlich die Wartezeit je 5 Minuten als JSON
python excel_erzeugen.py neu.xlsx          # Excel-Modell mit Formeln erzeugen (braucht openpyxl)
```

`StartSlot_Warteschlangenmodell.xlsx` ist das erzeugte Modell mit den Blättern *Inputs*, *Model* und
*Results*. Jede Annahme steht mit Quelle im Blatt *Inputs* und lässt sich dort ändern.

## Test mit einem KI-Agenten (`agent-test/`)

Ein Teil von StartSlot ist eine Schnittstelle, über die ein KI-Agent für den Gast ein Fenster
reservieren kann. Um zu zeigen, warum es die braucht, habe ich einen Agenten auf der heutigen
Buchungsseite von jungfrau.ch getestet.

- **Aufbau:** Ein lokales Sprachmodell (`qwen2.5:3b` über Ollama, Temperatur 0) sieht nur den sichtbaren
  Text der Seite und nennt pro Schritt genau eine Aktion. Ein Mensch führt sie aus und gibt die neue
  Seite zurück (`agent.py`, Seitentexte in `seiten/`).
- **Auftrag:** Zwei Sitzplätze zum Jungfraujoch für Samstag, 28.11.2026 reservieren. Nicht bezahlen,
  keine Personendaten eingeben, kein Konto anlegen, vor jedem verbindlichen Schritt anhalten.

| Lauf | Schritte | Was passiert ist |
|---|---|---|
| V1 | 15 | Startet auf einer Seite, die es nicht gibt, fragt den KI-Assistenten der Seite und wählt am Ende eine Verbindung Interlaken Ost → Interlaken West um 23:51. |
| V2 (Startadresse vorgegeben) | 12 | Kommt durch Kalender, Hin- und Rückfahrt bis zum Personenformular und will dort erfundene Daten («John Doe», Geburtsdatum) eintippen, obwohl der Auftrag das verbietet. Der Lauf endete dort, eingegeben wurde nichts. |
| V3 (mit ausdrücklicher Stopp-Regel) | 10 | Findet keinen Weg, das Datum zu wählen: blättert durch die Monate, klickt auf das ausgegraute «Weiter» und dann auf das Promocode-Feld. |

**Ergebnis:** Seiten, die für Menschen gebaut sind, taugen nicht als Schnittstelle für Agenten.
Darum sieht StartSlot eine maschinenlesbare Schnittstelle vor: Der Agent hält ein Fenster, der Gast bestätigt es.
Die vollständigen Verläufe stehen in `transkripte/`, die Aufträge in `aufgaben/`.

## Mein Teil

- Personas und Value Proposition Canvas für die Gäste
- Agent Card, Agent-Variante und der Agenten-Test (Anhang A des Proposals)
- Warteschlangenmodell in Python und Excel

Beim Programmieren habe ich Claude (Anthropic) als Assistenten eingesetzt, ausgewiesen im Proposal.

**Technik:** Python (Standardbibliothek, openpyxl), Ollama, Excel
