#!/usr/bin/env python3
"""Erzeugt die Google-Seiten für sportwetten-radar.net:
- monatsbericht-JJJJ-MM.html je Monat aus trackrecord-daten.js
- monatsberichte.html (Übersicht)
- live-wetten-ueber-unter.html, rendite-erklaert.html, verlustserien.html
- sitemap.xml
Aufruf: python3 seiten_generator.py /pfad/zum/repo
"""
import json, re, sys, os, datetime

REPO = sys.argv[1] if len(sys.argv) > 1 else "."
V = "20261021"
BASE = "https://sportwetten-radar.net/"
WISSEN_DATUM = "2026-11-11"  # bei inhaltlicher Änderung der Wissen-Seiten anpassen
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]


def de(n, d=1):
    s = f"{abs(n):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


def signed(n, d=1):
    if n > 0:
        return "+" + de(n, d)
    if n < 0:
        return "−" + de(n, d)
    return de(0, d)


def load_months():
    import subprocess
    out = subprocess.run(["node", "-e", "global.window={};require(process.argv[1]);console.log(JSON.stringify(window.TRACKRECORD))",
                          os.path.abspath(os.path.join(REPO, "trackrecord-daten.js"))], capture_output=True, text=True, check=True).stdout
    data = json.loads(out)
    return sorted([m for m in data if re.match(r"^\d{4}-\d{2}$", m.get("monat", ""))],
                  key=lambda m: m["monat"])


def mname(key):
    y, m = key.split("-")
    return f"{MONATE[int(m) - 1]} {y}"


def head(title, desc, path):
    return f"""<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{BASE}{path}">
<meta name="theme-color" content="#0a1620">
<link rel="apple-touch-icon" href="assets/logo-icon.png">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Sportwetten Radar">
<meta property="og:locale" content="de_DE">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}assets/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/logo-ring-small.png" type="image/png">
<link rel="stylesheet" href="style.css?v={V}">
<link rel="stylesheet" href="seiten.css?v=1">
<link rel="stylesheet" href="v2.css?v=1">
<script>function loadScript(a){{var b=document.getElementsByTagName("head")[0],c=document.createElement("script");c.type="text/javascript",c.src="https://tracker.metricool.com/resources/be.js",c.onreadystatechange=a,c.onload=a,b.appendChild(c)}}loadScript(function(){{beTracker.t({{hash:"e60965c637f67cfd464d124c72f26885"}})}});</script>
</head>
<body>
"""


def nav_and_footer(repo_page="risikohinweis.html"):
    h = open(os.path.join(REPO, repo_page), encoding="utf-8").read()
    nav = h[h.index('<nav class="nav">'):h.index("</nav>") + 6]
    foot = h[h.index("<footer>"):h.index("</footer>") + 9]
    return nav, foot


KANAL_ZEILE = """
  <p class="wissen-kanal">Alle Live-Wetten und Ergebnisse stehen öffentlich im
  <a href="https://t.me/sportwettenradar" target="_blank" rel="noopener">Ergebnis-Kanal auf Telegram</a>.
  Wie das Ganze auf Telegram abläuft, erklärt die Seite <a href="sportwetten-telegram.html">Sportwetten auf Telegram</a>.</p>
"""


def page(path, title, desc, eyebrow, h1, inner, ld=None):
    nav, foot = nav_and_footer()
    # Jede erzeugte Seite verlinkt einmal im Text auf den öffentlichen Ergebnis-Kanal (Auffindbarkeit, 11.11.2026)
    kanal = "" if "t.me/sportwettenradar" in inner else KANAL_ZEILE
    ldjs = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' if ld else ""
    html = (head(title, desc, path).replace("</head>", ldjs + "</head>") + "\n" + nav + f"""

<div class="legal-header">
  <div class="wrap">
    <span class="eyebrow">{eyebrow}</span>
    <h1>{h1}</h1>
  </div>
</div>

<article class="legal-doc legal-justify wissen">
  <a class="back-link" href="index.html">← Zurück zur Startseite</a>
{inner}{kanal}
  <p class="wissen-foot">18+ · Sportwetten sind mit einem Verlustrisiko verbunden. Vergangene Ergebnisse sind kein Versprechen für zukünftige.
  Hilfe bei Glücksspielproblemen: <a href="tel:08001372700">0800 1 37 27 00</a> (kostenlos, anonym) · <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a></p>
</article>

""" + foot + """

<script src="start.js"></script>
<script src="menu.js?v=4"></script>
<script src="seiten.js?v=1"></script>
</body>
</html>
""")
    ref = open(os.path.join(REPO, "risikohinweis.html"), encoding="utf-8").read()
    v = re.search(r"style\.css\?v=([0-9a-z]+)", ref)
    if v:
        html = re.sub(r"style\.css\?v=[0-9a-z]+", "style.css?v=" + v.group(1), html)
    # Gemeinsamer Unterseiten-Stil (06.12.2026): Version wie auf risikohinweis.html
    for datei in ("seiten.css", "seiten.js", "v2.css"):
        vs = re.search(datei.replace(".", r"\.") + r"\?v=([0-9a-z]+)", ref)
        if vs:
            html = re.sub(datei.replace(".", r"\.") + r"\?v=[0-9a-z]+", datei + "?v=" + vs.group(1), html)
    open(os.path.join(REPO, path), "w", encoding="utf-8").write(html)
    return path


def article_ld(title, desc, path, date):
    return {"@context": "https://schema.org", "@type": "Article", "headline": title, "description": desc,
            "inLanguage": "de-DE", "datePublished": date, "dateModified": date,
            "mainEntityOfPage": BASE + path,
            "author": {"@type": "Organization", "name": "Sportwetten Radar", "url": BASE},
            "publisher": {"@type": "Organization", "name": "Sportwetten Radar",
                          "logo": {"@type": "ImageObject", "url": BASE + "assets/logo-icon.png"}}}


FUSSNOTE = "* 18.09.–30.11.: nachträglich berechnet, nicht live verschickt."


QUELLE_TEXT = {"nachtraeglich": "Nachträglich berechnet. Die Regeln wurden auf diesen Daten entwickelt. Diese Wetten wurden so nicht versendet.",
               "mitschrift": "In Echtzeit festgehalten, überwiegend nicht als Tipp versendet.", "live": "Live versendet."}
QUELLE_KURZ = {"nachtraeglich": "Teils nachträglich berechnet.", "mitschrift": "Teils nur mitgeschrieben.", "live": "Teils live versendet."}


def tr_block(monat=None, fallback="", liste=False):
    """Gleiche Darstellung wie auf der Startseite (Kennzahlen, Linie, Monatstabelle), gerendert von trackrecord.js."""
    idx = open(os.path.join(REPO, "index.html"), encoding="utf-8").read()
    v1 = re.search(r"trackrecord-daten\.js\?v=([0-9a-z]+)", idx)
    v2 = re.search(r"trackrecord\.js\?v=([0-9a-z]+)", idx)
    attr = f' data-tr-monat="{monat}"' if monat else (" data-tr-liste" if liste else "")
    return f"""<div class="trk" data-tr{attr}>
    <div data-tr-body><noscript>{fallback}</noscript></div>
  </div>
  <script src="trackrecord-daten.js?v={v1.group(1) if v1 else '1'}"></script>
  <script src="trackrecord.js?v={v2.group(1) if v2 else '1'}"></script>"""


def month_pages(months):
    paths = []
    for i, m in enumerate(months):
        L, E = m["live"], m["einzelspiele"]
        MR = m.get("moneyrace")
        mq = (MR["treffer"] / MR["tipps"] * 100) if MR and MR.get("tipps") else 0
        mr_teil = ""
        if MR and MR.get("tipps"):
            mr_teil = f"""
  <h2><span class="num">02</span>Money Race{(" (ab " + MR["ab"][8:10] + "." + MR["ab"][5:7] + ".)") if MR.get("ab") else ""}</h2>
  <table class="kv">
    <tr><th>Tipps</th><td>{MR['tipps']}</td></tr>
    <tr><th>Treffer</th><td>{MR['treffer']} ({de(mq)} %)</td></tr>
{('    <tr><th>Ø-Quote</th><td>' + de(MR['quote'], 2) + '</td></tr>') if MR.get('quote') else ''}
{('    <tr><th>Längste Verlustserie</th><td>' + str(MR['verlustserie']) + ' in Folge</td></tr>') if 'verlustserie' in MR else ''}
{('    <tr><th>Abgebrochen oder verschoben</th><td>' + str(MR['abgebrochen']) + '</td></tr>') if MR.get('abgebrochen') is not None else ''}
  </table>
  <p>Money Race meldet immer nur einen Tipp zur selben Zeit. Die Trefferquote gilt je Tipp, abgebrochene oder verschobene Tipps
  zählen wir getrennt und nicht als Treffer. Ein Tag läuft wie bei den Live-Wetten von 08:00 bis 08:00 Uhr. Die Statistik ist von der der Live-Wetten getrennt.</p>
"""
        n_ein = "03" if mr_teil else "02"
        n_ord = "04" if mr_teil else "03"
        q = L["treffer"] / L["wetten"] * 100 if L["wetten"] else 0
        eq = E["treffer"] / E["tipps"] * 100 if E["tipps"] else 0
        qu = L.get("quote")
        name = mname(m["monat"])
        path = f"monatsbericht-{m['monat']}.html"
        title = f"Monatsbericht {name}: Live-Wetten, " + ("Money Race und " if MR and MR.get("tipps") else "") + "Einzelspiele — Sportwetten Radar"
        desc = (f"Ergebnisse {name}: {L['wetten']} Live-Wetten, {L['treffer']} Treffer ({de(q)} %)"
                + (f", Ø-Quote {de(qu, 2)}" if qu else "") +
                f", längste Verlustserie {L['verlustserie']}."
                + (f" Money Race: {MR['treffer']} von {MR['tipps']} Tipps ({de(mq)} %)." if MR and MR.get("tipps") else "")
                + f" Einzelspiele: {E['treffer']} von {E['tipps']} getroffen.")
        nachbarn = []
        if i > 0:
            nachbarn.append(f'<a href="monatsbericht-{months[i-1]["monat"]}.html">← {mname(months[i-1]["monat"])}</a>')
        nachbarn.append('<a href="monatsberichte.html">Alle Monatsberichte</a>')
        if i < len(months) - 1:
            nachbarn.append(f'<a href="monatsbericht-{months[i+1]["monat"]}.html">{mname(months[i+1]["monat"])} →</a>')
        teile_html = ""
        if m.get("teile"):
            teile_html = "\n  <ul>\n" + "".join(
                f"    <li><strong>{t['von'][8:10]}.{t['von'][5:7]}.–{t['bis'][8:10]}.{t['bis'][5:7]}.: {t['treffer']} von {t['wetten']}.</strong> {QUELLE_TEXT[t['q']]}</li>\n"
                for t in m["teile"]) + "  </ul>"
            desc += " " + " ".join(QUELLE_KURZ[t["q"]] for t in m["teile"])
            testsatz = ""
        elif m.get("rueckrechnung"):
            testsatz = (" Die Live-Wetten dieses Monats sind ab dem 18.09. nachträglich berechnet und wurden nicht live verschickt; davor fehlen die Eingangsdaten."
                        if m["monat"] == "2026-09" else
                        " Die Live-Wetten dieses Monats sind nachträglich berechnet und wurden nicht live verschickt. Ab dem 01.12.2026 zählt jede verschickte Live-Wette.")
        else:
            testsatz = ""
        inner = f"""
  <p>Am 1. jedes Monats veröffentlichen wir den Monatsbericht für den Vormonat. Hier stehen alle Zahlen für
  {name} — auch die unangenehmen.{testsatz}</p>

  {tr_block(m["monat"])}

  <h2><span class="num">01</span>Live-Wetten im Detail</h2>{teile_html}
  <table class="kv">
    <tr><th>Wetten</th><td>{L['wetten']}</td></tr>
    <tr><th>Treffer</th><td>{L['treffer']} ({de(q)} %)</td></tr>
{('    <tr><th>Ø-Quote</th><td>' + de(qu, 2) + '</td></tr>') if qu else ''}
    <tr><th>Längste Verlustserie</th><td>{L['verlustserie']} in Folge</td></tr>
  </table>
  <p>Ø-Quote ist der Durchschnitt der Quoten aller gesetzten Live-Wetten des Monats. Eine Rendite zeigen wir nicht, sie hängt von deiner eigenen Quote ab. Ein einzelner Monat ist stark vom Zufall abhängig.
  Verlustserien gehören dazu. Wie du deine eigene Rendite rechnest, erklären wir unter
  <a href="rendite-erklaert.html">Rendite erklärt</a>.</p>

{mr_teil}
  <h2><span class="num">{n_ein}</span>Einzelspiele zum Kombinieren</h2>
  <table class="kv">
    <tr><th>Tipps</th><td>{E['tipps']}</td></tr>
    <tr><th>Treffer</th><td>{E['treffer']} ({de(eq)} %)</td></tr>
  </table>
  <p>Für Einzelspiele zeigen wir nur die Trefferquote. Da jeder seinen Wettschein selbst zusammenstellt,
  gibt es keine einheitliche Quote, auf die sich eine Rendite seriös rechnen ließe.</p>

  <h2><span class="num">{n_ord}</span>Einordnung</h2>
  <p>Ein einzelner Monat sagt wenig. Gute und schwache Monate wechseln sich ab, und auch bei hoher
  Trefferquote sind mehrere Fehlschläge in Folge normal (siehe <a href="verlustserien.html">Verlustserien</a>).
  Den Verlauf aller Monate und die Jahreskurve der Trefferquote findest du im <a href="index.html#trackrecord">Trackrecord</a>.</p>

  <p class="wissen-pager">{' · '.join(nachbarn)}</p>
"""
        y, mo = map(int, m["monat"].split("-"))
        pub = (datetime.date(y + (mo == 12), mo % 12 + 1, 1)).isoformat()
        paths.append((page(path, title, desc, "Monatsbericht", name, inner, article_ld(title, desc, path, pub)), pub))
    # Übersicht
    rows = "\n".join(
        f'    <tr><td><a href="monatsbericht-{m["monat"]}.html">{mname(m["monat"])}{"*" if m.get("rueckrechnung") and not m.get("teile") else ""}</a></td>'
        f'<td>{m["live"]["wetten"]}</td><td>{m["live"]["treffer"]}</td>'
        + (f'<td>{de(m["live"]["quote"], 2)}</td>' if m["live"].get("quote") else '<td>–</td>')
        + (f'<td>{m["live"]["verlustserie"]}</td>' if "verlustserie" in m["live"] else '<td>–</td>') + '</tr>'
        for m in reversed(months))
    fn = f"<p>{FUSSNOTE}</p>" if any(m.get("rueckrechnung") and not m.get("teile") for m in months) else ""
    da = {t["q"] for m in months for t in m.get("teile", [])}
    for q in ("nachtraeglich", "mitschrift", "live"):
        if q in da:
            zr = {"nachtraeglich": "18.09.–11.11.2026", "mitschrift": "12.11.–27.12.2026", "live": "Ab 28.12.2026"}[q]
            fn += f"<p>{zr}: {QUELLE_TEXT[q]}</p>"
    fallback = ('<table class="kv"><tr><th>Monat</th><th>Wetten</th><th>Treffer</th><th>Ø-Quote</th><th>Verlustserie</th></tr>' + rows + "</table>" + fn)
    inner = f"""
  <p>Jeden Monat veröffentlichen wir am 1. die Ergebnisse des Vormonats. Alle Berichte bleiben dauerhaft
  einsehbar — die starken wie die schwachen.</p>
  {tr_block(None, fallback, liste=True)}
"""
    t = "Alle Monatsberichte — Sportwetten Radar"
    d = "Alle Monatsberichte von Sportwetten Radar: Live-Wetten und Money Race mit Trefferquote, Ø-Quote und Verlustserien, Einzelspiele mit Trefferquote."
    paths.append((page("monatsberichte.html", t, d, "Trackrecord", "Alle Monatsberichte", inner), None))
    return paths


WISSEN = [
    ("live-wetten-ueber-unter.html",
     "Live-Wetten auf Über/Unter Tore einfach erklärt — Sportwetten Radar",
     "Was ist eine Über/Unter-Wette, wie funktioniert sie live während des Spiels und worauf kommt es bei der Quote an? Die Grundlagen verständlich erklärt.",
     "Wissen", "Live-Wetten auf Über/Unter Tore",
     """
  <p>Über/Unter gehört zu den bekanntesten Wettarten im Fußball. Du wettest nicht darauf, wer gewinnt,
  sondern darauf, wie viele Tore insgesamt fallen. Das macht die Wette unabhängig davon, welches Team du
  stärker findest.</p>

  <h2><span class="num">01</span>Wie funktioniert Über/Unter?</h2>
  <p>Der Buchmacher setzt eine Grenze, meist mit einer halben Zahl, damit es kein Unentschieden gibt.
  Bei „Über 2,5 Tore“ gewinnst du, wenn mindestens drei Tore fallen. Bei „Unter 2,5 Tore“ gewinnst du,
  wenn höchstens zwei Tore fallen. Gezählt werden in der Regel die Tore beider Mannschaften in der regulären
  Spielzeit inklusive Nachspielzeit, ohne Verlängerung und Elfmeterschießen.</p>

  <h2><span class="num">02</span>Was ist anders bei Live-Wetten?</h2>
  <p>Vor dem Anpfiff steht die Quote fest. Während des Spiels ändert sie sich laufend: mit dem Spielstand,
  der verbleibenden Zeit und dem Spielverlauf. Fällt lange kein Tor, wird „Über“ teurer zu treffen und
  die Quote steigt. Nach einem Tor, einer Roten Karte oder während eines Videobeweises setzen Buchmacher
  den Markt für einige Minuten aus. In dieser Zeit gibt es gar keine Quote.</p>
  <p>Die Live-Quote beruht vor allem auf Spielstand und Spielzeit. Was auf dem Platz passiert, also
  Druckphasen, Torchancen und Abschlüsse, fließt nicht immer sofort in die Quote ein. Genau dort setzt eine
  datenbasierte Analyse an: Sie wertet Spieldruck, Torchancen und die aktuelle Quote laufender Spiele aus.</p>

  <h2><span class="num">03</span>Quote und Wahrscheinlichkeit</h2>
  <p>Jede Quote enthält eine Wahrscheinlichkeit: 1 geteilt durch die Quote. Eine Quote von 1,60 entspricht
  rund 62,5 %. Wer auf Dauer mit Quote 1,60 nicht verlieren will, muss also mehr als 62,5 % seiner Wetten
  treffen. Eine hohe Trefferquote allein bedeutet deshalb noch keinen Gewinn. Entscheidend ist das
  Verhältnis von Trefferquote und Quote. Mehr dazu unter <a href="rendite-erklaert.html">Rendite erklärt</a> und
  <a href="quote-1-70-bedeutung.html">Was bedeutet Quote 1,70?</a></p>

  <h2><span class="num">04</span>Was Sportwetten Radar macht</h2>
  <p>Sportwetten Radar wertet laufende Spiele in Echtzeit aus und meldet per Telegram eine Live-Wette,
  sobald ein Spiel unsere Kriterien erfüllt. Wir vermitteln
  keine Wetten und geben keine Einsatzempfehlung. Die Entscheidung bleibt bei dir. Wie es bisher gelaufen ist,
  steht im <a href="index.html#trackrecord">Trackrecord</a> und in den <a href="monatsberichte.html">Monatsberichten</a>.</p>
""", "2026-10-27"),
    ("rendite-erklaert.html",
     "Rendite bei Sportwetten erklärt: Trefferquote, Quote und Einsätze — Sportwetten Radar",
     "Wie berechnet man die Rendite bei Sportwetten selbst? Break-even, Formel und Rechenbeispiel, und warum nur die eigene Quote zählt.",
     "Wissen", "Rendite bei Sportwetten erklärt",
     """
  <p>Viele Tippgeber werben mit Trefferquoten. Die Trefferquote allein sagt aber nicht, ob am Ende Geld
  übrig bleibt. Dafür braucht es die Rendite. Hier erklären wir, wie du sie mit deinen eigenen Wetten selbst rechnest.</p>

  <h2><span class="num">01</span>Nur mit deinen eigenen Wetten rechnen</h2>
  <p>Die Quote in einer Meldung ist die Einstiegsquote zum Zeitpunkt der Meldung. Du steigst womöglich zu einer anderen
  Quote ein. Deshalb zeigen wir keine Rendite, sondern Treffer, Ø-Quote und Break-even. Deine Rendite rechnest du
  mit deinen eigenen Wetten: mit deiner eigenen Quote und deinen eigenen Treffern.</p>
  <p>Wichtig: Wer auf eine höhere Quote wartet, verpasst die Spiele, in denen das Tor schnell fällt. Unsere Trefferquote
  mit einer eigenen, höheren Quote zu verrechnen, ergibt deshalb eine falsche Rendite.</p>
  <p>Am einfachsten rechnest du mit gleichem Einsatz pro Wette. Diesen Grundeinsatz nennen wir „1 Einheit“.
  Wie viel du einsetzt, entscheidest du eigenverantwortlich. Wir geben keine Einsatzempfehlung. Beträge nennen wir nur als Rechenbeispiel.</p>

  <h2><span class="num">02</span>Rechenbeispiel</h2>
  <p>Angenommen, du spielst 10 Wetten mit je 1 Einheit zu einer Quote von 1,45:</p>
  <ul>
    <li>7 Treffer bringen je 0,45 Einheiten Gewinn: zusammen +3,15 Einheiten.</li>
    <li>3 Fehlschläge kosten je 1 Einheit: zusammen −3,0 Einheiten.</li>
    <li>Ergebnis: +0,15 Einheiten bei 10 eingesetzten Einheiten, also eine Rendite von +1,5 %.</li>
  </ul>
  <p>Mit nur 6 Treffern sähe es anders aus: 6 × 0,45 = +2,7 Einheiten, 4 Fehlschläge = −4,0 Einheiten,
  Ergebnis −1,3 Einheiten, also −13 %. Ein Treffer weniger von zehn macht aus einem Plus ein Minus.</p>

  <h2><span class="num">03</span>Die Formeln</h2>
  <ul>
    <li><strong>Break-even = 1 ÷ Ø-Quote.</strong> Beispiel: 1 ÷ 1,45 = 69,0 %. Ab dieser Trefferquote gleichen Treffer und Fehlschläge sich aus.</li>
    <li><strong>Rendite = Trefferquote × Ø-Quote − 1.</strong> Beispiel: 0,70 × 1,45 − 1 = +1,5 %; bei 65 % Treffern: 0,65 × 1,45 − 1 = −5,8 %.</li>
    <li><strong>Gewinn in Einheiten = Rendite × Anzahl Wetten.</strong> Beispiel: 1,5 % von 200 Wetten = +3 Einheiten.</li>
  </ul>
  <p>Setze immer deine eigenen Zahlen ein: deine Trefferquote und die Ø-Quote, zu der du selbst gewettet hast.</p>

  <h2><span class="num">04</span>Warum die Trefferquote nicht reicht</h2>
  <p>Ab welcher Trefferquote du im Plus bist, hängt von der Quote ab: bei 1,60 ab 62,5 %, bei 1,80
  ab 55,6 %, bei 1,40 erst ab 71,4 %. Wer eine hohe Trefferquote mit niedrigen Quoten erreicht, kann
  trotzdem verlieren (wie eine Quote in eine Wahrscheinlichkeit übersetzt wird, steht unter
  <a href="quote-1-70-bedeutung.html">Was bedeutet Quote 1,70?</a>). Deshalb zeigen wir für Live-Wetten neben der Trefferquote immer die Durchschnittsquote (Ø-Quote) und den Break-even. Eine Rendite zeigen wir nirgends.
  Für <a href="index.html#produkt">Einzelspiele zum Kombinieren</a> zeigen wir nur die Trefferquote, weil
  jeder seinen Wettschein selbst zusammenstellt und es keine einheitliche Quote gibt.</p>

  <h2><span class="num">05</span>Was die Rendite nicht ist</h2>
  <p>Die Rendite beschreibt die Vergangenheit, nicht die Zukunft. Sie gilt nur für deine eigenen Wetten zu deinen eigenen Quoten.
  Und auch ein starker Zeitraum schützt nicht vor schwachen Wochen, siehe <a href="verlustserien.html">Verlustserien</a>.</p>

  <h2><span class="num">06</span>Einsatzmodelle und Progression</h2>
  <p>Im angehefteten Beitrag des Mitgliederkanals steht als Rechenbeispiel ein Einsatzmodell, bei dem der Einsatz nach Verlusten steigt (Progression).
  Wir werten es nicht aus. Das ist keine Einsatzempfehlung, die Nutzung erfolgt eigenverantwortlich.
  Progressionsmodelle können schneller zu hohen Verlusten führen und brauchen mehr Kapital. Weder die Analyse noch ein Einsatzmodell verändert die Wahrscheinlichkeit, dass eine Wette gewinnt. Vergangene Ergebnisse sind kein
  Versprechen für die Zukunft.</p>
""", "2026-10-27"),
    ("verlustserien.html",
     "Verlustserien bei Sportwetten: Warum sie normal sind — Sportwetten Radar",
     "Wie wahrscheinlich sind mehrere Fehlschläge in Folge, selbst bei hoher Trefferquote? Verlustserien mit Zahlen erklärt, plus warum ein fester Einsatz wichtig ist.",
     "Wissen", "Verlustserien: warum sie dazugehören",
     """
  <p>Auch bei einer hohen Trefferquote gehen Wetten verloren, und manchmal mehrere direkt hintereinander.
  Das ist kein Zeichen, dass etwas nicht stimmt, sondern Statistik. Wer das vorher weiß, trifft bessere
  Entscheidungen.</p>

  <h2><span class="num">01</span>Wie oft kommt das vor?</h2>
  <p>Angenommen, 60 % aller Wetten werden getroffen. Dann geht jede einzelne Wette mit 40 % verloren.
  Über viele Wetten hinweg sind Serien trotzdem praktisch sicher. Gerechnet für 100 Wetten:</p>
  <table class="kv">
    <tr><th>Mindestens 3 Fehlschläge in Folge</th><td>ca. 99 %</td></tr>
    <tr><th>Mindestens 4 Fehlschläge in Folge</th><td>ca. 80 %</td></tr>
    <tr><th>Mindestens 5 Fehlschläge in Folge</th><td>ca. 46 %</td></tr>
    <tr><th>Mindestens 6 Fehlschläge in Folge</th><td>ca. 21 %</td></tr>
  </table>
  <p>Bei 400 Wetten, also etwa einem halben Jahr, liegt die Wahrscheinlichkeit für eine Serie von
  mindestens 5 Fehlschlägen schon bei über 90 %. Die Rechnung geht davon aus, dass die Wetten
  voneinander unabhängig sind.</p>

  <h2><span class="num">02</span>Warum wir sie offen zeigen</h2>
  <p>In jedem <a href="monatsberichte.html">Monatsbericht</a> steht die längste Verlustserie, und die Jahreskurve
  der Trefferquote im <a href="index.html#trackrecord">Trackrecord</a> zeigt, wie sie zwischendurch schwankt. Wer nur Gewinne zeigt, verschweigt die Hälfte. Wer vorher weiß, wie tief es zwischendurch
  gehen kann, gerät nicht in Panik, wenn es passiert.</p>

  <h2><span class="num">03</span>Einsatz und Verlustserien</h2>
  <p>Nach einer Serie ist die Versuchung groß, den Einsatz zu erhöhen, um Verluste „zurückzuholen“.
  Genau das kann aus einer normalen Serie einen großen Verlust machen. Wir geben keine Einsatzempfehlung: Wie viel du einsetzt, entscheidest du eigenverantwortlich. Ein Modell mit steigenden Einsätzen nach Verlusten (Progression) kann Verluste schneller vergrößern und braucht mehr Kapital. Bei längeren Serien, auch 6 oder 7 Fehlschläge in Folge sind möglich, kann eine Progression Verluste vergrößern. Setze nur, was du bereit bist zu verlieren.</p>

  <h2><span class="num">04</span>Wenn es sich nicht mehr gut anfühlt</h2>
  <p>Wenn du merkst, dass du Verlusten hinterherjagst oder mehr setzt als geplant, mach eine Pause.
  Beratung gibt es kostenlos und anonym beim Beratungstelefon Glücksspielsucht unter
  <a href="tel:08001372700">0800 1 37 27 00</a> und auf <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.
  Mehr im <a href="risikohinweis.html">Risikohinweis</a>.</p>
"""),
    ("sportwetten-telegram.html",
     "Sportwetten auf Telegram: Live-Wetten-Analyse per Bot — Sportwetten Radar",
     "Wie funktionieren Sportwetten-Tipps auf Telegram? Bot, Kanal und Gruppe im Vergleich, worauf du achten solltest und wie Sportwetten Radar Live-Wetten per Telegram meldet.",
     "Telegram", "Sportwetten auf Telegram",
     """
  <p>Telegram ist für Sportwetten-Analysen besonders verbreitet. Der Grund ist einfach: Live-Wetten leben
  von Sekunden. Eine Meldung muss sofort auf dem Handy ankommen, ohne dass ein Algorithmus sie
  verzögert oder ausblendet. Telegram stellt Nachrichten aus Kanälen und von Bots direkt zu.</p>

  <h2><span class="num">01</span>Kanal, Gruppe oder Bot – der Unterschied</h2>
  <ul>
    <li><strong>Kanal:</strong> Nur der Betreiber schreibt, alle anderen lesen. Gut für Meldungen und Ergebnisse.</li>
    <li><strong>Gruppe:</strong> Alle Mitglieder können schreiben. Lebendig, aber oft unübersichtlich – und ein
    beliebter Ort für Werbung und unseriöse Angebote.</li>
    <li><strong>Bot:</strong> Ein automatisches Programm, mit dem du persönlich chattest. Er kann dich zum Beispiel
    für ein Angebot freischalten, dir dein Abo anzeigen oder deine Kündigung entgegennehmen.</li>
  </ul>

  <h2><span class="num">02</span>So funktioniert Sportwetten Radar auf Telegram</h2>
  <ul>
    <li><strong>Der Bot</strong> (<a href="https://t.me/KILivewetten_bot" target="_blank" rel="noopener">@KILivewetten_bot</a>)
    ist dein Zugang: Warteliste, Buchung, Abo-Übersicht und Kündigung laufen über ihn.</li>
    <li><strong>Der Mitgliederkanal</strong> meldet Live-Wetten in Echtzeit, sobald die Analyse eines laufenden
    Spiels eine Gelegenheit zeigt, dazu bis zu 5 Einzelspiele pro Tag.</li>
    <li><strong>Der Money-Race-Kanal</strong> (im Abo enthalten) meldet Live-Tipps auf <span style="white-space:nowrap">„Über x,5 Tore“</span> während laufender Spiele,
    immer nur einen Tipp zur selben Zeit. Passt kein Spiel, gibt es keinen Tipp.</li>
    <li><strong>Der öffentliche Ergebnis-Kanal</strong>
    (<a href="https://t.me/sportwettenradar" target="_blank" rel="noopener">Ergebnis-Kanal auf Telegram</a>) zeigt kostenlos
    jede Live-Wette nach ihrer Auswertung, die Einzelspiele des Tages sowie Tages-, Wochen- und Monatsbilanzen.
    So kannst du prüfen, wie es wirklich läuft, bevor du dich entscheidest.</li>
  </ul>

  <h2><span class="num">03</span>Der öffentliche Ergebnis-Kanal im Detail</h2>
  <p>Der <a href="https://t.me/sportwettenradar" target="_blank" rel="noopener">Ergebnis-Kanal von Sportwetten Radar</a>
  ist für alle offen, du brauchst dafür kein Abo. Dort steht jede Live-Wette im Fußball, nachdem das Spiel
  ausgewertet ist, mit Ergebnis, Quote und Treffer oder Fehlschlag. Dazu kommen die Tages-, Wochen- und Monatsbilanzen.
  So entsteht ein Trackrecord, den du selbst nachprüfen kannst, auch mit den schwachen Tagen. Die Zusammenfassung
  pro Monat steht außerdem auf der Homepage unter <a href="monatsberichte.html">Monatsberichte</a>.
  Der Kanal enthält keine Gewinnversprechen, keine Einsatzempfehlung und keine individuelle Beratung. 18+, Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.</p>

  <h2><span class="num">04</span>Worauf du bei Telegram-Tipps achten solltest</h2>
  <p>Auf Telegram gibt es viele Wett-Kanäle – leider auch viele, die mit „sicheren Tipps“ oder angeblich
  manipulierten Spielen werben. Seriöse Anbieter nennen einen Betreiber mit Impressum, zeigen alle Ergebnisse
  inklusive Verlusten und versprechen keine Gewinne. Eine ausführliche Checkliste findest du unter
  <a href="seriose-tippgeber-erkennen.html">Seriöse Tippgeber erkennen</a>.</p>

  <h2><span class="num">05</span>Unsere Zahlen</h2>
  <p>Alle Ergebnisse stehen im <a href="index.html#trackrecord">Trackrecord</a> und in den
  <a href="monatsberichte.html">Monatsberichten</a>, auch die schwachen Monate. Wir zeigen Treffer, Ø-Quote und Break-even. Wie du deine eigene Rendite rechnest, erklären wir unter
  <a href="rendite-erklaert.html">Rendite erklärt</a>.</p>
""", "2026-11-11"),
    ("seriose-tippgeber-erkennen.html",
     "Telegram-Tippgruppen: So erkennst du seriöse Tippgeber — Sportwetten Radar",
     "Sind Wett-Tipps auf Telegram seriös? Checkliste mit 8 Merkmalen und den typischen Warnzeichen unseriöser Tippgruppen – von Gewinngarantien bis Krypto-Zahlung.",
     "Wissen", "Seriöse Tippgeber erkennen",
     """
  <p>Tippgruppen und Wett-Kanäle gibt es auf Telegram zu Tausenden. Einige arbeiten ordentlich, viele nicht.
  Verbraucherschützer und Medien berichten immer wieder über Abzocke mit „sicheren Tipps“. Mit diesen
  Merkmalen trennst du seriöse von unseriösen Angeboten.</p>

  <h2><span class="num">01</span>8 Merkmale seriöser Tippgeber</h2>
  <ul>
    <li><strong>Erkennbarer Betreiber:</strong> Impressum mit ladungsfähiger Anschrift, Datenschutzerklärung und AGB.</li>
    <li><strong>Alle Ergebnisse, dauerhaft:</strong> Gewinne und Verluste bleiben sichtbar. Nichts wird gelöscht. Nachträglich berechnete Zeiträume sind als solche gekennzeichnet.</li>
    <li><strong>Trefferquote und Quote zusammen:</strong> Eine hohe Trefferquote allein sagt wenig – entscheidend ist das Verhältnis zur Quote. Seriöse Anbieter nennen deshalb auch die Durchschnittsquote und legen offen, wie sie die Rendite rechnen (<a href="rendite-erklaert.html">Rendite erklärt</a>).</li>
    <li><strong>Verlustserien werden genannt:</strong> Wer offenlegt, wie tief es zwischendurch ging, ist ehrlich (<a href="verlustserien.html">Verlustserien</a>).</li>
    <li><strong>Keine Gewinngarantie:</strong> Sportwetten sind mit einem Verlustrisiko verbunden. Wer etwas anderes verspricht, ist unseriös.</li>
    <li><strong>Prüfbar vor dem Kauf:</strong> Ergebnisse lassen sich kostenlos verfolgen, bevor Geld fließt.</li>
    <li><strong>Normale Zahlungswege:</strong> Zahlung über bekannte Anbieter mit Beleg, keine Überweisung an Privatpersonen oder in Kryptowährung.</li>
    <li><strong>Einfache Kündigung:</strong> Klare Laufzeiten und ein Kündigungsweg, der ohne Hürden funktioniert.</li>
  </ul>

  <h2><span class="num">02</span>Typische Warnzeichen</h2>
  <ul>
    <li>„100 % sicher“, „Fixed Matches“, „garantierter Gewinn“ oder das Versprechen, Verluste mit höheren Einsätzen sicher „zurückzuholen“</li>
    <li>Screenshots von Wettscheinen mit hohen Gewinnen, aber keine vollständige Bilanz</li>
    <li>Zeitdruck: „Nur heute“, „Letzte Plätze“, „Jetzt oder nie“</li>
    <li>Zahlung per Krypto, Gutscheinkarte oder an private Konten</li>
    <li>Hauptgeschäft sind Bonuscodes von Wettanbietern statt eigener Analysen</li>
    <li>Kein Impressum, nur ein anonymer Telegram-Name</li>
  </ul>

  <h2><span class="num">03</span>Wie wir es halten</h2>
  <p>Sportwetten Radar nennt einen Betreiber im <a href="impressum.html">Impressum</a>, veröffentlicht jede Live-Wette
  nach ihrer Auswertung kostenlos im <a href="https://t.me/sportwettenradar" target="_blank" rel="noopener">Ergebnis-Kanal</a>
  und zeigt alle Monate im <a href="monatsberichte.html">Trackrecord</a>. Wir vermitteln keine Wetten, geben keine
  Gewinngarantie und arbeiten nicht mit Bonuscodes von Wettanbietern. Bezahlt wird über Stripe mit Beleg.</p>
""", "2026-10-22"),
    ("live-wetten-analyse.html",
     "Live-Wetten-Analyse im Fußball: Was Spieldaten verraten — Sportwetten Radar",
     "Wie funktioniert eine Live-Wetten-Analyse im Fußball? Welche Spieldaten zählen, warum die Quote dem Spielverlauf hinterherhinken kann und wo die Grenzen liegen.",
     "Wissen", "Live-Wetten-Analyse im Fußball",
     """
  <p>Bei Wetten vor dem Anpfiff zählt vor allem, was man über beide Mannschaften weiß. Bei Live-Wetten kommt
  etwas Entscheidendes dazu: das, was gerade auf dem Platz passiert. Eine Live-Analyse versucht, aus den
  laufenden Spieldaten zu erkennen, ob die aktuelle Quote das Spielgeschehen richtig abbildet.</p>

  <h2><span class="num">01</span>Welche Daten zählen</h2>
  <ul>
    <li><strong>Spielstand und Spielminute:</strong> Die Grundlage jeder Live-Quote.</li>
    <li><strong>Torschüsse und Schüsse aufs Tor:</strong> Zeigen, wie viel tatsächlich passiert.</li>
    <li><strong>Gefährliche Angriffe und Ecken:</strong> Geben Hinweise auf Druckphasen.</li>
    <li><strong>Quotenverlauf:</strong> Zeigt, wie der Wettmarkt das Spiel gerade einschätzt.</li>
    <li><strong>Ballbesitz:</strong> Wird oft überschätzt. Viel Ballbesitz ohne Abschlüsse sagt wenig.</li>
  </ul>

  <h2><span class="num">02</span>Warum Markt und Spielverlauf auseinanderlaufen können</h2>
  <p>Live-Quoten reagieren stark auf Spielstand und verbleibende Zeit. Ob eine Mannschaft gerade Druck macht
  und Chancen herausspielt, fließt nicht immer sofort ein. In solchen Momenten kann die Quote vom tatsächlichen
  Spielgeschehen abweichen. Eine datenbasierte Analyse macht solche Abweichungen sichtbar; ob eine Wette gewinnt, sagt sie nicht voraus.</p>

  <h2><span class="num">03</span>Die Grenzen</h2>
  <ul>
    <li>Statistik beschreibt Wahrscheinlichkeiten, keine Gewissheiten. Auch eine gute Analyse liegt oft daneben.</li>
    <li>Live-Daten kommen mit kurzer Verzögerung, und Buchmacher setzen Märkte nach Toren oder Karten für einige Minuten aus.</li>
    <li>Deine Quote beim Buchmacher kann leicht von der Quote zum Zeitpunkt der Analyse abweichen.</li>
    <li>Ob sich eine Methode lohnt, zeigt nur eine lange, vollständige Bilanz – nicht ein einzelner Tag.</li>
  </ul>

  <h2><span class="num">04</span>Wie Sportwetten Radar arbeitet</h2>
  <p>Sportwetten Radar wertet laufende Spiele in Echtzeit aus und meldet per <a href="sportwetten-telegram.html">Telegram</a>
  eine Live-Wette, wenn ein Spiel unsere Kriterien erfüllt. Die genaue Methodik ist unser Betriebsgeheimnis,
  die Ergebnisse sind es nicht: Sie stehen vollständig im <a href="index.html#trackrecord">Trackrecord</a> und im
  kostenlosen <a href="https://t.me/sportwettenradar" target="_blank" rel="noopener">Ergebnis-Kanal</a>.</p>
""", "2026-10-22"),
    ("quote-1-70-bedeutung.html",
     "Was bedeutet Quote 1,70? Wahrscheinlichkeit und Gewinn erklärt — Sportwetten Radar",
     "Was sagt eine Quote von 1,70 über die Wahrscheinlichkeit aus? Ab welcher Trefferquote lohnt sie sich? Mit Rechenbeispiel, Tabelle und Erklärung der Buchmacher-Marge.",
     "Wissen", "Was bedeutet Quote 1,70?",
     """
  <p>Eine Quote von 1,70 sieht harmlos aus. Dahinter steckt aber eine klare Aussage: Der Markt hält das
  Ereignis für ziemlich wahrscheinlich, zahlt aber nur einen kleinen Aufschlag. Hier erklären wir, was die
  Zahl bedeutet und wie du sie selbst nachrechnest.</p>

  <h2><span class="num">01</span>Was du bei Quote 1,70 bekommst</h2>
  <p>Die Quote ist der Faktor, mit dem dein Einsatz multipliziert wird, wenn die Wette getroffen wird.
  Bei 1 Einsatz und Quote 1,70 bekommst du 1,70 Einsätze zurück. Davon ist 1 Einsatz dein eigener, der
  Gewinn beträgt also 0,70 Einsätze. Geht die Wette verloren, ist der ganze Einsatz weg. Ein Treffer
  gleicht deshalb nur 0,70 eines Fehlschlags aus.</p>

  <h2><span class="num">02</span>Welche Wahrscheinlichkeit steckt drin?</h2>
  <p>Die in der Quote enthaltene Wahrscheinlichkeit ist 1 geteilt durch die Quote:
  1 ÷ 1,70 = 0,588, also rund 58,8 %. Das ist zugleich die Trefferquote, die du auf Dauer mindestens
  brauchst, um mit dieser Quote nicht zu verlieren.</p>
  <table class="kv">
    <tr><th>Quote 1,40</th><td>71,4 %</td></tr>
    <tr><th>Quote 1,55</th><td>64,5 %</td></tr>
    <tr><th>Quote 1,70</th><td>58,8 %</td></tr>
    <tr><th>Quote 2,00</th><td>50,0 %</td></tr>
    <tr><th>Quote 2,50</th><td>40,0 %</td></tr>
  </table>
  <p class="wissen-note">Die Tabelle zeigt die Mindest-Trefferquote ohne Gewinn und Verlust, gerechnet als 1 ÷ Quote.</p>

  <h2><span class="num">03</span>Rechenbeispiel: 10 Wetten zu Quote 1,70</h2>
  <ul>
    <li>6 Treffer bringen je 0,70 Einsätze Gewinn: zusammen +4,2 Einsätze. 4 Fehlschläge kosten −4,0 Einsätze.
    Ergebnis: +0,2 Einsätze, also eine Rendite von +2 %.</li>
    <li>Mit 5 Treffern: +3,5 Einsätze minus 5,0 Einsätze, Ergebnis −1,5 Einsätze, also −15 %.</li>
  </ul>
  <p>Schon 6 statt 5 Treffer von zehn entscheidet zwischen einem kleinen Plus und einem deutlichen Minus.
  Bei so knapper Marge zählt jede einzelne Wette. Wie du daraus deine Rendite rechnest, steht unter
  <a href="rendite-erklaert.html">Rendite erklärt</a>.</p>

  <h2><span class="num">04</span>Die Quote ist nicht die ganze Wahrheit</h2>
  <p>Buchmacher verdienen an der Marge: Die Wahrscheinlichkeiten aller möglichen Ausgänge ergeben zusammen mehr als
  100 %. Ein Beispiel mit angenommenen Quoten: Über 2,5 Tore zu 1,70 und Unter 2,5 Tore zu 2,10.
  Dann ergibt 58,8 % + 47,6 % zusammen 106,4 %. Die Marge liegt hier bei rund 6,4 %. Die „faire“ Wahrscheinlichkeit
  für Über liegt damit eher bei rund 55 %, nicht bei 58,8 %. Du brauchst also eine bessere Einschätzung als
  die des Marktes, nicht nur eine gute.</p>

  <h2><span class="num">05</span>Was das für Live-Wetten bedeutet</h2>
  <p>Live ändert sich die Quote mit Spielstand und Spielzeit. Eine Quote von 1,70 kann in Minute 60 etwas ganz anderes bedeuten
  als vor dem Anpfiff. Wie das bei Über/Unter aussieht, steht unter
  <a href="live-wetten-ueber-unter.html">Live-Wetten auf Über/Unter Tore</a>. Und auch bei einer Trefferquote von rund 59 %
  gehen vier von zehn Wetten verloren, oft mehrere hintereinander (<a href="verlustserien.html">Verlustserien</a>).
  Setze deshalb nie mehr, als du bereit bist zu verlieren.</p>

  <h2><span class="num">06</span>Das Video dazu</h2>
  <div class="yt-embed" data-yt="75tMIKqfsJc">
    <button type="button" class="yt-load" aria-label="Video von YouTube laden">▶ Video laden: Quote richtig lesen</button>
    <p class="wissen-note">Mit dem Klick lädst du das Video von YouTube (Google). Dabei werden Daten an YouTube übertragen.
    Mehr dazu in der <a href="datenschutz.html#youtube">Datenschutzerklärung</a>.</p>
  </div>
  <style>
    .yt-embed { margin-top: 16px; }
    .yt-embed .yt-load { display: block; width: 100%; aspect-ratio: 16 / 9; background: #0a1620; color: #fff; border: 1px solid var(--line); border-radius: 12px; font: inherit; font-size: 16px; cursor: pointer; }
    .yt-embed .yt-load:hover, .yt-embed .yt-load:focus-visible { border-color: var(--accent); }
    .yt-embed iframe { display: block; width: 100%; aspect-ratio: 16 / 9; border: 0; border-radius: 12px; }
  </style>
  <script>
  (function () {
    document.querySelectorAll(".yt-embed").forEach(function (box) {
      var btn = box.querySelector(".yt-load");
      if (!btn) return;
      btn.addEventListener("click", function () {
        var f = document.createElement("iframe");
        f.src = "https://www.youtube-nocookie.com/embed/" + box.getAttribute("data-yt") + "?autoplay=1&rel=0";
        f.title = "Quote richtig lesen: Was eine Quote von 1,60 wirklich bedeutet";
        f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
        f.allowFullscreen = true;
        btn.replaceWith(f);
      });
    });
  })();
  </script>
""", "2026-10-27"),
    ("ueber-1-5-tore.html",
     "Was ist Über 1,5 Tore? Wette, Quote und Live-Chancen erklärt — Sportwetten Radar",
     "Was bedeutet Über 1,5 Tore, wie wahrscheinlich ist es vor dem Anpfiff und wie ändern sich die Chancen live mit Spielstand und Minute? Mit Rechenbeispiel und Tabelle.",
     "Wissen", "Was ist Über 1,5 Tore?",
     """
  <p>„Über 1,5 Tore“ gehört zu den einfachsten Wetten im Fußball. Die Quote ist meist niedrig, und genau das
  wird oft unterschätzt. Hier erklären wir, was die Wette bedeutet, welche Chance dahintersteckt und warum
  sich der Preis live mit jeder Minute ändert.</p>

  <h2><span class="num">01</span>Was bedeutet Über 1,5 Tore?</h2>
  <p>Du gewinnst, wenn in der regulären Spielzeit mindestens zwei Tore fallen, egal bei welchem Team. Bei
  0:0 oder 1:0 verlierst du, bei 1:1, 2:0 oder 3:2 gewinnst du. „Unter 1,5 Tore“ ist das Gegenstück: höchstens
  ein Tor. Die halbe Zahl sorgt dafür, dass es kein Unentschieden gibt. Die Grundlagen zu Über/Unter stehen unter
  <a href="live-wetten-ueber-unter.html">Live-Wetten auf Über/Unter Tore</a>.</p>

  <h2><span class="num">02</span>Wie wahrscheinlich ist das vor dem Anpfiff?</h2>
  <p>Ein einfaches Rechenmodell dafür ist die Poisson-Verteilung. Angenommen, in einem Spiel fallen im Schnitt
  2,7 Tore pro 90 Minuten. Dann liegt die Chance auf mindestens zwei Tore bei rund 75,1 %. Eine Quote ohne
  Aufschlag wäre damit etwa 1,33 (1 ÷ 0,751). Wie du eine Quote in eine Wahrscheinlichkeit übersetzt, steht unter
  <a href="quote-1-70-bedeutung.html">Was bedeutet Quote 1,70?</a></p>

  <h2><span class="num">03</span>Wie ändert sich die Chance live?</h2>
  <p>Mit jeder Minute ohne Tor bleibt weniger Zeit. Dasselbe Rechenbeispiel (2,7 Tore pro 90 Minuten) für die
  Restzeit, die „faire“ Quote ist wieder 1 ÷ Chance:</p>
  <table class="kv">
    <tr><th>Stand und Minute</th><td>Chance auf Über 1,5</td><td>faire Quote</td></tr>
    <tr><th>0:0, Minute 30</th><td>53,7 %</td><td>1,86</td></tr>
    <tr><th>0:0, Minute 60</th><td>22,8 %</td><td>4,39</td></tr>
    <tr><th>0:0, Minute 80</th><td>3,7 %</td><td>27,0</td></tr>
    <tr><th>1:0, Minute 30</th><td>83,5 %</td><td>1,20</td></tr>
    <tr><th>1:0, Minute 60</th><td>59,3 %</td><td>1,69</td></tr>
    <tr><th>1:0, Minute 80</th><td>25,9 %</td><td>3,86</td></tr>
  </table>
  <p class="wissen-note">Rechenbeispiel mit konstanter Torrate. Echte Quoten enthalten zusätzlich die Marge des Anbieters.</p>
  <p>Beim Stand 1:0 reicht ein weiteres Tor, bei 0:0 braucht es zwei. Deshalb liegen die Chancen so weit auseinander.
  Eine Wette auf Über 1,5 bei 0:0 in Minute 60 ist nicht „fast dieselbe“ wie vor dem Anpfiff, sie ist etwas ganz anderes.</p>

  <h2><span class="num">04</span>Was das Modell nicht kann</h2>
  <ul>
    <li>Die Torrate ist in Wirklichkeit nicht konstant: Nach Rückständen, Karten oder Wechseln ändert sich das Spiel.</li>
    <li>Jedes Spiel hat eine eigene erwartbare Torzahl. Die 2,7 sind nur ein Beispiel.</li>
    <li>Niedrige Quoten brauchen hohe Trefferquoten: Bei Quote 1,33 musst du auf Dauer mehr als 75 % treffen, um nicht zu verlieren.
    Mehr dazu unter <a href="rendite-erklaert.html">Rendite erklärt</a>.</li>
    <li>Auch eine wahrscheinliche Wette geht manchmal verloren, oft mehrere hintereinander (<a href="verlustserien.html">Verlustserien</a>).</li>
  </ul>

  <h2><span class="num">05</span>Was Sportwetten Radar daraus macht</h2>
  <p>Wir vergleichen den Spielverlauf mit der Einschätzung des Marktes und zeigen, welche Live-Wetten dabei auffallen.
  Alle Ergebnisse stehen im <a href="index.html#trackrecord">Trackrecord</a>, die schwachen eingeschlossen.
  Das Beispiel hier ist ein Rechenbeispiel, keine Empfehlung. Wetten kann Geld kosten. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.</p>
""", "2026-11-02"),
    ("lohnen-sich-live-wetten.html",
     "Lohnen sich Live-Wetten? Chancen und Risiken ehrlich erklärt — Sportwetten Radar",
     "Lohnen sich Live-Wetten wirklich? Was für Live-Wetten spricht, was dagegen, warum die Marge und der Zufall oft stärker sind als die Trefferquote, und worauf du achten solltest.",
     "Wissen", "Lohnen sich Live-Wetten?",
     """
  <p>Die ehrliche Antwort vorweg: Für die meisten Wettenden lohnen sich Live-Wetten nicht. Das liegt nicht an
  „Live“, sondern an der Marge des Anbieters, an der Ungewissheit und an der Disziplin, die es braucht.
  Hier erklären wir, was für Live-Wetten spricht, was dagegen, und woran du eine ehrliche Bilanz erkennst.</p>

  <h2><span class="num">01</span>Was für Live-Wetten spricht</h2>
  <ul>
    <li>Du siehst das Spiel, bevor du wettest: Tempo, Chancen, Druck. Vor dem Anpfiff gibt es nur Erwartungen.</li>
    <li>Quoten reagieren auf Stand und Spielzeit, nicht immer auf alles, was auf dem Platz passiert. Daten über den
    Spielverlauf können deshalb eine Abweichung zeigen (mehr dazu unter
    <a href="live-wetten-analyse.html">Live-Wetten und Spieldaten</a>).</li>
    <li>Wetten wie <a href="ueber-1-5-tore.html">Über 1,5 Tore</a> werden in der Restzeit mit mehr Spieldaten betrachtet
    als vor dem Spiel, ohne dass das den Ausgang vorhersagbar macht.</li>
  </ul>

  <h2><span class="num">02</span>Was dagegen spricht</h2>
  <ul>
    <li><strong>Marge:</strong> In jeder Quote steckt ein Aufschlag. Zwei Quoten von 1,90 ergeben zusammen 105,3 %.
    Diesen Aufschlag musst du auf Dauer erst einmal ausgleichen, bevor etwas übrig bleibt.</li>
    <li><strong>Tempo:</strong> Live fällt die Entscheidung in Sekunden. Das begünstigt Bauchentscheidungen und
    Nachsetzen nach Verlusten.</li>
    <li><strong>Verzögerung und Sperren:</strong> Nach einem Tor, einer Roten Karte oder einem Videobeweis setzen
    Anbieter den Markt für einige Minuten aus. Deine Quote kann sich zwischen Entscheidung und Abgabe verändern.</li>
    <li><strong>Viele Wetten in kurzer Zeit:</strong> Je mehr du wettest, desto mehr Marge zahlst du, und desto
    größer wird der Einsatz insgesamt.</li>
  </ul>

  <h2><span class="num">03</span>Rechenbeispiel: Wie knapp es ist</h2>
  <p>Angenommen, du spielst 100 Wetten mit gleichem Einsatz zur Quote 1,80. Dann brauchst du auf Dauer eine
  Trefferquote von mehr als 55,6 % (1 ÷ 1,80), um nicht zu verlieren:</p>
  <ul>
    <li>55 Treffer: 55 × 0,80 = +44 Einsätze, 45 Fehlschläge = −45 Einsätze, Ergebnis −1 Einsatz, also −1 %.</li>
    <li>56 Treffer: 56 × 0,80 = +44,8 Einsätze, 44 Fehlschläge = −44 Einsätze, Ergebnis +0,8 Einsätze, also +0,8 %.</li>
  </ul>
  <p>Ein einziger Treffer entscheidet hier zwischen Minus und Plus. Wie das Verhältnis von Quote und Trefferquote
  funktioniert, steht unter <a href="rendite-erklaert.html">Rendite erklärt</a> und
  <a href="quote-1-70-bedeutung.html">Was bedeutet Quote 1,70?</a></p>

  <h2><span class="num">04</span>Der Zufall ist lauter als du denkst</h2>
  <p>Bei 100 Wetten zur Quote 1,80 und einer „wahren“ Trefferquote von 55,6 % schwankt die Zahl der Treffer
  typischerweise um etwa ±5. Jeder Treffer mehr oder weniger verschiebt das Ergebnis um 1,8 Einsätze. Das
  ergibt allein durch Zufall eine Schwankung von rund ±9 Prozentpunkten bei der Rendite. Ein guter oder
  schlechter Monat sagt deshalb wenig aus. Erst eine lange, vollständige Bilanz zeigt, ob eine Methode trägt
  (<a href="verlustserien.html">Verlustserien</a> gehören dazu).</p>

  <h2><span class="num">05</span>Woran du eine ehrliche Bilanz erkennst</h2>
  <ul>
    <li>Alle Wetten sind enthalten, auch die verlorenen. Nichts wird nachträglich gelöscht.</li>
    <li>Die Trefferquote wird zusammen mit der Durchschnittsquote gezeigt, die Rendite mit offengelegter Rechenweise, über einen langen Zeitraum und nicht für einzelne Tage.</li>
    <li>Der Zeitraum ist klar, und es wird gesagt, welche Zahlen nachträglich berechnet wurden.</li>
    <li>Es gibt keine Gewinnversprechen. Mehr dazu unter
    <a href="seriose-tippgeber-erkennen.html">Seriöse Tippgeber erkennen</a>.</li>
  </ul>

  <h2><span class="num">06</span>Unser Ansatz</h2>
  <p>Sportwetten Radar wertet laufende Spiele aus und zeigt, welche Live-Wetten dabei auffallen. Wir vermitteln
  keine Wetten und geben keine Einsatzempfehlung. Wie es bisher lief, steht im
  <a href="index.html#trackrecord">Trackrecord</a> und in den <a href="monatsberichte.html">Monatsberichten</a>,
  mit den schwachen Phasen. Das ist kein Versprechen für die Zukunft. Wetten kann Geld kosten. Setze nie mehr, als du
  bereit bist zu verlieren. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.</p>
""", "2026-11-03"),
    ("tore-zweite-halbzeit.html",
     "Wie viele Tore fallen in der 2. Halbzeit? Chancen und Quoten erklärt — Sportwetten Radar",
     "Fallen in der zweiten Halbzeit mehr Tore als in der ersten? Was dahintersteckt, wie sich die Chance auf ein weiteres Tor mit der Spielzeit verändert und was das für Live-Wetten bedeutet. Mit Rechenbeispiel.",
     "Wissen", "Wie viele Tore fallen in der 2. Halbzeit?",
     """
  <p>Viele Fußballfans haben das Gefühl, dass nach der Pause mehr passiert. Stimmt das, und was bedeutet es für
  Live-Wetten? Hier erklären wir, warum die zweite Halbzeit meist torreicher ist, wie sich die Chance auf ein
  weiteres Tor mit jeder Minute verändert und wo die Grenzen einer einfachen Rechnung liegen.</p>

  <h2><span class="num">01</span>Fallen nach der Pause mehr Tore?</h2>
  <p>In den meisten Ligen fallen in der zweiten Halbzeit etwas mehr Tore als in der ersten. Wie groß der Unterschied
  ist, hängt von Liga, Saison und Spielstil ab, deshalb nennen wir hier keine Pauschalzahl. Gründe, die häufig genannt werden:</p>
  <ul>
    <li>Die Kräfte lassen nach, Räume werden größer und Abwehrreihen verlieren an Ordnung.</li>
    <li>Zurückliegende Teams gehen mehr Risiko, Führende lassen Konter zu.</li>
    <li>Wechsel bringen frische Spieler, und gegen Ende kommt die Nachspielzeit dazu.</li>
  </ul>
  <p>Das sind Tendenzen, keine Regeln. Ein einzelnes Spiel kann ganz anders verlaufen.</p>

  <h2><span class="num">02</span>Rechenbeispiel: Wie viele Tore sind zu erwarten?</h2>
  <p>Angenommen, in einem Spiel fallen im Schnitt 2,7 Tore, davon 55 % nach der Pause. Dann sind das rund 1,2 Tore in
  der ersten und rund 1,5 Tore in der zweiten Halbzeit. Die Chance, dass in der zweiten Halbzeit mindestens ein Tor fällt,
  liegt mit dem einfachen Rechenmodell der Poisson-Verteilung bei rund 77 %. Anders gesagt: In etwa jedem vierten bis fünften
  Spiel bleibt die zweite Halbzeit ohne Tor. Wie du eine Chance in eine Quote übersetzt, steht unter
  <a href="quote-1-70-bedeutung.html">Was bedeutet Quote 1,70?</a></p>

  <h2><span class="num">03</span>Wie ändert sich die Chance mit der Spielzeit?</h2>
  <p>Mit jeder Minute ohne Tor bleibt weniger Zeit. Dasselbe Beispiel: die Chance auf mindestens ein weiteres Tor
  bis zum Abpfiff (Minute 46 ist der Anpfiff der zweiten Halbzeit). Die „faire“ Quote ist wieder 1 ÷ Chance:</p>
  <table class="kv">
    <tr><th>Zeit</th><td>Chance</td><td>faire Quote</td></tr>
    <tr><th>Minute 46</th><td>77,3 %</td><td>1,29</td></tr>
    <tr><th>Minute 60</th><td>62,8 %</td><td>1,59</td></tr>
    <tr><th>Minute 75</th><td>39,0 %</td><td>2,56</td></tr>
    <tr><th>Minute 85</th><td>15,2 %</td><td>6,57</td></tr>
  </table>
  <p class="wissen-note">Rechenbeispiel mit konstanter Torrate in der zweiten Halbzeit, ohne Nachspielzeit. Echte Quoten enthalten zusätzlich die Marge des Anbieters.</p>
  <p>Die Chance sinkt nicht gleichmäßig in Prozentpunkten, die faire Quote steigt dagegen immer schneller. Wer spät im Spiel
  auf ein weiteres Tor wettet, bekommt deshalb hohe Quoten, aber nur noch wenig Zeit. Das Beispiel zeigt auch, warum eine
  Wette in Minute 85 etwas ganz anderes ist als dieselbe Wette in Minute 60.</p>

  <h2><span class="num">04</span>Was die einfache Rechnung nicht kann</h2>
  <ul>
    <li>Die Torrate ist nicht konstant: Spielstand, Karten, Wechsel und Spielweise verändern sie laufend.</li>
    <li>Jedes Spiel hat eine eigene erwartbare Torzahl. Die 2,7 Tore und die 55 % sind nur ein Beispiel.</li>
    <li>Die Nachspielzeit ist unterschiedlich lang und in der Tabelle nicht enthalten.</li>
    <li>Auch eine wahrscheinliche Wette geht manchmal verloren, oft mehrere hintereinander (<a href="verlustserien.html">Verlustserien</a>).</li>
  </ul>

  <h2><span class="num">05</span>Was das für Live-Wetten bedeutet</h2>
  <p>Wetten wie <a href="ueber-1-5-tore.html">Über 1,5 Tore</a> oder auf weitere Tore werden in der zweiten Halbzeit
  entschieden. Ob sie sich lohnen, hängt von Quote, Marge und Disziplin ab, nicht allein von der Torchance
  (<a href="lohnen-sich-live-wetten.html">Lohnen sich Live-Wetten?</a>). Wie Über/Unter funktioniert, steht unter
  <a href="live-wetten-ueber-unter.html">Live-Wetten auf Über/Unter Tore</a>.</p>

  <h2><span class="num">06</span>Was Sportwetten Radar daraus macht</h2>
  <p>Wir vergleichen den Spielverlauf mit der Einschätzung des Marktes und zeigen, welche Live-Wetten dabei auffallen.
  Alle Ergebnisse stehen im <a href="index.html#trackrecord">Trackrecord</a>, die schwachen eingeschlossen.
  Das Beispiel hier ist ein Rechenbeispiel, keine Empfehlung. Wetten kann Geld kosten. Setze nie mehr, als du bereit bist
  zu verlieren. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.</p>
""", "2026-11-10"),
    ("einzelwette-oder-kombiwette.html",
     "Einzelwette oder Kombiwette? Chance, Quote und Risiko erklärt — Sportwetten Radar",
     "Was ist der Unterschied zwischen Einzelwette und Kombiwette? Wie sich Quoten multiplizieren, warum die Trefferchance schneller sinkt und was das für dein Risiko bedeutet. Mit Rechenbeispiel.",
     "Wissen", "Einzelwette oder Kombiwette?",
     """
  <p>Bei einer Einzelwette setzt du auf ein Ereignis. Bei einer Kombiwette (auch Kombi oder Mehrfachwette) verbindest du
  mehrere Tipps zu einem Schein. Sie gewinnt nur, wenn alle Tipps treffen. Dafür werden die Quoten
  multipliziert. Hier erklären wir, was das für Chance und Risiko bedeutet.</p>

  <h2><span class="num">01</span>Der Unterschied in kurz</h2>
  <ul>
    <li><strong>Einzelwette:</strong> ein Tipp, eine Quote. Verliert er, ist der Einsatz weg, gewinnt er, bekommst du Einsatz mal Quote.</li>
    <li><strong>Kombiwette:</strong> mehrere Tipps auf einem Schein. Die Gesamtquote ist das Produkt der Einzelquoten. Ein einziger Fehlschlag macht den ganzen Schein zum Verlust.</li>
  </ul>

  <h2><span class="num">02</span>Quoten multiplizieren sich, Chancen auch</h2>
  <p>Drei Tipps mit je 1,40 ergeben eine Kombi-Quote von 1,40 × 1,40 × 1,40 = 2,74. Das wirkt attraktiv, aber auch
  die Chancen werden multipliziert. Wenn jeder Tipp mit 75 % trifft, trifft die Kombi nur mit 0,75 × 0,75 × 0,75 = rund 42 %.
  Mit jedem zusätzlichen Tipp sinkt die Chance deutlich schneller, als die Quote steigt.</p>

  <h2><span class="num">03</span>Rechenbeispiel: Was kostet jeder weitere Tipp?</h2>
  <p>Angenommen, jeder Tipp trifft mit 75 % und der Anbieter schlägt auf jede Quote 5 % Marge auf (die Quote ist also
  um diesen Anteil niedriger als die faire Quote). Dann ergibt sich:</p>
  <table class="kv">
    <tr><th>Tipps</th><td>Trefferchance</td><td>Rückfluss je 100 €</td></tr>
    <tr><th>1</th><td>75,0 %</td><td>95,2 €</td></tr>
    <tr><th>2</th><td>56,3 %</td><td>90,7 €</td></tr>
    <tr><th>3</th><td>42,2 %</td><td>86,4 €</td></tr>
    <tr><th>4</th><td>31,6 %</td><td>82,3 €</td></tr>
    <tr><th>5</th><td>23,7 %</td><td>78,4 €</td></tr>
  </table>
  <p class="wissen-note">Rechenbeispiel mit gleich großer Trefferchance und gleicher Marge je Tipp, Durchschnitt über viele Scheine. Echte Margen und Chancen weichen ab.</p>
  <p>Die Marge des Anbieters wird bei jedem Tipp mitgerechnet, bei einer Kombi also mehrfach. Dadurch sinkt der
  durchschnittliche Rückfluss mit jedem weiteren Tipp. Das ist der Grund, warum Kombis für den Anbieter besonders
  lukrativ sind.</p>

  <h2><span class="num">04</span>Warum Kombis trotzdem beliebt sind</h2>
  <ul>
    <li>Niedrige Einzelquoten (zum Beispiel 1,30) lohnen sich einzeln kaum, zusammen ergeben sie eine höhere Quote.</li>
    <li>Ein kleiner Einsatz kann einen größeren Gewinn bringen. Dafür sind Verluste häufiger, als es sich anfühlt.</li>
    <li>Ein Schein mit mehreren Spielen macht Spaß. Wer Kombis spielt, sollte sie als Unterhaltung mit kleinem Einsatz sehen.</li>
  </ul>

  <h2><span class="num">05</span>Worauf du bei Kombis achten solltest</h2>
  <ul>
    <li>Jeder zusätzliche Tipp senkt die Trefferchance. Weniger Tipps heißt meist weniger Risiko.</li>
    <li>Tipps in demselben Spiel hängen oft zusammen. Die einfache Multiplikation stimmt dann nicht mehr.</li>
    <li>Lege den Einsatz vorher fest und erhöhe ihn nicht nach Verlusten (<a href="verlustserien.html">Verlustserien</a>).</li>
    <li>Eine hohe Trefferquote einzelner Tipps sagt nichts darüber, wie oft eine Kombi aufgeht. Wie Trefferquote und Quote zusammenhängen, steht unter
    <a href="rendite-erklaert.html">Rendite erklärt</a>.</li>
  </ul>

  <h2><span class="num">06</span>Was Sportwetten Radar daraus macht</h2>
  <p>Neben den <a href="live-wetten-ueber-unter.html">Live-Wetten</a> liefern wir bis zu fünf Einzelspiele pro Tag, die du
  selbst kombinieren kannst, wenn du möchtest. Wir vermitteln keine Wetten und geben keine Einsatzempfehlung. Weil jeder seinen Schein
  selbst zusammenstellt, gibt es keine einheitliche Quote. Deshalb zeigen wir bei den Einzelspielen nur die Trefferquote je Tipp,
  im <a href="index.html#trackrecord">Trackrecord</a> mit den schwachen Phasen. Eine Kombi trifft nur, wenn alle Tipps treffen.
  Das Beispiel hier ist ein Rechenbeispiel, keine Empfehlung. Wetten kann Geld kosten. Setze nie mehr, als du bereit bist
  zu verlieren. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.</p>
""", "2026-11-17"),
    ("erwartungswert-sportwetten.html",
     "Erwartungswert bei Sportwetten einfach erklärt — Sportwetten Radar",
     "Was ist der Erwartungswert bei Sportwetten, wie rechnest du ihn aus und warum sagt er nichts über die nächste Wette? Mit Rechenbeispiel zu Quote und Trefferquote.",
     "Wissen", "Erwartungswert bei Sportwetten",
     """
  <p>Der Erwartungswert zeigt, was eine Wette im Durchschnitt bringt, wenn du sie sehr oft spielst. Er sagt nicht,
  wie die nächste Wette ausgeht. Er hilft aber zu verstehen, warum eine hohe Trefferquote allein noch keine gute Wette macht.</p>

  <h2><span class="num">01</span>Die Rechnung in einem Satz</h2>
  <p>Erwartungswert je 1 € Einsatz = Trefferchance × Quote − 1. Ist das Ergebnis über null, bringt die Wette
  im Durchschnitt mehr zurück, als sie kostet. Bei null ist sie neutral, darunter verlierst du im Durchschnitt.
  Als Prozentwert gelesen ist das dasselbe wie die <a href="rendite-erklaert.html">Rendite</a> je Einsatz.</p>

  <h2><span class="num">02</span>Rechenbeispiel mit Quote 1,60</h2>
  <p>Bei Quote 1,60 liegt die Gewinnschwelle bei 1 ÷ 1,60 = 62,5 %. Das ist die Trefferchance, ab der sich die Wette
  im Durchschnitt nicht mehr verliert. Hier steht, was bei verschiedenen Trefferchancen im Durchschnitt zurückkommt:</p>
  <table class="kv">
    <tr><th>Chance</th><td>Wert je 1 €</td><td>Zurück je 100 €</td></tr>
    <tr><th>55 %</th><td>−0,12 €</td><td>88 €</td></tr>
    <tr><th>60 %</th><td>−0,04 €</td><td>96 €</td></tr>
    <tr><th>62,5 %</th><td>0,00 €</td><td>100 €</td></tr>
    <tr><th>65 %</th><td>+0,04 €</td><td>104 €</td></tr>
    <tr><th>70 %</th><td>+0,12 €</td><td>112 €</td></tr>
  </table>
  <p class="wissen-note">Rechenbeispiel, Durchschnitt über sehr viele gleichartige Wetten. Keine Prognose und keine Empfehlung.</p>
  <p>Auffällig: Schon bei 60 % Trefferchance, was sich nach viel anhört, ist der Erwartungswert bei dieser Quote negativ.
  Welche Trefferquote „gut“ ist, hängt immer von der Quote ab. Mehr dazu unter
  <a href="quote-1-70-bedeutung.html">Was bedeutet Quote 1,70?</a></p>

  <h2><span class="num">03</span>Das Problem: Die echte Trefferchance kennst du nicht</h2>
  <p>Im Beispiel steht die Trefferchance fest. In der Praxis musst du sie schätzen, und dort liegt die Schwierigkeit.
  Die Quote des Anbieters enthält eine Marge: Die Wahrscheinlichkeiten aller Ausgänge ergeben zusammen mehr als 100 %.
  Eine Wette hat deshalb nur dann einen positiven Erwartungswert, wenn deine Einschätzung besser ist als die des Marktes.
  Eine Schätzung, die nur auf Bauchgefühl beruht, ist dafür kein verlässlicher Maßstab.</p>

  <h2><span class="num">04</span>Der Erwartungswert sagt nichts über die nächste Wette</h2>
  <p>Auch eine Wette mit positivem Erwartungswert verliert oft. Bei 65 % Trefferchance gehen 35 von 100 Wetten verloren, und
  mehrere Verluste hintereinander sind normal (<a href="verlustserien.html">Verlustserien</a>). Dazu kommt die Streuung:
  Bei 100 Wetten mit einer echten Trefferchance von 65 % liegt die tatsächliche Trefferquote in etwa neun von zehn
  Fällen zwischen rund 57 % und 73 %. Ein paar Dutzend Wetten sagen also wenig darüber, ob jemand wirklich einen Vorteil hat.</p>

  <h2><span class="num">05</span>Woran du das prüfen kannst</h2>
  <ul>
    <li>Rechne bei jeder Quote die Gewinnschwelle aus (1 ÷ Quote) und vergleiche sie ehrlich mit der Trefferquote, die du wirklich nachweisen kannst.</li>
    <li>Zähle alle Wetten, nicht nur die gewonnenen. Fehlende Verlierer verzerren jede Statistik.</li>
    <li>Vertraue keiner Quote aus wenigen Wetten. Je kleiner die Stichprobe, desto größer der Zufall.</li>
    <li>Vorsicht bei Versprechen wie „sichere Gewinne“. Einen sicheren Gewinn gibt es bei Sportwetten nicht.
    Woran du unseriöse Angebote erkennst, steht unter <a href="seriose-tippgeber-erkennen.html">Seriöse Tippgeber erkennen</a>.</li>
  </ul>

  <h2><span class="num">06</span>Das Video dazu</h2>
  <div class="yt-embed" data-yt="rANGkwYSyFc">
    <button type="button" class="yt-load" aria-label="Video von YouTube laden">▶ Video laden: Erwartungswert einfach erklärt</button>
    <p class="wissen-note">Mit dem Klick lädst du das Video von YouTube (Google). Dabei werden Daten an YouTube übertragen.
    Mehr dazu in der <a href="datenschutz.html#youtube">Datenschutzerklärung</a>.</p>
  </div>
  <style>
    .yt-embed { margin-top: 16px; }
    .yt-embed .yt-load { display: block; width: 100%; aspect-ratio: 16 / 9; background: #0a1620; color: #fff; border: 1px solid var(--line); border-radius: 12px; font: inherit; font-size: 16px; cursor: pointer; }
    .yt-embed .yt-load:hover, .yt-embed .yt-load:focus-visible { border-color: var(--accent); }
    .yt-embed iframe { display: block; width: 100%; aspect-ratio: 16 / 9; border: 0; border-radius: 12px; }
  </style>
  <script>
  (function () {
    document.querySelectorAll(".yt-embed").forEach(function (box) {
      var btn = box.querySelector(".yt-load");
      if (!btn) return;
      btn.addEventListener("click", function () {
        var f = document.createElement("iframe");
        f.src = "https://www.youtube-nocookie.com/embed/" + box.getAttribute("data-yt") + "?autoplay=1&rel=0";
        f.title = "Erwartungswert einfach erklärt: Was eine gute Wette ausmacht";
        f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
        f.allowFullscreen = true;
        btn.replaceWith(f);
      });
    });
  })();
  </script>

  <h2><span class="num">07</span>Was Sportwetten Radar daraus macht</h2>
  <p>Wir zeigen im <a href="index.html#trackrecord">Trackrecord</a> die Trefferquote zusammen mit der Durchschnittsquote
  und der daraus folgenden Gewinnschwelle, auch in schwachen Phasen. Erst ab einer größeren Zahl gewerteter Wetten
  zeigen wir eine Kurve, weil kleine Stichproben vom Zufall bestimmt werden. Wir vermitteln keine Wetten und geben keine Einsatzempfehlung. Das Rechenbeispiel hier ist keine Empfehlung. Wetten kann Geld kosten. Setze nie mehr, als du bereit bist zu verlieren.
  Ab 18. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.</p>
""", "2026-11-24"),
    ("budget-sportwetten-festlegen.html",
     "Budget für Sportwetten festlegen: so ziehst du eine Grenze — Sportwetten Radar",
     "Wie legst du ein Budget für Sportwetten fest, wie trennst du es vom Alltagsgeld und welche Grenzen helfen dir, die Kontrolle zu behalten? Verständlich erklärt, ohne Einsatzempfehlung.",
     "Wissen", "Budget für Sportwetten festlegen",
     """
  <p>Ein Budget ist die Summe, die du für Sportwetten ausgeben darfst und im schlimmsten Fall komplett verlieren kannst,
  ohne dass dein Alltag darunter leidet. Du legst es fest, bevor du wettest, nicht währenddessen. Diese Seite erklärt,
  wie du dabei vorgehst. Sie ist keine Einsatzempfehlung: Welchen Betrag du für dich festlegst, entscheidest du allein.</p>

  <h2><span class="num">01</span>Warum ein Budget?</h2>
  <p>Sportwetten sind Glücksspiel. Auch eine Wette mit guter Analyse kann verlieren, und mehrere Verluste hintereinander
  sind normal (<a href="verlustserien.html">Verlustserien</a>). Ein festes Budget sorgt dafür, dass solche Phasen dich
  nicht in Geldnot bringen. Es nimmt dir außerdem Entscheidungen ab, die du in einer schlechten Phase sonst
  aus dem Gefühl heraus treffen würdest.</p>

  <h2><span class="num">02</span>Wie legst du das Budget fest?</h2>
  <ol>
    <li><b>Erst die festen Ausgaben.</b> Miete, Versicherungen, Rücklagen, Rechnungen und das tägliche Leben kommen zuerst.
    Nur was danach wirklich übrig ist, kommt überhaupt infrage.</li>
    <li><b>Nur Geld, das du verlieren kannst.</b> Frage dich ehrlich: Wenn dieser Betrag weg ist, ändert sich an meinem Leben etwas?
    Wenn ja, ist er zu hoch.</li>
    <li><b>Einen festen Zeitraum wählen.</b> Die meisten legen das Budget pro Monat fest. Was im Monat nicht aufgebraucht ist,
    wird nicht auf den nächsten Monat „gutgeschrieben“ und schon gar nicht aufgestockt.</li>
    <li><b>Aufschreiben.</b> Ein Budget, das nur im Kopf existiert, wird in der Praxis verschoben. Schreib die Zahl und das Datum auf.</li>
    <li><b>Getrennt halten.</b> Am besten liegt das Wettbudget auf einem eigenen Konto oder in einer eigenen Rubrik. So siehst du jederzeit, was verbraucht ist.</li>
  </ol>
  <p class="wissen-note">Wir nennen hier bewusst keinen Betrag und keinen Prozentsatz. Das richtige Budget hängt allein von deiner Lage ab.</p>

  <h2><span class="num">03</span>Was du nicht tun solltest</h2>
  <ul>
    <li><b>Verluste zurückholen.</b> Wer nach Verlusten mehr einsetzt, um sie auszugleichen, vergrößert das Risiko. Das Budget ist keine Schuld, die abgetragen werden muss.</li>
    <li><b>Nachschießen.</b> Ist das Monatsbudget aufgebraucht, ist Schluss bis zum nächsten Monat.
    Ein Nachschuss „nur noch dieses eine Mal“ ist das häufigste Warnzeichen für Kontrollverlust.</li>
    <li><b>Mit geliehenem Geld wetten.</b> Kredite, Überziehung oder Geld von Freunden gehören nie in ein Wettbudget.</li>
    <li><b>Gewinne automatisch wieder einsetzen.</b> Entscheide vorher, was mit Gewinnen passiert, sonst wird das Budget unbemerkt immer größer.</li>
  </ul>

  <h2><span class="num">04</span>Gesetzliche Grenzen helfen dir dabei</h2>
  <p>Bei lizenzierten Anbietern in Deutschland gilt grundsätzlich ein <b>anbieterübergreifendes monatliches Einzahlungslimit</b>
  (§ 6c Glücksspielstaatsvertrag 2021). Du musst bei der Registrierung ein eigenes Limit festlegen, und das gesetzliche
  Höchstmaß liegt grundsätzlich bei 1.000 € im Monat. Dein eigenes Budget darf und sollte deutlich darunter liegen,
  wenn es zu deiner Lage passt. Wer sich selbst schützen will, kann sich außerdem im Sperrsystem OASIS
  sperren lassen. Das Limit ist eine Obergrenze des Gesetzgebers, keine Empfehlung, wie viel du einsetzen solltest.</p>

  <h2><span class="num">05</span>Wann du das Budget überdenken solltest</h2>
  <p>Wenn du das Budget öfter überschreitest, Verluste vor anderen verheimlichst, dich beim Wetten
  getrieben fühlst oder an Geld für Wichtiges sparst, ist das ein Signal, eine Pause einzulegen oder dir Hilfe zu holen.
  Anlaufstellen sind zum Beispiel <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>
  und die kostenlose Telefonberatung der BZgA unter 0800 1 37 27 00.</p>

  <h2><span class="num">06</span>Das Video dazu</h2>
  <div class="yt-embed" data-yt="BBoizzGlDMo">
    <button type="button" class="yt-load" aria-label="Video von YouTube laden">▶ Video laden: Budget festlegen, bevor du wettest</button>
    <p class="wissen-note">Mit dem Klick lädst du das Video von YouTube (Google). Dabei werden Daten an YouTube übertragen.
    Mehr dazu in der <a href="datenschutz.html#youtube">Datenschutzerklärung</a>.</p>
  </div>
  <style>
    .yt-embed { margin-top: 16px; }
    .yt-embed .yt-load { display: block; width: 100%; aspect-ratio: 16 / 9; background: #0a1620; color: #fff; border: 1px solid var(--line); border-radius: 12px; font: inherit; font-size: 16px; cursor: pointer; }
    .yt-embed .yt-load:hover, .yt-embed .yt-load:focus-visible { border-color: var(--accent); }
    .yt-embed iframe { display: block; width: 100%; aspect-ratio: 16 / 9; border: 0; border-radius: 12px; }
  </style>
  <script>
  (function () {
    document.querySelectorAll(".yt-embed").forEach(function (box) {
      var btn = box.querySelector(".yt-load");
      if (!btn) return;
      btn.addEventListener("click", function () {
        var f = document.createElement("iframe");
        f.src = "https://www.youtube-nocookie.com/embed/" + box.getAttribute("data-yt") + "?autoplay=1&rel=0";
        f.title = "Budget festlegen, bevor du wettest: drei einfache Regeln";
        f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
        f.allowFullscreen = true;
        btn.replaceWith(f);
      });
    });
  })();
  </script>

  <h2><span class="num">07</span>Was Sportwetten Radar daraus macht</h2>
  <p>Wir vermitteln keine Wetten und geben keine Einsatzempfehlung. Wir zeigen im
  <a href="index.html#trackrecord">Trackrecord</a> alle Ergebnisse, auch die schwachen Phasen, damit du ehrlich einschätzen kannst,
  was Live-Wetten mit sich bringen. Vergangene Ergebnisse sind kein Versprechen für die Zukunft. Wetten kann Geld kosten.
  Setze nie mehr, als du bereit bist zu verlieren. Ab 18. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.</p>
""", "2026-12-01"),
    ("warnsignale-spielsucht.html",
     "Warnsignale Spielsucht: wann Sportwetten zum Problem werden — Sportwetten Radar",
     "Woran erkennst du, dass Wetten nicht mehr nur Spaß ist? Die wichtigsten Warnsignale einer Glücksspielsucht, typische Muster bei Sportwetten und wo du kostenlos und anonym Hilfe bekommst.",
     "Wissen", "Warnsignale Spielsucht",
     """
  <p>Für die meisten Menschen bleiben Sportwetten ein Hobby. Bei manchen kippt es: Das Wetten bestimmt den Tag,
  Verluste werden verheimlicht, Grenzen gelten nicht mehr. Glücksspielsucht ist eine anerkannte Erkrankung und
  keine Charakterschwäche. Diese Seite zeigt die wichtigsten Warnsignale und wo du Hilfe bekommst.
  Sie ersetzt keine Diagnose, sie soll dir helfen, ehrlich hinzuschauen.</p>

  <h2><span class="num">01</span>Wann aus Spaß ein Problem wird</h2>
  <p>Nach dem Glücksspiel-Survey 2025 zeigen in Deutschland rund 2,2 % der 18- bis 70-Jährigen eine Störung durch
  Glücksspielen, leicht, mittel oder schwer ausgeprägt. Sportwetten gehören zu den Spielformen, bei denen das vorkommt.
  Eine Sucht entsteht selten über Nacht. Meist verschiebt sich das Verhalten schrittweise, und Betroffene merken es als Letzte.
  Deshalb lohnt es sich, die Warnsignale zu kennen, bevor es ernst wird.</p>

  <h2><span class="num">02</span>Die wichtigsten Warnsignale</h2>
  <ul>
    <li><b>Wetten bestimmt deine Gedanken.</b> Du denkst auch bei der Arbeit, beim Essen oder mit der Familie an Spiele, Quoten und die nächste Wette.</li>
    <li><b>Die Einsätze werden größer.</b> Kleine Beträge reichen nicht mehr, damit es sich spannend anfühlt.</li>
    <li><b>Aufhören klappt nicht.</b> Du nimmst dir Pausen oder Grenzen vor und hältst sie nicht ein.</li>
    <li><b>Ohne Wetten bist du unruhig oder gereizt.</b> Eine Pause fühlt sich an wie Entzug.</li>
    <li><b>Wetten als Flucht.</b> Du wettest, um Stress, Ärger oder schlechte Stimmung zu vergessen.</li>
    <li><b>Verluste zurückholen.</b> Nach einem Verlust willst du es sofort wieder reinholen, oft mit höherem Einsatz.</li>
    <li><b>Verheimlichen.</b> Du verschweigst, wie oft oder wie viel du wettest, oder schönst die Zahlen vor dir selbst.</li>
    <li><b>Wichtiges leidet.</b> Beziehung, Freundschaften, Schlaf, Arbeit oder Ausbildung kommen zu kurz.</li>
    <li><b>Geldnot.</b> Du leihst dir Geld, überziehst dein Konto oder sparst an Dingen, die du eigentlich brauchst.</li>
  </ul>
  <p class="wissen-note">Je mehr dieser Punkte auf dich zutreffen, desto ernster solltest du sie nehmen. Schon einer ist ein Grund, genauer hinzuschauen.</p>

  <h2><span class="num">03</span>Typische Muster bei Sportwetten</h2>
  <p>Bei Sportwetten zeigen sich die Warnsignale oft auf eine bestimmte Art:</p>
  <ul>
    <li>Du wettest auf Ligen und Spiele, die dich ohne Wette gar nicht interessieren würden.</li>
    <li>Du schaust nachts Live-Spiele, nur weil eine Wette läuft, und setzt direkt die nächste.</li>
    <li>Du prüfst ständig Quoten und Ergebnisse, auch wenn du eigentlich etwas anderes tust.</li>
    <li>Du zahlst erneut ein, obwohl dein selbst gesetztes <a href="budget-sportwetten-festlegen.html">Budget</a> schon aufgebraucht ist.</li>
    <li>Gewinne setzt du sofort wieder ein, statt sie stehen zu lassen.</li>
    <li>Eine <a href="verlustserien.html">Verlustserie</a> fühlt sich an, als müsse jetzt „endlich mal“ etwas kommen.</li>
  </ul>

  <h2><span class="num">04</span>Was du sofort tun kannst</h2>
  <ol>
    <li><b>Pause einlegen.</b> Lösche Wett-Apps vom Handy und melde dich bei den Anbietern ab, mindestens für ein paar Wochen.</li>
    <li><b>Mit jemandem reden.</b> Eine vertraute Person oder eine Beratungsstelle hilft, ehrlich hinzuschauen. Allein ist das schwer.</li>
    <li><b>Selbsttest machen.</b> Auf <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a> gibt es einen kostenlosen
    Selbsttest und das Online-Programm „Check Out“, mit dem du dein Spielverhalten Schritt für Schritt hinterfragen kannst.</li>
    <li><b>Sperre beantragen.</b> Über das bundesweite Sperrsystem OASIS kannst du dich selbst sperren lassen.
    Eine Selbstsperre gilt mindestens drei Monate, auch für Sportwetten, und wird beim Regierungspräsidium Darmstadt beantragt, inzwischen auch online.</li>
    <li><b>Kostenlos anrufen.</b> Das Beratungstelefon des Bundesinstituts für Öffentliche Gesundheit (BIÖG, früher BZgA)
    erreichst du unter <a href="tel:08001372700">0800 1 37 27 00</a>, kostenlos und auf Wunsch anonym.</li>
  </ol>

  <h2><span class="num">05</span>Wenn du dir Sorgen um jemand anderen machst</h2>
  <p>Auch Angehörige und Freunde können sich beraten lassen, unter derselben Nummer und auf
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a>.
  Sprich die Person ruhig und ohne Vorwürfe an, und übernimm keine Schulden für sie. Bei begründetem Verdacht können
  Angehörige im Sperrsystem OASIS auch eine Fremdsperre beantragen.</p>

  <h2><span class="num">06</span>Das Video dazu</h2>
  <div class="yt-embed" data-yt="9tY3Lks6zmw">
    <button type="button" class="yt-load" aria-label="Video von YouTube laden">▶ Video laden: Wann aus Spaß ein Problem wird</button>
    <p class="wissen-note">Mit dem Klick lädst du das Video von YouTube (Google). Dabei werden Daten an YouTube übertragen.
    Mehr dazu in der <a href="datenschutz.html#youtube">Datenschutzerklärung</a>.</p>
  </div>
  <style>
    .yt-embed { margin-top: 16px; }
    .yt-embed .yt-load { display: block; width: 100%; aspect-ratio: 16 / 9; background: #0a1620; color: #fff; border: 1px solid var(--line); border-radius: 12px; font: inherit; font-size: 16px; cursor: pointer; }
    .yt-embed .yt-load:hover, .yt-embed .yt-load:focus-visible { border-color: var(--accent); }
    .yt-embed iframe { display: block; width: 100%; aspect-ratio: 16 / 9; border: 0; border-radius: 12px; }
  </style>
  <script>
  (function () {
    document.querySelectorAll(".yt-embed").forEach(function (box) {
      var btn = box.querySelector(".yt-load");
      if (!btn) return;
      btn.addEventListener("click", function () {
        var f = document.createElement("iframe");
        f.src = "https://www.youtube-nocookie.com/embed/" + box.getAttribute("data-yt") + "?autoplay=1&rel=0";
        f.title = "Wann aus Spaß ein Problem wird: Warnsignale und wo es Hilfe gibt";
        f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
        f.allowFullscreen = true;
        btn.replaceWith(f);
      });
    });
  })();
  </script>

  <h2><span class="num">07</span>Was Sportwetten Radar daraus macht</h2>
  <p>Wir vermitteln keine Wetten, nehmen kein Wettgeld an und geben keine Einsatzempfehlung. Unsere Live-Wetten sind
  eine statistische Einschätzung, keine Garantie. Wenn du merkst, dass dir das Wetten über den Kopf wächst, ist eine
  Pause wichtiger als jede Meldung von uns. Dein Abo kannst du über die Seite <a href="kuendigen.html">Verträge hier kündigen</a> beenden.
  Wetten kann Geld kosten. Ab 18. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a> · 0800 1 37 27 00.</p>
""", "2026-12-08"),
    ("break-even-quote-sportwetten.html",
     "Break-even bei Sportwetten: welche Trefferquote du brauchst — Sportwetten Radar",
     "Was bedeutet Break-even bei Sportwetten, wie rechnest du ihn aus jeder Quote aus und warum ist eine Trefferquote ohne Quote wertlos? Mit Tabelle von Quote 1,40 bis 2,00.",
     "Wissen", "Break-even bei Sportwetten",
     """
  <p>Break-even ist die Trefferquote, bei der du mit Wetten zu einer bestimmten Quote im Durchschnitt weder gewinnst
  noch verlierst. Wer seine Trefferquote kennt, aber nicht den Break-even, weiß nicht, ob die Zahl gut oder schlecht ist.</p>

  <h2><span class="num">01</span>Die Formel</h2>
  <p>Break-even = 1 ÷ Quote. Bei Quote 1,70 sind das 1 ÷ 1,70 = 58,8 %. Von 100 Wetten zu dieser Quote müssen also
  knapp 59 aufgehen, damit am Ende so viel zurückkommt, wie eingesetzt wurde. Liegt die Trefferquote darüber, bleibt
  im Durchschnitt etwas übrig, liegt sie darunter, geht Geld verloren.</p>

  <h2><span class="num">02</span>Break-even für gängige Quoten</h2>
  <table class="kv">
    <tr><th>Quote</th><td>Break-even</td><td>Treffer je 100 Wetten</td></tr>
    <tr><th>1,40</th><td>71,4 %</td><td>mind. 72</td></tr>
    <tr><th>1,50</th><td>66,7 %</td><td>mind. 67</td></tr>
    <tr><th>1,60</th><td>62,5 %</td><td>mind. 63</td></tr>
    <tr><th>1,70</th><td>58,8 %</td><td>mind. 59</td></tr>
    <tr><th>1,80</th><td>55,6 %</td><td>mind. 56</td></tr>
    <tr><th>2,00</th><td>50,0 %</td><td>mind. 50</td></tr>
  </table>
  <p class="wissen-note">Reine Rechnung, ohne Steuer oder Gebühren des Anbieters. Keine Prognose und keine Empfehlung.</p>
  <p>Je niedriger die Quote, desto höher muss die Trefferquote sein. 65 % Treffer klingen stark, reichen bei Quote 1,40
  aber nicht. Bei Quote 1,80 wären dieselben 65 % deutlich über dem Break-even.</p>

  <h2><span class="num">03</span>Wenn die Quoten unterschiedlich sind</h2>
  <p>In der Praxis hat jede Wette eine andere Quote. Dann rechnest du mit der Durchschnittsquote (Ø-Quote):
  Break-even ≈ 1 ÷ Ø-Quote. Das ist eine Näherung. Sie passt gut, solange die Quoten nicht weit auseinanderliegen
  und der Einsatz je Wette gleich ist. Bei stark schwankenden Quoten zählt am Ende, welche Wetten gewonnen haben:
  Treffer zu hohen Quoten bringen mehr zurück als Treffer zu niedrigen.</p>

  <h2><span class="num">04</span>Steuer und Marge verschieben die Schwelle</h2>
  <p>In Deutschland wird auf Sportwetten eine Wettsteuer von 5,3 % erhoben. Gibt der Anbieter sie an dich weiter,
  sinkt die tatsächliche Auszahlung, und der Break-even steigt. Dazu kommt die Marge des Anbieters, die schon in der
  Quote steckt: Die Wahrscheinlichkeiten aller Ausgänge ergeben zusammen mehr als 100 %. Mehr dazu unter
  <a href="erwartungswert-sportwetten.html">Erwartungswert bei Sportwetten</a>.</p>

  <h2><span class="num">05</span>Warum wenige Wetten wenig sagen</h2>
  <p>Ob jemand dauerhaft über dem Break-even liegt, zeigt sich erst über viele Wetten. Bei 50 Wetten kann die
  Trefferquote allein durch Zufall um mehrere Prozentpunkte nach oben oder unten abweichen. Eine kurze Glückssträhne
  beweist deshalb genauso wenig wie eine <a href="verlustserien.html">Verlustserie</a>.</p>
  <ul>
    <li>Prüfe immer beides: Trefferquote und Quote. Eine Zahl allein sagt nichts.</li>
    <li>Zähle alle Wetten, auch die verlorenen. Fehlende Verlierer schönen jede Statistik.</li>
    <li>Misstraue Angeboten, die nur Treffer zeigen oder „sichere“ Tipps versprechen. Woran du seriöse Angebote erkennst,
    steht unter <a href="seriose-tippgeber-erkennen.html">Seriöse Tippgeber erkennen</a>.</li>
  </ul>

  <h2><span class="num">06</span>Was Sportwetten Radar daraus macht</h2>
  <p>Im <a href="index.html#trackrecord">Trackrecord</a> stehen Trefferquote, Ø-Quote und der daraus berechnete Break-even
  nebeneinander, auch in schwachen Phasen. So siehst du selbst, wie weit die Trefferquote über oder unter der Schwelle liegt.
  Wir vermitteln keine Wetten und geben keine Einsatzempfehlung. Wetten kann Geld kosten. Setze nie mehr, als du bereit bist zu verlieren.
  Ab 18. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a> · 0800 1 37 27 00.</p>
""", "2026-12-15"),
    ("expected-goals-xg-erklaert.html",
     "Expected Goals (xG) erklärt: was der Wert über ein Spiel sagt — Sportwetten Radar",
     "Was Expected Goals (xG) messen, wie ein xG-Wert entsteht, warum ein Elfmeter rund 0,76 bis 0,79 xG hat und wo die Grenzen von xG für Live-Wetten liegen. Mit Rechenbeispiel.",
     "Wissen", "Expected Goals (xG) erklärt",
     """
  <p>Expected Goals, kurz xG, bewerten die Qualität einer Torchance. Jeder Schuss bekommt einen Wert zwischen 0 und 1:
  die Wahrscheinlichkeit, dass ein Schuss aus genau dieser Lage ein Tor wird. Addiert man alle Schüsse eines Teams,
  erhält man seinen xG-Wert für das Spiel.</p>

  <h2><span class="num">01</span>Wie ein xG-Wert entsteht</h2>
  <p>Ein xG-Modell vergleicht jeden Schuss mit sehr vielen ähnlichen Schüssen aus der Vergangenheit. Wichtig sind vor allem
  Entfernung und Winkel zum Tor, das Körperteil (Fuß oder Kopf), die Art der Vorlage und ob Gegenspieler oder der Torwart
  im Weg stehen. Ein Schuss aus 30 Metern liegt meist weit unter 0,1 xG, eine freie Chance aus fünf Metern deutlich höher.</p>
  <p>Elfmeter bekommen einen festen Wert, weil sie sich kaum unterscheiden. Je nach Datenanbieter liegt er bei rund
  0,76 bis 0,79 xG, also bei der Quote, mit der Elfmeter historisch verwandelt werden.</p>

  <h2><span class="num">02</span>Rechenbeispiel: vier Chancen, 0,60 xG</h2>
  <table class="kv">
    <tr><th>Chance</th><td>xG</td></tr>
    <tr><th>Freie Chance im Strafraum</th><td>0,35</td></tr>
    <tr><th>Kopfball nach Flanke</th><td>0,12</td></tr>
    <tr><th>Schuss aus 16 Metern</th><td>0,08</td></tr>
    <tr><th>Weitschuss</th><td>0,05</td></tr>
    <tr><th>Summe</th><td>0,60</td></tr>
  </table>
  <p class="wissen-note">Rechenbeispiel mit erfundenen Werten, keine Daten eines echten Spiels. Echte Modelle weichen je nach Anbieter ab.</p>
  <p>0,60 xG heißt nicht „60 % Chance auf ein Tor“. Rechnet man die vier Schüsse als unabhängig, ist die Chance auf
  mindestens ein Tor 1 − (0,65 × 0,88 × 0,92 × 0,95) ≈ 50 %. Der xG-Wert ist die durchschnittliche Zahl an Toren,
  die solche Chancen bringen, keine Wahrscheinlichkeit für das ganze Spiel.</p>

  <h2><span class="num">03</span>Warum xG und Ergebnis oft auseinanderliegen</h2>
  <p>Ein Team kann mit 2,1 xG 0:1 verlieren, wenn es seine Chancen vergibt und der Gegner mit einem Weitschuss trifft. In einem
  einzelnen Spiel ist das normal, denn Tore sind seltene Ereignisse. Über viele Spiele gleicht sich das stärker aus:
  Teams, die dauerhaft mehr xG erspielen, schießen meist auch mehr Tore. Wer nur auf ein Spiel schaut, sieht vor allem Zufall.</p>

  <h2><span class="num">04</span>Was xG für Live-Wetten bedeutet und was nicht</h2>
  <ul>
    <li>xG beschreibt, was passiert ist, nicht was passieren wird. Ein hoher xG-Wert zur Halbzeit ist kein Versprechen auf Tore in der zweiten Hälfte.</li>
    <li>Der Spielstand verändert das Spiel. Ein Team in Führung zieht sich oft zurück, damit sinken seine Chancen und die des Gegners steigen.</li>
    <li>Die Quote kennt die Spieldaten meist auch. Ein auffälliger xG-Wert ist oft schon eingepreist.</li>
    <li>Live-xG-Werte unterscheiden sich je nach Anbieter. Zwei Seiten können für dasselbe Spiel verschiedene Werte zeigen.</li>
  </ul>

  <h2><span class="num">05</span>Das Video dazu</h2>
  <div class="yt-embed" data-yt="oyK7495Z0B4">
    <button type="button" class="yt-load" aria-label="Video von YouTube laden">▶ Video laden: Expected Goals im Check</button>
    <p class="wissen-note">Video von Bohndesliga (nicht von uns). Mit dem Klick lädst du das Video von YouTube (Google). Dabei werden Daten an YouTube übertragen.
    Mehr dazu in der <a href="datenschutz.html#youtube">Datenschutzerklärung</a>.</p>
  </div>
  <style>
    .yt-embed { margin-top: 16px; }
    .yt-embed .yt-load { display: block; width: 100%; aspect-ratio: 16 / 9; background: #0a1620; color: #fff; border: 1px solid var(--line); border-radius: 12px; font: inherit; font-size: 16px; cursor: pointer; }
    .yt-embed .yt-load:hover, .yt-embed .yt-load:focus-visible { border-color: var(--accent); }
    .yt-embed iframe { display: block; width: 100%; aspect-ratio: 16 / 9; border: 0; border-radius: 12px; }
  </style>
  <script>
  (function () {
    document.querySelectorAll(".yt-embed").forEach(function (box) {
      var btn = box.querySelector(".yt-load");
      if (!btn) return;
      btn.addEventListener("click", function () {
        var f = document.createElement("iframe");
        f.src = "https://www.youtube-nocookie.com/embed/" + box.getAttribute("data-yt") + "?autoplay=1&rel=0";
        f.title = "Expected Goals im Check: Wie funktionieren die Modelle?";
        f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
        f.allowFullscreen = true;
        btn.replaceWith(f);
      });
    });
  })();
  </script>

  <h2><span class="num">06</span>Was Sportwetten Radar daraus macht</h2>
  <p>Unsere Live-Wetten beruhen auf einer eigenen statistischen Einschätzung laufender Spiele, nicht auf einer einzelnen Kennzahl.
  Ob eine Einschätzung über längere Zeit trägt, zeigt der <a href="index.html#trackrecord">Trackrecord</a> mit Trefferquote,
  Ø-Quote und <a href="break-even-quote-sportwetten.html">Break-even</a>, auch in schwachen Phasen.
  Wir vermitteln keine Wetten und geben keine Einsatzempfehlung. Wetten kann Geld kosten. Ab 18. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a> · 0800 1 37 27 00.</p>
""", "2026-12-21"),
    ("wie-entstehen-wettquoten.html",
     "Wie entstehen Wettquoten? Wahrscheinlichkeit, Marge und Live-Bewegung — Sportwetten Radar",
     "Wie Wettquoten entstehen: aus einer geschätzten Wahrscheinlichkeit, plus Marge des Anbieters. Mit Rechenbeispiel zur fairen Quote und warum sich Quoten live bewegen.",
     "Wissen", "Wie entstehen Wettquoten?",
     """
  <p>Eine Quote ist ein Preis. Dahinter steht eine geschätzte Wahrscheinlichkeit für ein Ereignis, auf die der
  Anbieter einen Aufschlag legt, die Marge. Wer beides auseinanderhalten kann, versteht, was eine Quote wirklich sagt
  und was nicht.</p>

  <h2><span class="num">01</span>Von der Wahrscheinlichkeit zur Quote</h2>
  <p>Ohne Aufschlag gilt: Quote = 1 ÷ Wahrscheinlichkeit. Ein Ereignis mit 50 % Chance hätte die faire Quote 2,00,
  eines mit 60 % die Quote 1,67. Umgekehrt steckt in jeder Quote eine Wahrscheinlichkeit: 1 ÷ Quote. Bei 1,80 sind das
  55,6 %. Die geschätzte Chance kommt aus Modellen mit Spieldaten, Aufstellungen und Erfahrungswerten.</p>

  <h2><span class="num">02</span>Die Marge: warum die Summe über 100 % liegt</h2>
  <p>Rechnet man alle Ausgänge eines Markts in Wahrscheinlichkeiten um, kommt mehr als 100 % heraus.
  Der Überschuss ist die Marge, an der der Anbieter verdient, egal welcher Ausgang eintritt.</p>
  <table class="kv">
    <tr><th>Über/Unter 2,5 Tore</th><td>Quote</td><td>1 ÷ Quote</td><td>Faire Quote</td></tr>
    <tr><th>Über 2,5</th><td>1,80</td><td>55,6 %</td><td>1,90</td></tr>
    <tr><th>Unter 2,5</th><td>2,00</td><td>50,0 %</td><td>2,11</td></tr>
    <tr><th>Summe</th><td></td><td>105,6 %</td><td>100 %</td></tr>
  </table>
  <p class="wissen-note">Rechenbeispiel mit erfundenen Quoten, keine Quoten eines echten Anbieters.</p>
  <p>Die Marge liegt hier bei 5,6 Prozentpunkten. Um die faire Quote zu schätzen, teilt man jede Wahrscheinlichkeit durch
  die Summe: 55,6 ÷ 105,6 ≈ 52,6 %, also faire Quote ≈ 1,90. Das ist eine einfache Näherung. Anbieter verteilen ihre Marge
  nicht immer gleichmäßig auf alle Ausgänge.</p>

  <h2><span class="num">03</span>Warum sich Quoten bewegen</h2>
  <ul>
    <li>Neue Informationen: Aufstellungen, Verletzungen, Wetter. Die geschätzte Wahrscheinlichkeit ändert sich, die Quote folgt.</li>
    <li>Geldfluss: Setzen viele auf einen Ausgang, senken Anbieter dessen Quote, um ihr Risiko zu verteilen.</li>
    <li>Live: Jede Spielminute ändert die Rechnung. Bei „Über 1,5 Tore“ steigt die Quote ohne Tor mit jeder Minute, weil die Restzeit schrumpft. Ein Tor, eine Rote Karte oder ein Elfmeter verschieben sie sofort.</li>
  </ul>
  <p>Wie die Restzeit die Live-Quote bestimmt, steht ausführlicher unter <a href="ueber-1-5-tore.html">Über 1,5 Tore</a>.</p>

  <h2><span class="num">04</span>Was die Quote nicht sagt</h2>
  <p>Eine niedrige Quote heißt nicht „sicher“, eine hohe nicht „lohnend“. Entscheidend ist, ob die eigene Einschätzung der
  Wahrscheinlichkeit über der liegt, die in der Quote steckt, und ob das über viele Wetten trägt. Wie man das nachrechnet,
  zeigen <a href="erwartungswert-sportwetten.html">Erwartungswert</a> und <a href="break-even-quote-sportwetten.html">Break-even</a>.
  In Deutschland kommt die Wettsteuer von 5,3 % hinzu. Gibt ein Anbieter sie weiter, sinkt die Auszahlung zusätzlich.</p>

  <h2><span class="num">05</span>Was Sportwetten Radar daraus macht</h2>
  <p>Zu jeder Live-Wette nennen wir die Quote zum Zeitpunkt der Meldung. Im <a href="index.html#trackrecord">Trackrecord</a>
  stehen Trefferquote, Ø-Quote und Break-even nebeneinander, damit jeder selbst prüfen kann, ob die Treffer zur Quote passen.
  Wir vermitteln keine Wetten und geben keine Einsatzempfehlung. Wetten kann Geld kosten. Ab 18. Hilfe bei Spielproblemen:
  <a href="https://www.check-dein-spiel.de" target="_blank" rel="noopener">check-dein-spiel.de</a> · 0800 1 37 27 00.</p>
""", "2026-12-28"),
]


# Wissen-Übersicht: max. 6 Kategorien (Footer + Menü zeigen nur diese). Neue Wissensseiten NUR hier einsortieren,
# nie als neuen Footer-Eintrag. Reihenfolge je Kategorie = Reihenfolge auf der Seite.
WISSEN_KAT = [
    ("quoten", "Quoten & Rendite", "Wie du eine Quote liest und wie Rendite und Trefferquote zusammenhängen.",
     ["quote-1-70-bedeutung.html", "rendite-erklaert.html", "einzelwette-oder-kombiwette.html", "erwartungswert-sportwetten.html", "break-even-quote-sportwetten.html", "wie-entstehen-wettquoten.html"]),
    ("live", "Live-Wetten verstehen", "Wie Live-Wetten und Über/Unter funktionieren und was Spieldaten verraten.",
     ["live-wetten-ueber-unter.html", "ueber-1-5-tore.html", "tore-zweite-halbzeit.html", "lohnen-sich-live-wetten.html", "live-wetten-analyse.html", "expected-goals-xg-erklaert.html"]),
    ("risiko", "Risiko & Verantwortung", "Verlustserien, Einsatz und der verantwortungsvolle Umgang mit Sportwetten.",
     ["verlustserien.html", "budget-sportwetten-festlegen.html", "warnsignale-spielsucht.html"]),
    ("serioes", "Seriosität & Telegram", "Woran du seriöse Angebote erkennst und wie Wett-Analysen auf Telegram funktionieren.",
     ["seriose-tippgeber-erkennen.html", "sportwetten-telegram.html"]),
    ("ergebnisse", "Monatsberichte", "Alle Ergebnisse, auch die schwachen, dauerhaft einsehbar.",
     ["monatsberichte.html"]),
]


def wissen_hub():
    info = {e[0]: (e[4], e[2]) for e in WISSEN}
    info["monatsberichte.html"] = ("Alle Monatsberichte", "Live-Wetten und Money Race mit Trefferquote, Ø-Quote und Verlustserien, Einzelspiele mit Trefferquote.")
    teile = ["\n  <p>Alle Erklärseiten von Sportwetten Radar, nach Themen sortiert. Neue Seiten kommen in die passende Kategorie.</p>\n"]
    for i, (kid, name, kdesc, pages) in enumerate(WISSEN_KAT, 1):
        items = "\n".join(f'    <li><a href="{p}">{info[p][0]}</a><br><span class="wissen-note">{info[p][1]}</span></li>' for p in pages)
        teile.append(f'  <h2 id="{kid}"><span class="num">{i:02d}</span>{name.replace("&", "&amp;")}</h2>\n  <p>{kdesc}</p>\n  <ul>\n{items}\n  </ul>\n')
    t = "Wissen: Sportwetten verständlich erklärt — Sportwetten Radar"
    d = "Erklärseiten zu Quoten, Rendite, Live-Wetten, Verlustserien und seriösen Anbietern. Alle Themen von Sportwetten Radar auf einen Blick."
    return page("wissen.html", t, d, "Wissen", "Wissen", "".join(teile), article_ld(t, d, "wissen.html", WISSEN_DATUM_HUB)), WISSEN_DATUM_HUB


WISSEN_DATUM_HUB = "2026-12-28"


def wissen_pages(today):
    out = []
    for e in WISSEN:
        path, title, desc, eb, h1, inner = e[:6]
        datum = e[6] if len(e) > 6 else WISSEN_DATUM
        out.append((page(path, title, desc, eb, h1, inner, article_ld(title, desc, path, datum)), datum))
    return out


def sitemap(extra):
    sm = os.path.join(REPO, "sitemap.xml")
    s = open(sm, encoding="utf-8").read()
    for path, date in extra:
        loc = BASE + path
        line = f"  <url><loc>{loc}</loc><lastmod>{date or '2026-10-20'}</lastmod></url>\n"
        if loc + "<" in s:
            s = re.sub(r"  <url><loc>" + re.escape(loc) + r"</loc>.*?</url>\n", line, s)
        else:
            s = s.replace("</urlset>", line + "</urlset>")
    open(sm, "w", encoding="utf-8").write(s)


def menu_neu():
    """Trägt die neueste Erklärseite (jüngstes Datum, bei Gleichstand die letzte) in menu.js ein.
    Nur das Menü-Dropdown zeigt den Eintrag „Neu“, Footer und Startseite bleiben unberührt."""
    neu = None
    for e in WISSEN:
        d = e[6] if len(e) > 6 else WISSEN_DATUM
        if neu is None or d >= neu[0]:
            neu = (d, e[0], e[4])
    mj = os.path.join(REPO, "menu.js")
    s = open(mj, encoding="utf-8").read()
    blk = "/*NEU-START*/ var NEU_SEITE = " + json.dumps({"href": neu[1], "text": neu[2]}, ensure_ascii=False) + "; /*NEU-ENDE*/"
    s2 = re.sub(r"/\*NEU-START\*/.*?/\*NEU-ENDE\*/", lambda m: blk, s, flags=re.S)
    if s2 != s:
        open(mj, "w", encoding="utf-8").write(s2)


if __name__ == "__main__":
    today = datetime.date.today().isoformat()
    months = load_months()
    made = month_pages(months) + wissen_pages(today) + [wissen_hub()]
    sitemap(made)
    menu_neu()
    print("\n".join(p for p, _ in made))
