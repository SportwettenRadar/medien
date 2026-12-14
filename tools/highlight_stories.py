#!/usr/bin/env python3
"""Highlight-Stories (einmalig) im Look 'Nachtstadion'. 1080x1920. Aufruf: python3 tools/highlight_stories.py"""
import os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marke_vorlagen as M
from playwright.sync_api import sync_playwright

START = os.environ.get("HL_START") == "1"  # ab 08.01.2027: "Warteliste/Buchbar ab" -> "Jetzt Mitglied werden"
OUT = os.path.join(M.ROOT, "highlights_start" if START else "highlights")
BGS = ["1-stadion_story-1080x1920.jpg","2-daten_story-1080x1920.jpg","3-meldung_story-1080x1920.jpg"]
S = [  # datei, label, titel (letztes Wort/Teil mit *...* = Verlauf), text
 ("so-gehts-1","So geht's · 1/4","Wir beobachten laufende *Spiele.*","Live, Minute für Minute."),
 ("so-gehts-2","So geht's · 2/4","Abweichung? *Meldung.*","Zeigen die Zahlen eine Abweichung, kommt eine Meldung per Telegram. Die Entscheidung triffst du."),
 ("so-gehts-3","So geht's · 3/4","Was wir *nicht* sind.","Kein Wettanbieter. Keine Vermittlung. Keine Garantie."),
 ("so-gehts-4","So geht's · 4/4",("*Jetzt* Mitglied werden." if START else "Start am *8. Januar.*"),"Alle Infos auf der Website: Link in der Bio."),
 ("spielerschutz-1","Spielerschutz · 1/3","Wetten soll *Unterhaltung* bleiben.","Wenn nicht, gibt es Hilfe."),
 ("spielerschutz-2","Spielerschutz · 2/3","Kostenlos und *anonym.*","check-dein-spiel.de · 0800 1 37 27 00"),
 ("spielerschutz-3","Spielerschutz · 3/3","Spielersperre *OASIS.*","Gilt bei allen erlaubten Anbietern in Deutschland. Antrag beim Anbieter oder beim Regierungspräsidium Darmstadt."),
 ("faq-1","FAQ · 1/4","Seid ihr ein *Wettanbieter?*","Nein. Wir analysieren nur. Wir vermitteln keine Wetten und empfehlen keinen Anbieter."),
 ("faq-2","FAQ · 2/4","Gewinnt man mit *euch?*","Das kann niemand versprechen. Unsere Trefferquote steht offen auf der Website, mit Break-even."),
 ("faq-3","FAQ · 3/4","Was *kostet* es?","Alle Infos zum Angebot auf der Website: Link in der Bio." + (" Jetzt Mitglied werden." if START else " Buchbar ab 8. Januar.")),
 ("faq-4","FAQ · 4/4","Ab welchem *Alter?*","Nur ab 18."),
]
def seite(i, lab, titel, text):
    t = html.escape(titel).replace("*","\0")
    a = t.split("\0"); t = a[0] + '<span class="g">' + a[1] + '</span>' + a[2]
    inner = ('<div style="height:230px"></div>' + M.head(False) + f'<div class="lab" style="margin-top:130px">{html.escape(lab)}</div>'
      f'<h1 style="font-size:112px;margin-top:22px">{t}</h1>'
      f'<div class="tile" style="padding:34px 40px;margin-top:48px"><div style="font-size:42px;line-height:1.35;color:#eaf3f8;letter-spacing:-.01em">{html.escape(text)}</div></div>'
      '<div style="margin-top:auto;height:300px;display:flex;align-items:flex-end"><div style="width:100%">' + M.foot() + '</div></div>')
    return M.page(1080,1920,BGS[i%3],inner,M.SC_STORY)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        for i,(n,l,t,x) in enumerate(S):
            pg = b.new_page(viewport={"width":1080,"height":1920}); f = os.path.join(OUT,n+".html")
            open(f,"w",encoding="utf-8").write(seite(i,l,t,x)); pg.goto("file://"+f); pg.wait_for_timeout(400)
            ub = pg.evaluate("document.querySelector('.tile').getBoundingClientRect().bottom")
            print(n, round(ub), "WARNUNG" if ub>1560 else "")
            pg.screenshot(path=os.path.join(OUT,n+".png")); pg.close(); os.remove(f)
        b.close()
