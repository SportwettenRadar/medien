#!/usr/bin/env python3
"""Erklärvideos 16:9 für YouTube (Sportwetten Radar).

Aufruf: python3 erklaervideo.py --spec videos/<name>.json --homepage <pfad homepage-repo> --out <ziel.mp4>
Spec: {"titel": ..., "folien": [{"typ": "titel|text|liste|ende", "dauer": s, ...}]}
Erzeugt Folien als PNG (Playwright, Schriften der Homepage), setzt sie mit Überblendung
und einer Fortschrittsleiste zu einem MP4 (1920x1080, 30 fps, ohne Ton) zusammen.
Zusätzlich: Vorschaubild 1280x720 (<out>_thumb.png).
Mit --hoch: 1080x1920 (YouTube Short), kürzere Folien, Abschluss mit Hinweis auf das ganze Video.
"""
import argparse, json, os, subprocess, tempfile, html

W, H = 1920, 1080
FADE = 0.5

CSS = """
@font-face{font-family:B;font-weight:700;src:url('FONTS/baloo-2-latin-700-normal.woff2')}
@font-face{font-family:B;font-weight:800;src:url('FONTS/baloo-2-latin-800-normal.woff2')}
@font-face{font-family:I;font-weight:400;src:url('FONTS/inter-latin-400-normal.woff2')}
@font-face{font-family:I;font-weight:600;src:url('FONTS/inter-latin-600-normal.woff2')}
@font-face{font-family:M;font-weight:400;src:url('FONTS/ibm-plex-mono-latin-400-normal.woff2')}
@font-face{font-family:M;font-weight:500;src:url('FONTS/ibm-plex-mono-latin-500-normal.woff2')}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:WPXpx;height:HPXpx;background:#0a131d;color:#eef3f8;overflow:hidden}
body{position:relative;font-family:I;
 background:radial-gradient(1100px 700px at 85% 10%,rgba(46,219,153,.10),transparent 60%),
            radial-gradient(900px 600px at 0% 100%,rgba(77,163,255,.08),transparent 60%),#0a131d}
.top{position:absolute;left:120px;top:80px;display:flex;align-items:center;gap:20px}
.top img{width:64px;height:64px;border-radius:14px}
.top span{font-family:B;font-weight:700;font-size:36px}
.top span b{color:#2edb99;font-weight:700}
.foot{position:absolute;left:120px;right:120px;bottom:70px;display:flex;justify-content:space-between;
 font-family:M;font-size:26px;color:#6f8399}
.main{position:absolute;left:120px;right:120px;top:50%;transform:translateY(-46%)}
.eb{font-family:M;font-weight:500;font-size:30px;letter-spacing:.14em;color:#2edb99;text-transform:uppercase;margin-bottom:28px}
h1{font-family:B;font-weight:800;font-size:104px;line-height:1.02;letter-spacing:-.01em}
h1.k{font-size:84px;line-height:1.08}
h1 em{font-style:normal;background:linear-gradient(90deg,#4da3ff,#2edb99);-webkit-background-clip:text;background-clip:text;color:transparent}
.bar{width:150px;height:8px;background:#2edb99;border-radius:4px;margin:40px 0 0}
.sub{font-size:40px;line-height:1.45;color:#a9b8c8;margin-top:36px;max-width:1500px}
ul{list-style:none;margin-top:44px;display:grid;gap:26px}
li{display:flex;gap:28px;align-items:flex-start;font-size:42px;line-height:1.35;color:#d6e0ea}
li i{flex:none;font-style:normal;font-family:M;font-weight:500;font-size:30px;color:#0a131d;background:#2edb99;
 width:54px;height:54px;border-radius:50%;display:flex;align-items:center;justify-content:center;margin-top:2px}
li b{color:#fff;font-weight:600}
.hook{position:absolute;left:120px;right:120px;top:50%;transform:translateY(-50%);text-align:center}
.hook h1{font-size:132px;line-height:1.04}
.hook .bar{margin:44px auto 0;width:180px}
.end .rows{margin-top:46px;display:grid;gap:22px}
.end .row{display:flex;gap:30px;align-items:baseline;font-size:42px}
.end .row span{font-family:M;font-size:28px;color:#6f8399;width:290px;flex:none;text-transform:uppercase;letter-spacing:.08em}
.end .row b{font-weight:600;color:#fff}
.end .hint{margin-top:48px;font-family:M;font-size:26px;color:#8a9bb0}
"""


CSS_HOCH = """
.top{left:80px;top:150px}
.foot{left:80px;right:80px;bottom:150px;flex-direction:column;gap:10px}
.main{left:80px;right:80px;transform:translateY(-50%)}
.eb{font-size:34px}
h1{font-size:112px}
h1.k{font-size:84px}
.sub{font-size:46px}
li{font-size:46px}
.end .row{flex-direction:column;gap:6px;font-size:46px}
.end .row span{width:auto}
.end .hint{font-size:28px;line-height:1.5}
.hook{left:70px;right:70px}
.hook h1{font-size:124px}
"""
HOCH = False
NEU = True   # Design 06.12.2026 (Nachtstadion); False = alter Look
BG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "marke", "stadion")


def theme():
    """Overlay Nachtstadion: Stadion-Hintergrund, Inter-Überschriften, Verlaufswort, Mint/Blau, Pflichttext."""
    if not NEU:
        return ""
    bg = "5-totale_story-1080x1920.jpg" if HOCH else "1-stadion_quer-1920x1080.jpg"
    scr = ("linear-gradient(180deg,rgba(5,13,19,.92) 0%,rgba(5,13,19,.84) 30%,rgba(5,13,19,.64) 60%,rgba(5,13,19,.92) 100%)" if HOCH else
           "linear-gradient(90deg,rgba(5,13,19,.90) 0%,rgba(5,13,19,.78) 45%,rgba(5,13,19,.55) 100%)")
    gr = ("h1{font-size:92px!important}h1.k{font-size:74px!important}.hook h1{font-size:104px!important}h1,.sub,li{overflow-wrap:anywhere}\n" if HOCH else "h1{font-size:96px}h1.k{font-size:76px}\n")
    return gr + f"""
html,body{{background:#07121a!important}}body{{background:#07121a!important}}
body::before{{content:"";position:absolute;inset:0;z-index:0;background:url(file://{BG}/{bg}) center/cover}}
body::after{{content:"";position:absolute;inset:0;z-index:1;background:{scr}}}
.top,.main,.foot,.hook{{z-index:3}}
h1{{font-family:I!important;font-weight:600!important;letter-spacing:-.04em!important}}
h1 em{{background:linear-gradient(90deg,#2ee6a6,#4fc3f7)!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}}
.top span{{font-family:B;font-weight:800}}.top span b{{color:#2ee6a6;font-weight:800}}
.eb{{color:#2ee6a6!important}}.bar{{background:linear-gradient(90deg,#2ee6a6,#4fc3f7)!important}}
li i{{background:#2ee6a6!important;color:#07121a!important}}
.sub,li,.end .hint{{color:#bccdd8!important}}li b{{color:#eaf3f8!important}}
.pn{{background:rgba(12,30,44,.95)!important;border:1px solid rgba(150,185,208,.14)!important;border-radius:16px!important}}
.gp,.ez{{background:rgba(7,18,26,.9)!important;border:1px solid rgba(150,185,208,.18)!important}}
.pn i.w,.lg i.w{{background:#2ee6a6!important}}.pn i.l,.lg i.l{{background:#1b2f40!important;border:2px solid #3a5268!important}}
.lg{{color:#bccdd8!important}}
.foot{{color:#8aa2b2!important}}.foot span{{white-space:nowrap}}
"""


def esc(s):
    return html.escape(s).replace("[[", "<em>").replace("]]", "</em>").replace("**", "")


def folie_html(f, logo):
    top = f'<div class="top"><img src="{logo}"><span>Sportwetten <b>Radar</b></span></div>'
    foot = '<div class="foot"><span>18+ · Statistische Einschätzung, keine Gewinngarantie</span><span>sportwetten-radar.net</span></div>'
    t = f["typ"]
    if t == "hook":
        body = (f'<div class="main hook"><h1>{esc(f["text"]).replace(chr(10),"<br>")}</h1><div class="bar"></div></div>')
    elif t == "titel":
        body = (f'<div class="main"><div class="eb">{esc(f.get("eyebrow",""))}</div>'
                f'<h1>{esc(f["text"]).replace(chr(10),"<br>")}</h1><div class="bar"></div></div>')
    elif t == "text":
        body = (f'<div class="main"><div class="eb">{esc(f.get("eyebrow",""))}</div>'
                f'<h1 class="k">{esc(f["text"]).replace(chr(10)," " if HOCH else "<br>")}</h1>'
                + (f'<div class="sub">{esc(f["sub"])}</div>' if f.get("sub") else "") + '</div>')
    elif t == "liste":
        items = "".join(
            f'<li><i>{i+1}</i><div>{esc(x).replace("&lt;b&gt;","<b>").replace("&lt;/b&gt;","</b>")}</div></li>'
            for i, x in enumerate(f["punkte"]))
        body = (f'<div class="main"><div class="eb">{esc(f.get("eyebrow",""))}</div>'
                f'<h1 class="k">{esc(f["text"])}</h1><ul>{items}</ul>'
                + (f'<div class="sub">{esc(f["sub"])}</div>' if f.get("sub") else "") + '</div>')
    elif t == "ende":
        body = ('<div class="main end"><div class="eb">Sportwetten Radar</div>'
                '<h1 class="k">Start am <em>8. Januar 2027</em>.</h1><div class="rows">'
                '<div class="row"><span>Warteliste</span><b>Telegram-Bot @KILivewetten_bot</b></div>'
                '<div class="row"><span>Ergebnisse</span><b>t.me/sportwettenradar</b></div>'
                '<div class="row"><span>Trackrecord</span><b>sportwetten-radar.net</b></div></div>'
                + ('<div class="hint">Ganzes Video auf unserem Kanal · 18+ · Statistische Einschätzung, keine Gewinngarantie · Glücksspiel kann süchtig machen · check-dein-spiel.de</div></div>' if HOCH else '<div class="hint">Links in der Beschreibung · 18+ · Statistische Einschätzung, keine Gewinngarantie · Glücksspiel kann süchtig machen · check-dein-spiel.de</div></div>'))
        foot = ""
    else:
        raise ValueError(t)
    return top + body + foot


def render(spec, homepage, tmp):
    from playwright.sync_api import sync_playwright
    fonts = "file://" + os.path.abspath(os.path.join(homepage, "assets/fonts"))
    logo = "file://" + os.path.abspath(os.path.join(homepage, "logo-icon.png"))
    css = CSS.replace("FONTS", fonts).replace("WPX", str(W)).replace("HPX", str(H)) + (CSS_HOCH if HOCH else "") + theme()
    pngs = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": W, "height": H})
        for n, f in enumerate(spec["folien"]):
            hp = os.path.join(tmp, f"f{n:02d}.html")
            open(hp, "w", encoding="utf-8").write(f"<html><head><meta charset=utf-8><style>{css}</style></head><body>{folie_html(f, logo)}</body></html>")
            pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
            pg.evaluate("Promise.all([...document.images].map(i=>i.complete?1:new Promise(r=>{i.onload=i.onerror=r})))")
            ub = pg.evaluate("(()=>{const m=document.querySelector('.main');const r=m.getBoundingClientRect();return [Math.round(r.top),Math.round(r.bottom),m.scrollWidth>m.clientWidth+2]})()")
            if ub[0] < (260 if HOCH else 170) or ub[1] > H - (260 if HOCH else 90) or ub[2]:
                print(f"WARNUNG Folie {n}: Platz {ub}")
            path = os.path.join(tmp, f"f{n:02d}.png")
            pg.screenshot(path=path)
            pngs.append(path)
        b.close()
    return pngs


def baue(spec, pngs, out):
    d = [float(f["dauer"]) * (0.85 if HOCH else 1) for f in spec["folien"]]
    total = sum(d) - FADE * (len(d) - 1)
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p, du in zip(pngs, d):
        cmd += ["-loop", "1", "-t", str(du), "-framerate", "30", "-i", p]
    fl, last, off = [], "[0:v]", 0.0
    if spec["folien"][0]["typ"] == "hook":
        n0 = int(d[0] * 30) + 2
        fl.append(f"[0:v]scale={W*2}:{H*2},zoompan=z='1+0.07*on/{n0}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30,setsar=1[z0]")
        last = "[z0]"
    for i in range(1, len(pngs)):
        off += d[i - 1] - FADE
        fl.append(f"{last}[{i}:v]xfade=transition=fade:duration={FADE}:offset={off:.3f}[x{i}]")
        last = f"[x{i}]"
    fl.append(f"{last}drawbox=x=0:y=ih-10:w=iw:h=10:color=0x16263a:t=fill[bg]")
    fl.append(f"color=c=0x2edb99:s={W}x10:r=30:d={total:.3f}[pb]")
    fl.append(f"[bg][pb]overlay=x='-w+w*t/{total:.3f}':y=H-10:shortest=1,format=yuv420p[v]")
    cmd += ["-filter_complex", ";".join(fl), "-map", "[v]", "-r", "30", "-c:v", "libx264",
            "-preset", "medium", "-crf", "20", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return total


def thumb(spec, homepage, out):
    from playwright.sync_api import sync_playwright
    fonts = "file://" + os.path.abspath(os.path.join(homepage, "assets/fonts"))
    logo = "file://" + os.path.abspath(os.path.join(homepage, "logo-icon.png"))
    css = CSS.replace("FONTS", fonts).replace("WPX", str(W)).replace("HPX", str(H)) + theme()
    t = spec.get("thumb", {"eyebrow": spec["folien"][0].get("eyebrow", ""), "text": spec["folien"][0]["text"]})
    f = {"typ": "titel", **t}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1280 / W)
        hp = tempfile.mktemp(suffix=".html")
        open(hp, "w", encoding="utf-8").write(f"<html><head><meta charset=utf-8><style>{css} h1{{font-size:128px}}</style></head><body>{folie_html(f, logo)}</body></html>")
        pg.goto("file://" + hp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        pg.screenshot(path=out)
        b.close()


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--spec", required=True)
    a.add_argument("--homepage", required=True)
    a.add_argument("--out", required=True)
    a.add_argument("--nur-folien", action="store_true")
    a.add_argument("--hoch", action="store_true")
    x = a.parse_args()
    if x.hoch:
        HOCH = True
        W, H = 1080, 1920
    spec = json.load(open(x.spec, encoding="utf-8"))
    tmp = tempfile.mkdtemp()
    pngs = render(spec, x.homepage, tmp)
    if x.nur_folien:
        print("\n".join(pngs))
    else:
        dauer = baue(spec, pngs, x.out)
        if not HOCH:
            thumb(spec, x.homepage, x.out.rsplit(".", 1)[0] + "_thumb.png")
        print(f"ok {x.out} {dauer:.1f}s")
