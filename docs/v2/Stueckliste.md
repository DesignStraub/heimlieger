# Stückliste v2

Erzeugt von [`cad/v2/listen.py`](../../cad/v2/listen.py). Preise vom 1. Januar 2027 in Euro. **Nichts davon ist bestellt oder am echten Teil nachgemessen.**

| Herkunft | Bedeutung |
|---|---|
| F | Angebot mit Preis gefunden |
| F* | ähnliches Angebot gefunden, Preis mit Aufschlag für Versand und Zoll oder passende Ausführung geschätzt |
| G | geschätzt |

| Ausbaustufe | € |
|---|---:|
| 1 Rollendes Fahrgestell | 1.481 |
| 2 Antrieb, Lenkung, Bremse | 1.293 |
| 3 Liege und Karosserie | 1.153 |
| 4 Selbst fahren | 832 |
| **Zusammen** | **4.759** |

Plane 15 % Reserve ein, also rund 5.500 €. Die Stufen kann man nacheinander kaufen. Nach Stufe 2 fährt das Fahrgestell ferngesteuert.

**Sparweg:** Ein gebrauchtes, defektes 110er-Kinderquad liefert Querlenker, Achsschenkel, Naben, Federbeine, Bremsen und Lenkungsteile auf einmal. Die Teile passen dann sicher zusammen.

## Stufe 1 Rollendes Fahrgestell

| Teil | Menge | € | Herkunft | Worauf achten |
|---|---|---:|---|---|
| Hinterachse 30 Zoll (760 mm) mit Differenzial **für Kettenantrieb**, Naben, Bremssattel | 1 | 220 | G | Suchwort: tricycle differential axle chain sprocket. Vor dem Kauf bestätigen lassen, dass es ein echtes Differenzial ist. Notlösung: starre Kart-Achse mit 37er-Kettenrad, dann radieren die Reifen in engen Kurven |
| Zweite Bremsscheibe mit Sattel hinten | 1 | 50 | G | gleiche Nabe wie im Achs-Set |
| [Vorderachsteile 110er-Quad: Querlenker 200/300 mm, Achsschenkel, Naben, 2 Scheibenbremsen mit Hauptzylinder](https://www.amazon.com/Steering-Knuckle-Spindle-Hydraulic-Cylinder/dp/B0G8K1VLPF) | 1 Satz | 170 | F* | 4-Loch-Naben nehmen, damit vorn und hinten dieselbe Felge passt |
| Federbeine vorn 340 mm, hinten 230 bis 240 mm | 4 | 110 | G | Federrate laut Auslegung, Vorspannung einstellbar |
| [Zahnstangenlenkung 110er-Buggy, 320 mm](https://www.amazon.com/go-kart-front-suspension-kit/s?mltAsin=B0D62G2JZD) | 1 | 70 | F* | mindestens 100 mm Gesamthub |
| [Räder 4.80/4.00-8, Lochkreis 100 mm, 2er-Set](https://www.kaufland.at/product/366172537/) | 2 Sets | 242 | F | schmal und rund 41 cm hoch |
| Adapterscheiben Alu 10 mm (Lochkreis Nabe auf 4 × 100) | 4 | 60 | G | nach echter Nabe bohren lassen |
| [Aluprofil 80 × 40, Nut 8](https://alu-verkauf.de/en/collections/systemprofile-nut-8-40x40/products/aluprofil-systemprofil-80-x-40-nut-8-mm-aw-en-almgsi0-5_eloxiert-schw) | 3,2 m | 129 | F | zugeschnitten bestellen |
| Aluprofil 40 × 40 leicht, Nut 8 | 9,6 m | 190 | G | zugeschnitten bestellen |
| Winkel, Nutensteine, Schrauben M8, Knotenplatten 5 mm | 1 Satz | 180 | G | Festigkeit 8.8, Schraubensicherung mittelfest |
| Stahlwinkel und Laschen für Lenker- und Federböcke | 1 Satz | 60 | G | 5 bis 6 mm Stahl, laserschneiden lassen |
| **Summe** | | **1.481** | | |

## Stufe 2 Antrieb, Lenkung, Bremse

| Teil | Menge | € | Herkunft | Worauf achten |
|---|---|---:|---|---|
| [LiFePO4-Akku 48 V / 30 Ah mit BMS, 260 × 180 × 273 mm](https://www.ebay.de/itm/355991327552) | 1 | 336 | F | Lage im Fahrzeug mit dem Hersteller klären, er liegt hier auf der Seite |
| Ladegerät 58,4 V LiFePO4 | 1 | 60 | G |  |
| [Getriebemotor BM1418ZXF 48 V / 1500 W, innen 5,4 : 1, rund 555 U/min am Abtrieb](https://www.aliexpress.us/item/3256812085617826.html) | 1 | 150 | F* | Ausführung 48 V und 1500 W. Drehmoment am Abtrieb schriftlich geben lassen, mindestens 20 Nm |
| Kette 420, Ritzel 12 Zähne, Kettenrad 37 Zähne | 1 Satz | 45 | G | Ritzel muss auf die Motorwelle passen, Kettenrad auf das Differenzial |
| [Motorregler Flipsky 75100 (VESC-Basis)](https://www.ebay.de/itm/175957038533) | 1 | 137 | F | Hallsensor-Stecker prüfen |
| [Schneckengetriebemotor 24 V, 120 W für die Lenkung](https://www.ebay.de/itm/397299681958) | 1 | 100 | F* | mindestens 10 Nm bei rund 40 U/min, vor dem Kauf im Datenblatt prüfen |
| Motortreiber 24 V / 30 A und Winkelsensor am Ritzel | 1 | 45 | G |  |
| [Linearantrieb mit Potentiometer, 50 mm Hub, 750 N (Bremse vorn)](https://www.ebay.de/itm/204316623230) | 1 | 60 | F* |  |
| Zugfeder, Haltemagnet 24 V und Seilzug (Federspeicher hinten) | 1 Satz | 45 | G | Magnet muss die Federkraft mit Reserve halten |
| Hauptschalter, Schütz, Vorladung, Sicherungen, Kabel, Stecker | 1 Satz | 130 | G | Sicherung direkt am Akku |
| Spannungswandler 48 auf 24 V und 48 auf 12 V | 2 | 50 | G |  |
| Not-Aus-Taster, 2 ESP32, CAN-Module, Fernsteuerung mit Empfänger | 1 Satz | 135 | G | Fernsteuerung mit sauberem Failsafe |
| **Summe** | | **1.293** | | |

## Stufe 3 Liege und Karosserie

| Teil | Menge | € | Herkunft | Worauf achten |
|---|---|---:|---|---|
| Birkensperrholz 12 mm, Schaum, Bezug, Kissen | 1 Satz | 130 | G |  |
| 4-Punkt-Gurt | 1 | 45 | G | am Rahmen verschrauben, nie am Sperrholz |
| Alu-Vierkantrohr 25 × 25 × 2 und 20 × 20 × 1,5 | 19 + 15 m | 200 | G |  |
| [Alu-Verbundplatte 3 mm](https://www.ebay.de/b/Dibond-3mm/141296/bn_7005334638) | 6,5 m² | 270 | F | Nettofläche 4,8 m² plus Verschnitt |
| [Polycarbonat 3 mm, UV-stabil](https://acrylglas-shop.com/polycarbonat-makrolon) | 3 m² | 168 | F | normale Platten vergilben draußen |
| [Gasfedern 300 N, ausgezogen rund 480 mm, Hub 200 mm](https://www.kaufland.de/product/396647775/) | 2 | 30 | F* | Längen laut Auslegung prüfen |
| Stangenscharniere, Türschlösser, Dichtungen | 1 Satz | 90 | G |  |
| Karosseriekleber, Nieten, Kantenschutz, Folie | 1 Satz | 130 | G |  |
| LED-Scheinwerfer, Rücklicht, Blinker | 1 Satz | 80 | G |  |
| Getränkehalter und Eimer | je 1 | 10 | G | nicht weglassen |
| **Summe** | | **1.153** | | |

## Stufe 4 Selbst fahren

| Teil | Menge | € | Herkunft | Worauf achten |
|---|---|---:|---|---|
| [Lidar RPLIDAR C1](https://www.generationrobots.com/en/404200-360-rplidar-c1-slamtec.html) | 2 | 162 | F | 12 m Reichweite, bei Sonne weniger |
| Rechner Raspberry Pi 5, 8 GB, mit Gehäuse und SSD | 1 | 180 | G | ein Jetson Orin Nano Super kostet derzeit über 500 € |
| Kamera mit Tiefenbild und eigenem KI-Chip | 1 | 200 | G |  |
| RTK-GPS mit Antenne | 1 | 220 | G | zentimetergenau nur mit Korrekturdienst und freiem Himmel |
| Ultraschall, Lagesensor, Gurtkontakt, Sitzkontakt | 1 Satz | 70 | G |  |
| **Summe** | | **832** | | |
