# Layout-Regel: Inhalt vertikal mittig (Daniel, 01.01.2027)

Kurze Inhalte stehen nicht oben am Rand, sondern mittig im freien Bereich zwischen Logo-Zeile und Fußzeile. Ist die Seite voll, bleibt der Inhalt dort, wo er hinpasst (kein Verschieben über den Rand). Eine einzelne Zeile darf auch weiter oben stehen, wenn es im Layout besser aussieht.

## Umsetzung
- `tools/ig_tagesbeitraege.py` (Tag, Woche, Monat; Karussell 1080x1350, Stories 1080x1920): in `render_html` wird vor dem Screenshot die Kennzeile (`.eb`) und die Tabelle (`.tb`) gemeinsam per `translateY` in die Mitte zwischen `.top` (Logo) und `.foot` gesetzt (nur nach unten, höchstens 320 px).
- `tools/marke_vorlagen.py`, Funktion `page()`: Skript `ZENTRIEREN_JS` setzt alles zwischen Logo-Zeile und Fußzeile mittig (gilt damit auch für `highlight_stories.py`, `karussell_quote.py` und Story-Teaser). Ausnahme: `<div class="in" data-no-center>`.
- Neue Generatoren: dieselbe Regel übernehmen (Inhalt messen, Mitte des freien Bereichs berechnen, nur verschieben, wenn Platz ist) und vor dem Einplanen einen Kontaktbogen ansehen.
- Reels (`tools/immersiv2`, Engine): Hook oben bleibt bewusst (Titel ab Frame 1 im 4:5-Fenster). Änderung nur für NEUE Reels nach Rücksprache mit Daniel.
