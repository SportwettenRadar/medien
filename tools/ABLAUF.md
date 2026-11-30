# Automatik Ergebnisse (Sportwetten Radar)

Datenquelle: `daten/ergebnisse.json` (schreibt der Bot nach jedem Post im Ergebnis-Kanal t.me/sportwettenradar).

## Ablauf je Lauf (Montag 11:00 = woche, am 1. 11:00 = monat)
1. Repos aktualisieren: `sportwettenradar/medien` und `sportwettenradar/sportwetten-radar.net`.
2. `python3 tools/auto_ergebnisse.py --medien <medien> --homepage <homepage> --modus woche|monat`
3. `status: stopp` → nichts veröffentlichen, Fehlerliste an Daniel melden.
4. `status: ok` →
   - Homepage committen und pushen (trackrecord-daten.js, Monatsbericht-Seiten, sitemap.xml).
   - Seit 10.11.2026 kein X-Schritt mehr (X-Konto gelöscht): keine Grafik unter `x/` committen, kein Post. Zeilenformat der Kennzahlen siehe Abschnitt „Anzeigeregel ab 06.11.2026“ (Tag/Woche/Monat: n von m Treffer, Trefferquote, Ø-Quote; Einsätze/Rendite nur im Block Jahr, nur in Telegram), Fußnote „* 01.09.–10.10.: Testphase, mit den Regeln vom 11.10.2026 berechnet.“ nur wo Tage vor dem 11.10.2026 enthalten sind (Erkennung über das Feld `rueckrechnung`, das Wort nie anzeigen).
5. Kurze Meldung an Daniel, was veröffentlicht wurde.

## Prüfungen im Skript
- Treffer ≤ Wetten, Rendite plausibel, Gewinn = Rendite × Wetten / 100 (Rundungstoleranz)
- Wochen volle Mo–So, Monat nach Mehrheitsregel, Summe der Tage = Woche/Monat
- Bereits veröffentlichte Homepage-Werte werden nie überschrieben; Abweichung = Stopp

## Anzeigeregel ab 06.11.2026 (Entscheidung Daniel, ersetzt das Format vom 02.11.2026)
- **Tag, Woche, Monat:** `3 von 5 Treffer (60,0 %)` und `Ø-Quote 1,58`. KEINE Einsätze, KEINE Rendite. Monat zusätzlich „Längste Verlustserie“. Ø-Quote = Durchschnitt der Quoten ALLER gesetzten Live-Wetten des Zeitraums (nicht nur der gewonnenen), zwei Nachkommastellen. Fehlt sie (Zeitraum vor dem 11.10., Bot liefert sie noch nicht), wird die Zeile weggelassen, nie geschätzt.
- **Kalenderjahr (Jahresübersicht):** Wetten, Treffer (%), Ø-Quote, Einsätze und Rendite, aber Einsätze/Rendite erst ab 100 gewerteten Live-Wetten im Jahr (`JAHR_MIN_WETTEN`). Darunter steht kein Wert, Kurve und Zahlen erscheinen erst bei Erreichen (Januar-Lücke gewollt). 2026 läuft verkürzt ab 01.09.
- Hinweissatz auf Homepage, Monatsseiten und AGB § 2 (3): Einsätze/Rendite je Kalenderjahr ab 100 Live-Wetten, für Tage/Wochen/Monate nicht (Zufall).
- Veröffentlichte Daten: `trackrecord-daten.js` enthält für Monate/Wochen nur wetten, treffer, quote, verlustserie (keine rendite/gewinn/rueckgang/besterTag/schlechtesterTag). `TRACKRECORD_JAHRE` trägt das Jahr (gewinn/rendite null unter 100 Wetten), `TRACKRECORD_TAGE` die Jahreskurve (je Jahr bei 0 beginnend, nur für freigegebene Jahre).
- Ø-Quote-Quelle: `live.quote` aus ergebnisse.json (sobald der Bot sie liefert), sonst Einzelquoten aus `daten/signale.json`, aber nur wenn die Anzahl vollständig zu `live.wetten` passt.
- (Historisch, Grafiken seit 10.11.2026 abgeschaltet) Tagesbilanz/Monatsbericht-Grafik: Karte „Live-Wetten“ plus Karte „Jahr“. Skript-Ausgabe `grafiken[].live` enthält absichtlich nur wetten/treffer/quote, das Jahr steht in `grafiken[].jahr`.
- Datenquelle Jahr: `tage[]` mit Feld `seitStart` {wetten, treffer, rendite, gewinn} (Stand am Tagesende).
- Nach jeder Umstellung: `python3 tools/abgleich_zahlen.py --medien <medien> --homepage <homepage>` (Exit 0 = alle Zahlen gleich, keine verbotenen Felder/Wörter, Jahr-Schwelle eingehalten).


## Änderung 09.11.2026: Homepage ohne Einsätze und Rendite
- Auf der Homepage (trackrecord-daten.js, Seiten, AGB) stehen KEINE Einsätze und KEINE Rendite mehr, auch nicht im Jahr. `TRACKRECORD_JAHRE` enthält nur Wetten, Treffer, Ø-Quote, Stand, Markierung.
- Jahreskurve = kumulierte Trefferquote in % je Tag (`TRACKRECORD_TAGE`: d, q, rr), Beginn ab 20 Wetten im Jahr, erst ab 100 Wetten im Jahr veröffentlicht. Break-even-Linie = 100 ÷ Jahres-Ø-Quote (wird im Browser gerechnet).
- Einsätze/Rendite je Kalenderjahr (ab 100 Live-Wetten) bleiben in den Telegram-Kanälen. Das Skript rechnet intern weiter mit dem vollen Jahresblock (`jahre_voll`), die Homepage bekommt `jahre_homepage(...)`.
- abgleich_zahlen.py prüft: kein gewinn/rendite im Jahr, Kurve q gegen seitStart, kein altes Feld g.

## Änderung 10.11.2026: X-Konto gelöscht
Das X-Konto ist gelöscht, die Metricool-Verbindung getrennt. Die geplanten Aufgaben (Tag 10:20, Woche Mo 10:50, Monat am 1. 10:55) aktualisieren nur noch die Homepage (auto_ergebnisse.py, abgleich_zahlen.py, commit/push). Die vom Skript weiter erzeugten Grafiken unter x/ werden nicht mehr committet oder gepostet. Footer, Menü, Datenschutz und strukturierte Daten der Homepage enthalten keinen X-Verweis mehr.
Technik: In tools/auto_ergebnisse.py steht X_GRAFIKEN = False. Es werden keine PNG unter x/ mehr erzeugt; die Ausgabe grafiken[] (Kennzahlen) bleibt erhalten.

## Änderung 14.11.2026: Einzelspiele-Kurve auf der Homepage
Die Startseite hat im Trackrecord-Bereich den Reiter "Einzelspiele" neben "Live-Wetten": kumulierte Trefferquote je Tag, ohne Quote und ohne Break-even, gleiche Schwellen (Beginn ab 20, Anzeige ab 100 Tipps im Jahr). Die Automatik (`auto_ergebnisse.py`, `baue_einzel()`) schreibt `TRACKRECORD_EINZEL_TAGE` und `TRACKRECORD_EINZEL_JAHRE` in `trackrecord-daten.js`; Anzeige in `trackrecord.js`. Der Abgleich bleibt unverändert (prüft die Live-Daten).


## Änderung 30.11.2026: Trackrecord = V3-Nachrechnung bis 30.11., danach Live (Daniel)
- Die Live-Zahlen (Tage, Wochen, Monate, Jahr, Kurve) der Homepage bis einschließlich Betriebstag 30.11.2026 kommen aus `daten/v3_nachrechnung.csv` (Code 3; Spalten betriebstag;spiel;quote;treffer, Trennzeichen ";", 1 Einheit je Wette, Dateireihenfolge = Signalfolge). Ab Betriebstag 01.12.2026 gilt wie bisher `daten/ergebnisse.json` (Bot).
- Technik: `tools/v3_nachrechnung.py` (`ueberlagere(data, medien)`) legt die CSV über die Bot-Daten. `auto_ergebnisse.py` und `abgleich_zahlen.py` rufen sie beide direkt nach dem Laden von ergebnisse.json auf, damit Automatik und Abgleich dieselbe Grundlage haben. Konstanten: `BIS = 2026-11-30`, `AB = 2026-09-18`. Fehlt die CSV, läuft alles wie vorher.
- Einzelspiele und Money Race bleiben unverändert (eigene Markierung `rueckrechnung_einzel`). Seit-Start-Werte werden neu aufgebaut (Nachrechnung bis BIS, danach Tagesgewinne des Bots).
- Woche 30.11.–06.12.: zählt nur die Tage ab 01.12.; die längste Verlustserie kommt aus signale.json (nur wenn Anzahl zu den Tageszahlen passt, sonst weggelassen).
- Einmalige Umstellung der bereits veröffentlichten Monats-/Wochenwerte: `auto_ergebnisse.py --neuaufbau` (am 30.11.2026 gelaufen). Danach läuft alles ohne Flag; bei Abweichung gilt weiter „Stopp“.
- Fußnote (Live): „* 18.09.–30.11.: Testphase, mit den Regeln vom 30.11.2026 berechnet. Die einzelnen Signal-Posts aus dieser Zeit im Ergebnis-Kanal stammen von den damals laufenden Modellen.“ Einzelspiele behalten die alte Fußnote (bis 10.10., Regeln vom 11.10.2026). Das Wort „Rückrechnung“ erscheint nie.
- Break-even-Linie (100 ÷ Jahres-Ø-Quote) ist in der Live-Kurve wieder eingezeichnet, nur bei Live-Wetten (nicht bei Money Race und Einzelspielen).
- Ergebnis-Kanal und Instagram-Beiträge zeigen weiter die echten Bot-Werte; diese Umstellung betrifft nur die Homepage.
