#!/usr/bin/env python3
"""Entwurf: Instagram-Vorlagen im Design 'Nachtstadion' (Stand 06.12.2026, siehe claude/design-system-0612.md).
Rendert HTML -> PNG mit Chrome (playwright). Alle Inhalte hier sind BEISPIELE."""
import os, sys, html
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = "/home/claude/sportwetten-radar.net/assets"
BG = os.path.join(ROOT, "marke", "stadion")
OUT = os.path.join(ROOT, "marke", "vorlagen-entwurf")
TESTHW = ""  # 14.12.2026 (Daniel/Code 3): Testphasen-Hinweis entfällt überall
RECHT = "18+ · Statistische Einschätzung, keine Gewinngarantie"

CSS = f"""
@font-face{{font-family:Inter;font-weight:400;src:url(file://{HOME}/fonts/inter-latin-400-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:500;src:url(file://{HOME}/fonts/inter-latin-500-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:600;src:url(file://{HOME}/fonts/inter-latin-600-normal.woff2)}}
@font-face{{font-family:Mono;font-weight:500;src:url(file://{HOME}/fonts/ibm-plex-mono-latin-500-normal.woff2)}}
@font-face{{font-family:Mono;font-weight:400;src:url(file://{HOME}/fonts/ibm-plex-mono-latin-400-normal.woff2)}}
@font-face{{font-family:Baloo;font-weight:800;src:url(file://{HOME}/fonts/baloo-2-latin-800-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;background:#07121a;color:#eaf3f8;font-family:Inter;position:relative;overflow:hidden}}
.bg{{position:absolute;inset:0;background-size:cover;background-position:center}}
.scrim{{position:absolute;inset:0}}
.in{{position:absolute;inset:0;padding:72px 84px;display:flex;flex-direction:column}}
.logo{{display:flex;align-items:center;gap:18px;font-family:Baloo;font-weight:800;font-size:40px;color:#fff}}
.logo img{{width:68px;height:68px;border-radius:16px}} .logo b{{color:#2ee6a6;font-weight:800}}
.stamp{{margin-left:auto;font-family:Mono;font-weight:500;font-size:22px;letter-spacing:.16em;color:#2ee6a6;border:1px solid #2ee6a6;border-radius:99px;padding:9px 20px;background:rgba(7,18,26,.9)}}
.lab{{font-family:Mono;font-weight:500;font-size:26px;letter-spacing:.2em;color:#2ee6a6;text-transform:uppercase}}
h1{{text-wrap:balance;font-weight:600;letter-spacing:-.04em;line-height:1.02;color:#eaf3f8}}
.g{{background:linear-gradient(90deg,#2ee6a6,#4fc3f7);-webkit-background-clip:text;background-clip:text;color:transparent}}
.tile{{background:rgba(12,30,44,.95);border:1px solid rgba(150,185,208,.14);border-radius:16px}}
.foot{{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font-family:Mono;font-size:20px;color:#8aa2b2}}
.foot .r{{max-width:660px;line-height:1.4}}
.note{{font-size:25px;line-height:1.4;color:#bccdd8}}
.dot{{display:inline-flex;width:56px;height:56px;border-radius:50%;align-items:center;justify-content:center;font-weight:600;font-size:32px;flex:none}}
.dot.w{{background:#2ee6a6;color:#07121a}} .dot.l{{background:#1b2f40;color:#bccdd8;border:2px solid #3a5268}}
"""

# Layout-Regel (Daniel 01.01.2027): Der Inhalt (alles zwischen Logo-Zeile und Fußzeile) steht vertikal mittig im freien Bereich.
# Ist die Seite voll, bleibt es wie es ist (kein Verschieben nach oben/unten über den Rand). Ausnahme: <div class="in" data-no-center>.
ZENTRIEREN_JS = """<script>(function(){function run(){var inn=document.querySelector('.in');if(!inn||inn.hasAttribute('data-no-center'))return;
var ch=[].slice.call(inn.children).filter(function(e){return getComputedStyle(e).position!=='absolute'&&e.offsetHeight>0});
var hi=-1;ch.forEach(function(e,i){if(hi<0&&e.querySelector('.logo'))hi=i});if(hi<0||ch.length<hi+3)return;
var head=ch[hi],foot=ch[ch.length-1],mid=ch.slice(hi+1,ch.length-1).filter(function(e){return e.offsetHeight>8});if(!mid.length)return;
var a=head.getBoundingClientRect().bottom,z=foot.getBoundingClientRect().top,t0=mid[0].getBoundingClientRect().top,t1=mid[mid.length-1].getBoundingClientRect().bottom;
var dy=Math.round((a+z)/2-(t0+t1)/2);if(dy>4){mid.forEach(function(e){e.style.transform='translateY('+dy+'px)'})}}
(document.fonts&&document.fonts.ready?document.fonts.ready:Promise.resolve()).then(function(){setTimeout(run,60)})})();</script>"""

def page(w, h, bg, inner, scrim):
    b = f'<div class="bg" style="background-image:url(file://{BG}/{bg})"></div>' if bg else ""
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}body{{height:{h}px}}</style></head><body>{b}'
            f'<div class="scrim" style="background:{scrim}"></div><div class="in">{inner}</div>{ZENTRIEREN_JS}</body></html>')

LOGO = f'<div class="logo"><img src="file://{HOME}/logo-icon.png"><span>Sportwetten <b>Radar</b></span></div>'
def head(stamp=True): return f'<div style="display:flex;align-items:center">{LOGO}' + ('<div class="stamp">BEISPIEL</div>' if stamp else '') + '</div>'
def foot(extra=""): return f'<div class="foot"><div class="r">{RECHT}{extra}</div><div>@sportwetten_radar</div></div>'

SC_FEED = "linear-gradient(180deg,rgba(5,13,19,.86) 0%,rgba(5,13,19,.62) 30%,rgba(5,13,19,.30) 62%,rgba(5,13,19,.86) 100%)"
SC_STORY = "linear-gradient(180deg,rgba(5,13,19,.92) 0%,rgba(5,13,19,.88) 22%,rgba(5,13,19,.80) 42%,rgba(5,13,19,.40) 64%,rgba(5,13,19,.92) 100%)"

# ---------- 1 Ergebnis-Post ----------
def ergebnis():
    rows = [("FC Beispielstadt – SV Musterburg","Ü 1,5","1,80",1),("Muster United – Probe Rovers","Ü 0,5","1,82",0),
            ("Demo City – Testdorf 04","Ü 2,5","1,60",1),("Platzhalter SC – Beispiel Athletic","Ü 1,5","1,78",0),
            ("Vorlage Town – Entwurf FC","Ü 0,5","1,88",1),("Probe Rovers II – Muster Sporting","Ü 1,5","1,81",0)]
    r = ""
    for i,(s,m,q,w) in enumerate(rows):
        r += (f'<div class="tile" style="display:flex;align-items:center;gap:18px;padding:0 22px;height:92px;margin-top:12px">'
              f'<span style="font-family:Mono;font-size:24px;color:#8aa2b2;width:34px">{i+1}</span>'
              f'<span style="flex:1;font-size:30px;font-weight:500;letter-spacing:-.01em">{s}</span>'
              f'<span style="font-family:Mono;font-size:26px;color:#bccdd8;width:84px">{m}</span>'
              f'<span style="font-size:34px;font-weight:600;width:84px;text-align:right">{q}</span>'
              f'<span class="dot {"w" if w else "l"}">{"✓" if w else "✕"}</span></div>')
    inner = (head() + '<div class="lab" style="margin-top:56px">01 · Ergebnisse</div>'
        '<h1 style="font-size:92px;margin-top:14px">Die Auswertung <span class="g">des Tages.</span></h1>'
        f'<div style="margin-top:22px">{r}</div>'
        '<div class="note" style="margin-top:20px">Alle Einträge, nichts aussortiert. ✓ gewonnen · ✕ verloren</div>'
        + foot(''))
    return page(1080,1350,"1-stadion_feed-1080x1350.jpg",inner,SC_FEED)

# ---------- 2 Monatsbericht (ohne Zahlen, Punkte je Eintrag) ----------
def monat():
    import random; random.seed(7)
    def grid(n, ok):
        d = "".join(f'<span class="dot {"w" if random.random()<ok else "l"}" style="width:46px;height:46px;font-size:26px">{""}</span>' for _ in range(n))
        return f'<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:20px">{d}</div>'
    t1 = f'<div class="tile" style="padding:30px 36px;margin-top:34px"><div class="lab" style="font-size:22px;color:#8aa2b2">Live-Wetten · ein Punkt je Eintrag</div>{grid(60,.6)}</div>'
    t2 = f'<div class="tile" style="padding:30px 36px;margin-top:20px"><div class="lab" style="font-size:22px;color:#8aa2b2">Einzelspiele · ein Punkt je Eintrag</div>{grid(24,.55)}</div>'
    leg = ('<div class="note" style="margin-top:20px;display:flex;gap:30px;align-items:center">'
           '<span style="display:flex;gap:10px;align-items:center"><span class="dot w" style="width:30px;height:30px"></span>gewonnen</span>'
           '<span style="display:flex;gap:10px;align-items:center"><span class="dot l" style="width:30px;height:30px"></span>verloren</span></div>')
    inner = (head() + '<div class="lab" style="margin-top:56px">02 · Monatsbericht</div>'
        '<h1 style="font-size:92px;margin-top:14px">Der Monat <span class="g">im Überblick.</span></h1>'
        + t1 + t2 + leg +
        '<div class="note" style="margin-top:22px">Alle Auswertungen im Ergebnis-Kanal. Nichts nachträglich geändert. Kleine Stichprobe. Link in der Bio.</div>'
        + foot())
    return page(1080,1350,"5-totale_feed-1080x1350.jpg",inner,SC_FEED)

# ---------- 3 Wissens-Karussell ----------
def kar_cover():
    inner = (head() + '<div style="margin-top:auto"><div class="lab">03 · Wissen</div>'
        '<h1 style="font-size:118px;margin-top:16px">Was sagt eine <span class="g">Quote</span> wirklich?</h1>'
        '<div class="note" style="font-size:32px;margin-top:26px">In drei Schritten erklärt. Wischen →</div></div>' + '<div style="height:70px"></div>' + foot())
    sc = "linear-gradient(180deg,rgba(5,13,19,.55) 0%,rgba(5,13,19,.35) 30%,rgba(5,13,19,.88) 62%,rgba(5,13,19,.96) 100%)"
    return page(1080,1350,"2-daten_feed-1080x1350.jpg",inner,sc)

def kar_inhalt():
    steps = [("1","Quote lesen","Quote 1,60 heißt: Für 1 gesetzten Betrag kommen im Gewinnfall 1,60 zurück."),
             ("2","In Chance umrechnen","1 ÷ 1,60 = 0,625. Der Markt rechnet mit etwa 62,5 %."),
             ("3","Gewinnschwelle kennen","Erst wenn die echte Trefferquote darüber liegt, lohnt es sich auf Dauer.")]
    s = ""
    for n,t,x in steps:
        col = "#ef6a5c" if n=="3" else "#2ee6a6"
        s += (f'<div class="tile" style="padding:30px 34px;margin-top:20px;display:flex;gap:28px;align-items:flex-start">'
              f'<div style="font-family:Mono;font-size:44px;color:{col};width:50px">{n}</div><div>'
              f'<div style="font-size:38px;font-weight:600;letter-spacing:-.02em">{t}</div>'
              f'<div class="note" style="font-size:29px;margin-top:8px">{x}</div></div></div>')
    big = ('<div class="tile" style="padding:26px 34px;margin-top:20px;border-color:rgba(239,106,92,.5)">'
           '<div class="lab" style="font-size:22px;color:#ef6a5c">Gewinnschwelle bei Quote 1,60</div>'
           '<div style="font-size:84px;font-weight:600;letter-spacing:-.04em;margin-top:6px;color:#eaf3f8">62,5 %</div></div>')
    inner = (head() + '<div class="lab" style="margin-top:50px">03 · Wissen · 2/3</div>'
        '<h1 style="font-size:78px;margin-top:12px">Quote in <span class="g">Chance</span> umrechnen</h1>' + s + big + '<div style="height:24px"></div>' + foot())
    return page(1080,1350,"2-daten_feed-1080x1350.jpg",inner,"linear-gradient(180deg,rgba(5,13,19,.88) 0%,rgba(5,13,19,.62) 50%,rgba(5,13,19,.9) 100%)")

def kar_schluss():
    inner = (head() + '<div style="margin-top:auto;margin-bottom:auto"><div class="lab">03 · Wissen · 3/3</div>'
        '<h1 style="font-size:100px;margin-top:16px">Rechnen statt <span class="g">raten.</span></h1>'
        '<div class="tile" style="padding:30px 36px;margin-top:40px"><div class="note" style="font-size:31px">Alle Auswertungen öffentlich im Ergebnis-Kanal. Gewinne und Verluste, nichts gelöscht. Link in der Bio.</div></div></div>' + foot())
    return page(1080,1350,"1-stadion_feed-1080x1350.jpg",inner,SC_FEED)

# ---------- 4 Story ----------
def story():
    inner = ('<div style="height:190px"></div>' + head() + '<div class="lab" style="margin-top:120px">Heute im Feed</div>'
        '<h1 style="font-size:104px;margin-top:16px">Die Auswertung <span class="g">ist da.</span></h1>'
        '<div class="tile" style="padding:30px 36px;margin-top:44px"><div class="lab" style="font-size:24px">19:30 Uhr</div>'
        '<div style="font-size:42px;font-weight:600;letter-spacing:-.02em;margin-top:8px">Du hast gewonnen. Aber war es gut?</div></div>'
        '<div style="margin-top:auto;height:300px;display:flex;align-items:flex-end">' + '<div style="width:100%">' + foot() + '</div></div>')
    return page(1080,1920,"3-meldung_story-1080x1920.jpg",inner,SC_STORY)

# ---------- 5 Reel-Cover (Titel im 4:5-Mittelfenster) ----------
def reel():
    inner = ('<div style="height:330px"></div><div class="lab">Serie · Quoten verstehen</div>'
        '<h1 style="font-size:132px;margin-top:20px">Quote in <span class="g">Chance</span> umrechnen</h1>'
        '<div class="stamp" style="margin:36px 0 0 0;align-self:flex-start">BEISPIEL</div>'
        '<div style="margin-top:auto;height:330px;display:flex;align-items:flex-end;width:100%"><div style="width:100%">' + foot() + '</div></div>')
    return page(1080,1920,"2-daten_story-1080x1920.jpg",inner,SC_STORY)


# ---------- Story-Teaser "Heute im Feed" (produktiv, Titel aus dem 19:30-Beitrag) ----------
def story_teaser(titel, bg, uhr="19:30"):
    t = html.escape(titel); teile = t.rsplit(" ", 1)
    if len(teile) == 2:
        letzt = teile[1]; kern = letzt.rstrip("?.!:"); rest = letzt[len(kern):]
        t = f'{teile[0]} <span class="g">{kern}</span>{rest}'
    inner = ('<div style="height:190px"></div>' + head(False) + f'<div class="lab" style="margin-top:120px">Heute im Feed · {uhr} Uhr</div>'
        f'<h1 style="font-size:100px;margin-top:18px">{t}</h1>'
        '<div class="note" style="margin-top:34px;font-size:30px">Jetzt auf Instagram.</div>'
        '<div style="margin-top:auto;height:300px;display:flex;align-items:flex-end"><div style="width:100%">' + foot() + '</div></div>')
    return page(1080,1920,bg,inner,SC_STORY)

def render_teaser(items, outdir):
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for name, titel, bg in items:
            pg = b.new_page(viewport={"width":1080,"height":1920})
            f = os.path.join(outdir, name+".html"); open(f,"w",encoding="utf-8").write(story_teaser(titel,bg))
            pg.goto("file://"+f); pg.wait_for_timeout(400)
            ub = pg.evaluate("document.querySelector('h1').getBoundingClientRect().bottom")
            if ub > 1500: print("WARNUNG", name, ub)
            pg.screenshot(path=os.path.join(outdir,name+".png")); pg.close(); os.remove(f)
        b.close()

JOBS = {"01_ergebnis-post_feed":(ergebnis,1350),"02_monatsbericht_feed":(monat,1350),
        "03a_wissen_cover":(kar_cover,1350),"03b_wissen_inhalt":(kar_inhalt,1350),"03c_wissen_schluss":(kar_schluss,1350),
        "04_story_teaser":(story,1920),"05_reel-cover":(reel,1920)}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for name,(fn,h) in JOBS.items():
            pg = b.new_page(viewport={"width":1080,"height":h})
            f = os.path.join(OUT, name+".html"); open(f,"w",encoding="utf-8").write(fn())
            pg.goto("file://"+f); pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(OUT,name+".png")); pg.close(); os.remove(f)
        b.close()
    print("ok")
