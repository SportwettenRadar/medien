# SEO-Erklärseiten: Themenstand (wöchentlich montags, Auftrag Daniel 23.10.2026)

Reihenfolge laut Auftrag. Erledigt = auf der Homepage veröffentlicht.

| Nr | Thema | Seite | Status |
|---|---|---|---|
| 1 | Was bedeutet Quote 1,70? | quote-1-70-bedeutung.html | veröffentlicht 27.10.2026, Indexierung beantragt |
| 2 | Was ist Über 1,5 Tore? | ueber-1-5-tore.html | veröffentlicht 02.11.2026, Indexierung beantragt 02.11., Video 11.11. nach Veröffentlichung einbetten |
| 3 | Lohnen sich Live-Wetten? | lohnen-sich-live-wetten.html | veröffentlicht 03.11.2026, Indexierung beantragt 03.11., Video 18.11. nach Veröffentlichung einbetten |
| 4 | Wie viele Tore fallen in der 2. Halbzeit? | tore-zweite-halbzeit.html | veröffentlicht 10.11.2026, Indexierung beantragen (Daniel); kein Video vorhanden; Kategorie Live-Wetten verstehen |
| 5 | Einzelwette oder Kombiwette? | | veröffentlicht 17.11.2026, Indexierung beantragen (Daniel) |
| 6 | Erwartungswert bei Sportwetten | erwartungswert-sportwetten.html | veröffentlicht 24.11.2026, Indexierung beantragen (Daniel); Video rANGkwYSyFc eingebettet 01.12.2026; Kategorie Quoten & Rendite |
| 7 | Budget für Sportwetten festlegen | budget-sportwetten-festlegen.html | veröffentlicht 01.12.2026, Indexierung beantragen (Daniel); Kategorie Risiko & Verantwortung; Video BBoizzGlDMo eingebettet 01.12.2026 |
| 8 | Warnsignale Spielsucht | warnsignale-spielsucht.html | veröffentlicht 08.12.2026, Indexierung beantragt 08.12.; Kategorie Risiko & Verantwortung; Video 9tY3Lks6zmw eingebettet |

| 9 | Break-even bei Sportwetten (Daniel per Kachel gewählt 15.12.) | break-even-quote-sportwetten.html | veröffentlicht 15.12.2026, Indexierung beantragt 15.12.; Kategorie Quoten & Rendite; kein passendes deutsches Video gefunden |
| 10 | Expected Goals (xG) erklärt (Daniel per Kachel 21.12., vorgezogen) | expected-goals-xg-erklaert.html | veröffentlicht 21.12.2026, Indexierung beantragt 21.12.; Video Bohndesliga oyK7495Z0B4; Kategorie Live-Wetten verstehen |
| 11 | Wie entstehen Wettquoten? (Daniel per Kachel 28.12., vorgezogen) | wie-entstehen-wettquoten.html | veröffentlicht 28.12.2026, Indexierung beantragen (Daniel); kein Video (nur Tippgeber-/Affiliate-Videos gefunden); Kategorie Quoten & Rendite |

Danach eigene Vorschläge mit Begründung (Kacheln). Noch offene Vorschläge: Torwahrscheinlichkeit live (Poisson), Asiatisches Handicap (wenig Produktbezug), Trefferquote vs. Quote (überschneidet sich mit S. 9).

## Ablauf je Seite
1. Eintrag in WISSEN (tools/seiten_generator.py), Generator auf Kopie des Homepage-Repos laufen lassen.
2. Footer-Link "Wissen" in ALLEN HTML-Dateien ergänzen (nach dem Link zu seriose-tippgeber-erkennen.html), Sitemap kommt aus dem Generator.
3. Video einbetten (youtube-nocookie, erst nach Klick), Datenschutz Abschnitt "Eingebettete YouTube-Videos" (id="youtube") ist seit dieser Seite vorbereitet.
4. Vorschau an Daniel, nach Freigabe Homepage + Generator committen, Daniel bittet um Indexierung (Search Console).
5. Seite in WISSEN_KAT einsortieren (siehe Regel oben), Generator laufen lassen.
6. Nächste Erinnerung per send_later 7 Tage später.

## Regel Wissen-Navigation (Daniel, 27.10.2026)
Footer und Menü zeigen unter "Wissen" nur 5–6 Kategorien (Quoten & Rendite, Live-Wetten verstehen, Risiko & Verantwortung, Seriosität & Telegram, Monatsberichte), verlinkt auf wissen.html#<id>. Neue Erklärseiten werden NUR in WISSEN_KAT (tools/seiten_generator.py) in eine Kategorie einsortiert, nie als neuer Footer-Eintrag. Zuordnung der geplanten Themen: Über 1,5 Tore, Lohnen sich Live-Wetten, 2. Halbzeit → Live-Wetten verstehen; Einzelwette/Kombi, Erwartungswert → Quoten & Rendite; Budget, Warnsignale Spielsucht → Risiko & Verantwortung.

## Vorsicht
Die Automatik (Tages-/Wochenlauf) regeneriert Seiten mit dem Generator aus dem Medien-Repo. Änderungen an Seiten immer zuerst im Generator machen, sonst werden sie überschrieben (27.10.: Fußnote Rückrechnung wurde so überschrieben und ist behoben).
