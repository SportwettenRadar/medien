# Sportwetten Radar · Design (Stand 14.12.2026)

Gilt für Homepage, Instagram, TikTok, YouTube-Thumbnails, Telegram-Grafiken. Ziel: alles aus einem Guss.

## Leitidee
„Nachtstadion unter Flutlicht, Daten als Licht.“ Dunkle Bühne, darauf leuchten nur die Daten: Spieler-Marker, Druck-Heatmap, Radar, Trackrecord-Kurve.
Live unter https://sportwetten-radar.net (Startseite = 3D-Scroll-Fahrt in 4 Szenen: Stadion → Daten → Meldung → Trackrecord).

## Farben
- Hintergrund #07121a (Bühne #050d13), Flächen #0c1e2c / #0f2536, Linien rgba(150,185,208,.14)
- Akzent Mint #2ee6a6 (Haupt), Blau #4fc3f7 (zweite Mannschaft/Verläufe), Verlauf Mint→Blau für Schlüsselwörter
- Warnrot #ef6a5c nur für Break-even/Gewinnschwelle, Gelb #f2c14e nur für Hilfe-Hinweise
- Text #eaf3f8, Fließtext #bccdd8, leise #8aa2b2

## Schrift (Design 2, 14.12.2026)
- Überschriften: Schibsted Grotesk 600, Laufweite −0,02 em. Kein Verlauf in Wörtern; höchstens ein Akzentwort pro Seite in Mint (Startseite: „ausgewertet.“).
- Fließtext und alle Zahlen: Inter (Zahlen mit gleich breiten Ziffern).
- Kleine Labels: Inter 500, 13 px, normale Schreibung, kurze Linie davor („— Trackrecord“). Keine Nummern, kein Mono mehr.
- Wortmarke: Baloo 2 800 („Sportwetten“ weiß, „Radar“ mint), nur im Logo

## Fotos (Design 2)
Echte Fotos aus Adobe Stock (kostenlose Sammlung, lizenziert 14.12.2026), im Nachtstadion-Look gegradet: dunkle, kühle Tiefen, entsättigtes Grün, Vignette, leichtes Korn.
Dateien: marke/fotos/web/ und Homepage assets/fotos/ (flutlicht, mast, rasen, tribuene, netz, eckfahne, nebel; je -quer 2400 px und -hoch 1080 px).
Einsatz: großes Fotoband vor den Preisen, Foto-Kopf über dem Trackrecord, Kopfbild der Unterseiten. Immer mit Schleier hinter Text.

## Bausteine
- Kachel: dunkel und deckend (#0c1c29), 1 px Linie, Radius 10–12, kein Glas, kein Schatten. Sparsam einsetzen., Label oben (Plex Mono) + große Zahl + Mint-Balken
- Telegram-Handy-Mockup mit Meldung „Live-Wette · Über 2,5 Tore · Minute 68 · Quote 1,55“ und Etikett „Beispielansicht“
- Große Zahl mit Verlauf Weiß→Mint (Trefferquote), darunter Kennzahlen-Reihe (Live-Wetten, Treffer, Ø-Quote, Gewinnschwelle in Rot)

## Regeln (verbindlich)
1. Lesbarkeit zuerst: Text und Kacheln heben sich klar vom Hintergrund ab. Hinter Text immer abdunkeln (Verlauf oder Schleier), keine hellen Effekte hinter Schrift.
2. Beispiel-Inhalte immer als „Beispiel“/„Beispielansicht“ kennzeichnen.
3. Keine Rendite, keine Einsätze, keine Stufen/Modellwerte, keine Einsatzempfehlung, kein Gewinnversprechen. Dieses Dokument regelt nur das Aussehen: Welche Zahlen ein Kanal überhaupt zeigt, entscheidet die jeweilige Kanal-Regel (Homepage: Wetten, Treffer, Trefferquote, Ø-Quote, Gewinnschwelle; Instagram/TikTok/Shorts: derzeit keine Zahlen in Ergebnis-Beiträgen).
4. Ergebnisse inkl. Testphase immer mit Hinweis „Testphase 18.09.–30.11.2026, mit den Regeln vom 30.11.2026 berechnet“. Nie „Rückrechnung“.
5. 18+ und „Statistische Einschätzung, keine Gewinngarantie“ auf jeder Werbegrafik.

## Fertige Hintergründe (ohne Text) — marke/stadion/
Je Szene in drei Formaten: `_feed-1080x1350.jpg` (Instagram-Feed 4:5), `_story-1080x1920.jpg` (Story/Reel/TikTok), `_quer-1920x1080.jpg` (YouTube/Desktop).
1-stadion · 2-daten · 3-meldung · 4-trackrecord (echte Jahreskurve Stand 05.12.2026) · 5-totale

## Neue Hintergründe rendern
Die 3D-Szene ist `tools/stadion/stadion-src.js` (gebaut als `stadion.js` auf der Homepage).
Homepage-Ordner lokal ausliefern (`python3 -m http.server`), `index.html?poster` im Headless-Chromium öffnen
(SwiftShader: `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`), Textebenen ausblenden
(`.szenen,.st-content,.nav,.to-top{display:none}` und `.st-poster{display:none}`), dann `window.__frame(t, p)` aufrufen und Screenshot.
p: 0 Stadion · 0,275 Daten · 0,47 Meldung · 0,68 Trackrecord · 0,95 Totale. Hochformat nutzt automatisch eigene Kamerawege.
