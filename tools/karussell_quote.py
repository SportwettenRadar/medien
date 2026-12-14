#!/usr/bin/env python3
"""Karussell 'Was deine Quote wirklich sagt' (9 Folien 1080x1350, neuer Look). Aufruf: python3 tools/karussell_quote.py <ziel>"""
import os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marke_vorlagen as M
from playwright.sync_api import sync_playwright
BGS = ["1-stadion_feed-1080x1350.jpg","2-daten_feed-1080x1350.jpg","3-meldung_feed-1080x1350.jpg","4-trackrecord_feed-1080x1350.jpg","5-totale_feed-1080x1350.jpg"]
def row(a, b, c=None):
    inner = f'<div style="display:flex;justify-content:space-between;align-items:baseline;width:100%"><span style="font-size:46px;font-weight:600;color:#eaf3f8;letter-spacing:-.02em">{a}</span><span style="font-size:46px;font-weight:600;letter-spacing:-.02em" class="g">{b}</span></div>'
    return f'<div class="tile" style="padding:26px 36px;margin-top:20px">{inner}</div>'
def pic(lab, h1, body="", n=1, big=False):
    num = f'<div style="position:absolute;right:84px;top:84px;font-family:Mono;font-size:26px;letter-spacing:.14em;color:#8aa2b2">{n}/9</div>'
    fs = 112 if big else 92
    inner = (num + M.head(False) + f'<div class="lab" style="margin-top:84px">{html.escape(lab)}</div>'
             f'<h1 style="font-size:{fs}px;margin-top:22px">{h1}</h1>{body}'
             + '<div style="margin-top:auto"></div>' + M.foot())
    return M.page(1080,1350,BGS[(n-1)%5],inner,M.SC_FEED)
def txt(s): return f'<div class="note" style="margin-top:34px;font-size:36px;line-height:1.4">{html.escape(s)}</div>'
SL = [
 ("Anleitung · Quoten","Was deine Quote <span class='g'>wirklich sagt</span>",txt("In 4 Schritten zur Wahrscheinlichkeit."),True),
 ("Grundlage","Eine Quote ist eine <span class='g'>Prozentzahl.</span>",txt("Nur anders geschrieben."),True),
 ("Schritt 1","1 ÷ <span class='g'>Quote</span>",row("1,50","66,7 %")+row("2,00","50 %")+row("4,00","25 %"),False),
 ("Schritt 2","Alle Ausgänge <span class='g'>addieren</span>",row("2,10","47,6 %")+row("3,40","29,4 %")+row("3,60","27,8 %")+f'<div class="tile" style="padding:26px 36px;margin-top:20px;border-color:#2ee6a6"><div style="display:flex;justify-content:space-between"><span style="font-size:46px;font-weight:600">Summe</span><span style="font-size:46px;font-weight:600;color:#2ee6a6">104,8 %</span></div></div>',False),
 ("Schritt 3","Die 4,8 sind <span class='g'>die Marge</span>",txt("Mehr als 100 % geht nicht. Der Überschuss ist der Aufschlag des Anbieters."),False),
 ("Schritt 4","Marge <span class='g'>herausrechnen</span>",txt("Jede Zahl ÷ 104,8 %")+row("2,10","45,4 %")+row("3,40","28,1 %")+row("3,60","26,5 %"),False),
 ("Ergebnis","<span class='g'>Faire</span> Quoten",row("Heim","2,20")+row("Remis","3,56")+row("Gast","3,77")+txt("statt 2,10 · 3,40 · 3,60"),False),
 ("Zum Speichern","4 Schritte, <span class='g'>jede Quote</span>",row("1","1 ÷ Quote")+row("2","Addieren")+row("3","Überschuss = Marge")+row("4","Teilen = faire Chance"),False),
 ("Merken","Speicher <span class='g'>dir das.</span>",txt("Rechenbeispiel · 18+ · Keine Gewinngarantie"),True),
]
if __name__ == "__main__":
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for i,(lab,h1,body,big) in enumerate(SL, 1):
            pg = b.new_page(viewport={"width":1080,"height":1350}); f = os.path.join(out, f"k{i}.html")
            open(f,"w",encoding="utf-8").write(pic(lab,h1,body,i,big)); pg.goto("file://"+f); pg.wait_for_timeout(400)
            ov = pg.evaluate("[document.querySelector('.foot').getBoundingClientRect().top, Math.max(...[...document.querySelectorAll('.in > *')].filter(e=>!e.classList.contains('foot')&&e.style.marginTop!=='auto').map(e=>e.getBoundingClientRect().bottom))]")
            print(i, [round(x) for x in ov], "WARNUNG" if ov[1] > ov[0]-20 else "")
            pg.screenshot(path=os.path.join(out, f"k{i}.png")); pg.close(); os.remove(f)
        b.close()
