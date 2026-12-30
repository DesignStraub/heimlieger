# Technisches Konzept Heimlieger

Der Heimlieger ist eine selbstfahrende Liege für eine Person, mit festem Dach und zwei Flügeltüren. Er soll Innenstadt und Radwege mit höchstens 15 km/h befahren. In engen Bereichen fährt er 6 km/h.

> **Stand: Konzeptstudie.** Nichts davon ist gebaut oder getestet. Das Fahrzeug hat keine Straßenzulassung, und die Rechtslage ist hier bewusst nicht behandelt.

![Ansichten mit Hauptmaßen](images/ansichten.png)

## Eckdaten

| | Wert | Quelle |
|---|---|---|
| Länge × Breite × Höhe | 206 × 87 × 161 cm | CAD |
| Mit offenen Türen | 178 cm breit, 176 cm hoch | CAD |
| Radstand / Spurweite | 136 / 72 cm | CAD |
| Räder | 4 × Ø 32 cm | CAD |
| Leermasse | rund 104 kg | CAD und Annahmen |
| Nutzlast | 100 kg | Vorgabe |
| Akku | 2 × 48 V / 15 Ah, zusammen 1,44 kWh | Vorgabe |
| Reichweite bei 15 km/h | rund 65 km | gerechnet |
| Anhalteweg aus 15 km/h | 3,7 m komfortabel, 2,8 m im Notfall | gerechnet |

Rechenweg und alle Annahmen stehen in [Auslegung.md](Auslegung.md).

## Aufbau

- **Rahmen:** Leiterrahmen aus Aluminium-Vierkantrohr 40 × 40 × 2,5 mm. Er liegt mit der Unterkante auf 38 cm und damit über den Rädern. So bleibt den Rädern Platz zum Einlenken.
- **Liegefläche:** Drei Schalen aus 12 mm Birkensperrholz mit 8 cm Polster. Die Rückenlehne steht rund 36° zur Waagerechten, die Knie sind leicht angehoben.
- **Dach:** Eine geschlossene Kabine aus GFK mit durchgehendem Dachholm. Die Bugscheibe und beide Türfenster sind aus Polycarbonat.
- **Schürze:** Sie verkleidet Rahmen und Akku ab 35 cm Höhe. Die Räder bleiben frei und können voll einlenken.
- **Akku:** Der Kasten hängt mittig unter dem Rahmen. Das hält den Schwerpunkt niedrig.
- **Bedienteile:** Not-Aus auf der linken Armlehne, Getränkehalter auf der rechten, ein schmaler Eimer innen rechts neben der Lehne.

## Flügeltüren

![Schlussbild mit offenen Türen](images/hero.jpg)

- Jede Tür dreht um eine Achse am Dachholm, 9 cm neben der Mitte. Die Achse folgt der Dachneigung.
- Ganz offen steht die Tür bei 90° fast waagerecht. Der Einstieg ist dann von der Seite und von oben frei.
- Je ein kleiner Elektroantrieb mit Gasfeder öffnet in etwa einer Sekunde. Bei Stromausfall lässt sich die Tür von Hand aufdrücken.
- Seitlich braucht eine Tür rund 46 cm Platz. Vor dem Öffnen prüft die Liege den Raum mit ihren Sensoren.
- Während der Fahrt bleiben die Türen verriegelt. Das Flattern im Video ist ein Scherz.

## Antrieb und Lenkung

Jedes Rad hat einen eigenen Nabenmotor und einen eigenen Lenkantrieb. Damit sind drei Fahrarten möglich:

| Fahrart | Räder | Zweck |
|---|---|---|
| Normal | vorn und hinten gegensinnig | enge Kurven |
| Quer | alle um 90° gedreht | seitlich in eine Lücke oder an die Dönerbude |
| Drehen | tangential zum Kreis | Wenden auf der Stelle |

Bei 90° Lenkwinkel ragen die Räder seitlich über den Rahmen hinaus. Die Spur wächst dann auf etwa 104 cm. Quer- und Drehfahrt sind deshalb nur bis Schrittgeschwindigkeit vorgesehen.

## Wahrnehmung

| Sensor | Ort | Aufgabe |
|---|---|---|
| 3D-Lidar | Dach, 1,6 m hoch | Rundumsicht und Ortung, auch bei Nacht |
| 2 Kameras | Bug, zwischen den Scheinwerfern | Ampeln, Schilder, Radwegmarkierung |
| Radar | Bug | Abstand bei Regen und Nebel |
| Ultraschall (noch nicht im CAD) | rundum | Bordsteine, Beine, Igel |
| Gewichts- und Gurtsensor (noch nicht im CAD) | Sitz | Anfahrt nur, wenn die Person sicher liegt |

Das Lidar sitzt auf dem Dach und sieht frei über die Person hinweg. In einem früheren Stand ohne Dach verdeckte der Kopf die Sensoren, das fiel erst in der Animation auf.

## Steuerung

```mermaid
flowchart LR
  S[Sensoren] --> W[Wahrnehmung]
  K[Karte: Radwege, Gassen] --> P[Fahrplanung]
  W --> P
  P --> R[Fahrregler]
  R --> M[4 Nabenmotoren und 4 Lenkantriebe]
  W --> N[Sicherheitsrechner]
  A[Not-Aus und Gurtsensor] --> N
  N -->|stoppt unabhängig| M
```

Der Sicherheitsrechner arbeitet getrennt von der Fahrplanung. Er darf nur bremsen. Fällt ein Rechner oder Sensor aus, hält die Liege am Rand und schaltet das Warnlicht ein.

## Betrunkene Fahrgäste

Das Fahrzeug muss davon ausgehen, dass der Fahrgast keine Hilfe ist:

- Es gibt weder Lenkrad noch Fahrhebel. Ein Fahrgast kann nur Ziel, Halt und Not-Aus wählen.
- Neue Ziele per Zuruf nimmt die Liege nur entlang der Route an. Sie fragt vorher nach.
- Angefahren wird erst, wenn der Gurt geschlossen ist. Der Gurt fehlt im CAD und im Video noch.
- Lehnt sich jemand weit hinaus, wird die Liege langsamer und hält an.
- Am Ziel bleibt sie stehen, bis der Fahrgast aufsteht. Reagiert er nicht, ruft sie einen hinterlegten Kontakt an.

## Offene Punkte

1. **Sicht und Sichtbarkeit:** Eine liegende Person ist für Autofahrer niedrig. Das umlaufende Lichtband hilft, Reflektoren und Blinker fehlen noch.
2. **Türen und Treppen:** Mit 87 cm passt die Liege durch viele Wohnungstüren nicht. Treppen kann sie nicht.
3. **Federung:** Zwischen Rad und Rahmen sind 6 cm frei. Die Federelemente sind noch nicht konstruiert.
4. **Bordsteine:** Mit 16 cm Radradius sind etwa 3 bis 4 cm realistisch. Das muss ein Versuch zeigen.
5. **Festigkeit:** Rahmen und Lenkmodule sind nicht gerechnet. Vor einem Bau braucht es eine FEM-Prüfung.
6. **Klima:** Unter den großen Scheiben wird es im Sommer heiß. Lüftung und Sonnenschutz fehlen noch.
7. **Notausstieg:** Kippt die Liege auf die Seite, ist eine Tür blockiert. Die zweite muss dann allein reichen.

## Nächster sinnvoller Schritt

Ein Lenkmodul in Originalgröße bauen und mit 45 kg Radlast über eine 3-cm-Kante fahren. Das prüft Motor, Lenkantrieb und Federung auf einmal, bevor Geld in Sensorik fließt.
