# Bauanleitung Heimlieger v2

Zwölf Schritte vom Profil zum fahrenden Auto. Im Bild ist jeweils **orange, was neu dazukommt**. Nach jedem Schritt steht eine Prüfung. Erst wenn sie klappt, geht es weiter.

> **Stand: Entwurf, noch nicht gebaut.** Die Kaufteile sind im CAD vereinfacht. Lochbilder und Anschlussmaße kennt man erst, wenn die Teile auf dem Tisch liegen. Das Fahrzeug hat keine Straßenzulassung, Probefahrten gehören auf abgesperrtes Privatgelände.

**Dazu gehören:** [Stückliste](Stueckliste.md) · [Schnittliste](Schnittliste.md) · [Auslegung](Auslegung.md) · [Konzept](Konzept.md)

![Ansichten mit Hauptmaßen](../images/v2/ansichten.jpg)

## Bevor du anfängst

**Werkzeug:** Kappsäge mit Alublatt, Standbohrmaschine, Gewindebohrer M8, Stichsäge, Nietzange, Drehmomentschlüssel, Multimeter, Crimpzange, zwei Unterstellböcke. Schweißen musst du nicht, wenn du das Achs-Set mit Schwingenrahmen kaufst.

**Diese sechs Maße zuerst am echten Teil nehmen.** Sie stehen oben in [`modell.py`](../../cad/v2/modell.py) und verschieben sonst das halbe Auto:

| Maß | Im Modell | Wirkt auf |
|---|---:|---|
| Hinterachse, Außenkante Nabe bis Nabe | 760 mm | Spur, Karosseriebreite |
| Lochkreis der Naben vorn und hinten | offen | Adapterscheiben |
| Raddurchmesser und Reifenbreite | 416 / 100 mm | Radläufe, Höhe |
| Querlenker unten / oben | rund 290 / 200 mm | Lage der Lenkerböcke |
| Abstand der Kugelköpfe am Achsschenkel | 150 mm | Höhe der oberen Böcke |
| Akku | 260 × 180 × 273 mm | Akkuwanne |

**Verschraubung:** Im Rahmen M8, Festigkeit 8.8, mit Nutenstein und mittelfester Schraubensicherung. Anzugsmoment nach Angabe des Profilherstellers, für Nut 8 in Stahl meist um 25 Nm. Jede fertige Schraube bekommt einen Strich mit Lackstift. So siehst du später, ob sie sich gelöst hat.

## Schritt 1: Rahmen

![Schritt 1](../images/v2/schritt1.jpg)

1. Alle Profile nach Schnittliste sägen und entgraten.
2. Die zwei Längsholme 80 × 40 hochkant auf eine ebene Fläche legen, Mitte zu Mitte 360 mm.
3. Sieben Querträger dazwischen setzen. Abstand von der Hinterachsmitte nach vorn: 330, 600, 820, 1130, 1420, 1600 und 1830 mm. Ihre Unterkante ist bündig mit dem Holm.
4. Ausleger bei 330, 870 und 1410 mm außen anschrauben, daran die Schweller.
5. Hinten die beiden Stützen, die Heckträger und die schrägen Streben montieren. Die Strebe macht aus dem Ganzen ein festes Dreieck. Ohne sie trägt das Heck die Federkräfte nicht.
6. Vorn den Federturm mit Traverse aufsetzen.
7. Auf die Knoten bei 330, 1600, 1700 und 1830 mm zusätzlich 5-mm-Platten durchschrauben.

**Prüfen:** Beide Diagonalen messen. Der Unterschied darf höchstens 2 mm betragen. Der Rahmen kippelt auf ebenem Boden nicht.

## Schritt 2: Hinterachse

![Schritt 2](../images/v2/schritt2.jpg)

1. Schwingenlager unter den Querträger bei 330 mm schrauben.
2. Achse in die beiden Schwingen legen, Lager fetten, Schwinge einhängen.
3. Federbeine zwischen Schwinge und hintere Federtraverse setzen.
4. Motorplatte mit den beiden Haltern **auf die Schwinge** schrauben, nicht an den Rahmen. So bleibt die Kette beim Federn gleich lang.
5. Getriebemotor auf die Platte setzen, Langlöcher nach hinten zum Spannen. Ritzel (12 Zähne) und Kettenrad (37 Zähne) mit einem Lineal in eine Flucht bringen.
6. Kette auflegen und so spannen, dass sie sich in der Mitte rund 10 mm bewegen lässt. Kettenschutz aus Blech darüber.
7. Das Motorkabel bekommt eine lockere Schlaufe, weil die Achse federt.

**Prüfen:** Die Schwinge bewegt sich leicht, nichts streift auf 50 mm nach oben und 30 mm nach unten. Dreht man eine Nabe, dreht die andere gegenläufig. Das ist das Differenzial und richtig so. Die Kette läuft eine ganze Radumdrehung lang ohne enge Stelle.

## Schritt 3: Vorderachse

![Schritt 3](../images/v2/schritt3.jpg)

1. Untere Lenkerböcke an die Querträger bei 1600 und 1800 mm schrauben. Der vordere Bock braucht eine Platte bis zum Träger bei 1830 mm.
2. Obere Böcke auf die Längsholme setzen.
3. Querlenker einhängen, Achsschenkel zwischen die Kugelköpfe schrauben, Kronenmuttern mit Splint sichern.
4. Federbein unten am unteren Querlenker und oben am Federturm befestigen.

**Prüfen:** Auf jeder Seite muss das Rad frei ein- und ausfedern. Der Achsschenkel lässt sich von Hand ohne Ruckeln schwenken. Kein Kugelkopf ist am Anschlag.

## Schritt 4: Räder

![Schritt 4](../images/v2/schritt4.jpg)

1. Adapterscheiben bohren: innen der Lochkreis der Nabe, außen 4 × 100 mm.
2. Scheibe mit Senkschrauben auf die Nabe, Rad mit Radmuttern auf die Scheibe.
3. Reifendruck nach Angabe auf der Reifenflanke, eher im unteren Bereich.

**Prüfen:** Rad anheben und drehen, seitlicher Schlag höchstens 2 mm. Rahmen auf die Räder stellen und 100 kg Sandsäcke auf die Sitzfläche legen. Federvorspannung so einstellen, dass der Rahmen unten rund 22 cm über dem Boden liegt.

## Schritt 5: Lenkung

![Schritt 5, Blick von unten](../images/v2/schritt5.jpg)

1. Zahnstange hinter der Vorderachse unter den Rahmen schrauben, mittig.
2. Spurstangen an die Lenkhebel der Achsschenkel, beide gleich lang.
3. Lenkmotor über Kupplung mit dem Ritzel verbinden. Das Schneckengetriebe hält die Stellung auch ohne Strom.
4. Winkelsensor direkt ans Ritzel, nicht an den Motor. So misst er auch das Spiel mit.
5. Feste Anschläge setzen, sodass die Räder bei 32° stehen bleiben.

**Prüfen:** Spur mit zwei Latten an den Rädern messen: vorn 0 bis 2 mm enger als hinten. Von Anschlag zu Anschlag darf kein Reifen den Rahmen oder ein Federbein berühren, auch ganz eingefedert nicht.

## Schritt 6: Bremsen

![Schritt 6](../images/v2/schritt6.jpg)

Es gibt zwei getrennte Bremsen. Fällt eine aus, hält die andere.

| Bremse | Wirkt auf | Betätigt durch | Ohne Strom |
|---|---|---|---|
| Betriebsbremse | Vorderräder, hydraulisch | Linearantrieb am Hauptzylinder | offen |
| Federspeicher | Hinterräder, mechanisch | **Feder zieht an, Magnet hält offen** | **bremst** |

1. Scheiben und Sättel montieren. Hinten braucht es **zwei** Scheiben. Bei einer würde das Differenzial das andere Rad weiterrollen lassen.
2. Hydraulik füllen und entlüften.
3. Zugfeder auf den Seilzug der hinteren Sättel hängen. Der Haltemagnet hält sie gespannt, solange Strom fließt.

**Prüfen:** Stecker des Magneten ziehen. Die Hinterräder müssen sofort blockieren, und das beladene Fahrzeug muss auf einer Rampe mit 15 % Gefälle stehen bleiben. Das zehnmal wiederholen.

## Schritt 7: Akku und Elektrik

![Schritt 7](../images/v2/schritt7.jpg)

1. Wanne unter die Querträger bei 820 und 1130 mm schrauben, Akku mit zwei Spanngurten sichern.
2. Die Sicherung sitzt höchstens 15 cm vom Pluspol entfernt.
3. Elektrikkasten hinten auf die Federtraverse setzen. Hauptschalter außen am Heck.
4. Nach diesem Plan verkabeln:

```mermaid
flowchart LR
  A[Akku 48 V] --> F[Sicherung 100 A] --> H[Hauptschalter] --> S[Schütz]
  S --> V[Motorregler] --> M[Motor und Differenzial]
  H --> W1[Wandler 24 V] --> L[Lenkmotor]
  H --> W2[Wandler 12 V] --> E[Rechner, Licht, Sensoren]
  W1 --> N{Not-Aus-Kette}
  N --> S
  N --> B[Haltemagnet Federspeicher]
```

**Das Wichtigste daran:** Der Not-Aus trennt den Fahrmotor und lässt die Hinterräder bremsen. Die Lenkung behält dabei Strom, damit das Fahrzeug nicht unlenkbar ausrollt.

In die Not-Aus-Kette kommen in Reihe: Taster innen, Taster am Heck, Funk-Aus der Fernsteuerung und ein Kontakt des Sicherheitsrechners. Jeder allein kann anhalten.

**Regler einstellen:** zuerst Motorerkennung mit angehobenen Rädern. Dann Motorstrom auf 45 A, Akkustrom auf 30 A, Rückspeisung auf 10 A und Motordrehzahl auf 3.200 U/min begrenzen. Das sind rund 15 km/h. Temperaturfühler am Motor anschließen und ab 80 °C abregeln.

**Prüfen:** Räder in der Luft. Vorwärts, rückwärts, lenken, bremsen. Danach jeden der vier Not-Aus-Wege einzeln auslösen.

### Erste Probefahrt, nur das Fahrgestell

Jetzt fährt es ferngesteuert, ohne Person und mit 100 kg Sandsäcken. Erst 3 km/h, dann 6, dann 15.

| Test | Bestanden, wenn |
|---|---|
| Vollbremsung aus 15 km/h | steht nach höchstens 4 m, zieht nicht zur Seite |
| Fernsteuerung ausschalten | bremst von selbst |
| Kreis mit 7 m Radius bei 15 km/h | kein Rad hebt ab |
| 3-cm-Kante bei 6 km/h | nichts schlägt durch, keine Schraube ist locker |
| 20 Minuten Fahrt | Motor unter 80 °C |
| 8 % Steigung, 10 Minuten bei 8 km/h | Motor unter 80 °C, Regler regelt nicht ab |

**Hier ist der beste Punkt für eine Pause.** Bis hierher kostet es gut die Hälfte des Geldes, und alles Riskante ist geprüft.

## Schritt 8: Liege

![Schritt 8](../images/v2/schritt8.jpg)

1. Bretter für Sitz, Lehne (40°) und Waden zuschneiden, Kanten runden, lackieren.
2. Sitz direkt auf die Längsholme schrauben, Lehne auf die Stütze am Heck.
3. Polster mit Klett befestigen. Das Wadenbrett ist abnehmbar, darunter liegt der Akku.
4. Gurt an vier Punkten **am Alurahmen** verschrauben, mit großen Unterlegscheiben.
5. Armlehnen klappbar machen, sonst stören sie beim Einsteigen. Links kommt der Not-Aus hin, rechts der Getränkehalter.
6. Eimer in Reichweite. Erfahrungswert aus dem Video.

**Prüfen:** Probeliegen. Im Modell passt eine Person mit 1,85 m. Not-Aus mit geschlossenen Augen finden.

## Schritt 9: Gerüst

![Schritt 9](../images/v2/schritt9.jpg)

1. Die Karosserie erst aus Pappe bauen: Schneidvorlagen ausdrucken lassen, aufkleben, ausschneiden, mit Klebeband zusammensetzen. Ein Nachmittag Pappe spart eine Platte Alu.
2. Pfosten auf die Schweller setzen, dann Gürtelrohre, Säulen und Dach.
3. Rohre an den Knoten mit gekanteten 2-mm-Blechen verbinden, kleben und nieten.

**Prüfen:** Links und rechts gleich hoch, höchstens 3 mm Unterschied. Am Dach rütteln, nichts bewegt sich gegen den Rahmen.

> Das Gerüst hält Platten und Türen. Es ist **kein geprüfter Überrollbügel**.

## Schritt 10: Platten und Scheiben

![Schritt 10](../images/v2/schritt10.jpg)

1. Platten nach den DXF-Vorlagen sägen. Alu-Verbund geht mit der Stichsäge und feinem Blatt.
2. Reihenfolge: Trennwände an den Radkästen, Heck, Seiten, Haube, Front, Dach, zuletzt die Scheiben.
3. Alu-Verbund mit Karosseriekleber und einigen Nieten befestigen.
4. Polycarbonat nur schrauben, Löcher 3 mm größer als die Schraube. Es dehnt sich bei Hitze und reißt sonst.
5. Die Motorhaube bleibt abnehmbar, darunter sind Lenkung und Bremse.

**Prüfen:** Gartenschlauch drauf, zehn Minuten. Innen bleibt es trocken.

## Schritt 11: Flügeltüren

![Schritt 11](../images/v2/schritt11.jpg)

1. Türrahmen **im Fahrzeug** zusammensetzen, mit 4 mm Pappe als Abstand ringsum. So passt er sicher.
2. Stangenscharnier am Dachholm verschrauben, erst heften, dann die Spalte kontrollieren.
3. Platten und Fenster auf den Rahmen.
4. Gasfeder zum Schluss. Unten an die Konsole der C-Säule, oben an die Quersprosse im Türdach.
5. Schloss unten an der Tür. Es öffnet auch ohne Strom, von innen und von außen.

**Prüfen:** Die Tür bleibt oben stehen und fällt nicht zu, auch bei Kälte nicht. Beide Türen gehen gleichzeitig auf. Von innen schafft man es mit einer Hand.

## Schritt 12: Licht und Sensoren

![Schritt 12](../images/v2/schritt12.jpg)

1. Lidar vorn und hinten auf 33 cm Höhe. Dort sehen sie Bordsteinkanten nicht, aber Beine, Hunde und Poller.
2. Kamera an die Dachkante, GPS-Antenne hinten aufs Dach.
3. Ultraschall in die Front.
4. Licht und Blinker anschließen.

**Prüfen:** Einen Karton in 5 m Entfernung umstellen und mit dem Lidarbild vergleichen.

## Selbst fahren, Schritt für Schritt

Die Software ist noch nicht geschrieben. Diese Reihenfolge hält das Risiko klein. Jede Stufe läuft erst zehn Stunden ohne Eingriff, dann kommt die nächste.

| Stufe | Kann | Tempo | Wer passt auf |
|---|---|---|---|
| 1 | Ferngesteuert, hält vor Hindernissen selbst an | 6 km/h | Person an der Fernsteuerung |
| 2 | Fährt eine vorher abgefahrene Strecke nach | 6 km/h | Person geht nebenher |
| 3 | Weicht Hindernissen aus | 6 km/h | Person geht nebenher |
| 4 | Dasselbe mit nüchterner Person an Bord | 10 km/h | Person mit Not-Aus |

Der Sicherheitsrechner ist ein eigener kleiner Chip. Er liest Lidar und Not-Aus direkt und kann nur eins: anhalten. So bremst das Fahrzeug auch dann, wenn die Fahrsoftware hängt.

## Wartung

- **Vor jeder Fahrt:** Not-Aus, Bremse, Reifendruck, Lackstriche an der Vorderachse.
- **Nach den ersten 10 km:** alle Rahmen- und Radschrauben nachziehen.
- **Alle 100 km:** Kette spannen und schmieren, Lager, Kugelköpfe, Bremsbeläge, Kabel an der Hinterachse.
