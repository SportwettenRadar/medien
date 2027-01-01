#!/usr/bin/env python3
"""Ergebnis-Beiträge aus daten/signale.json (Regeln: tools/ergebnis-beitraege-regeln.md, Entscheidung Daniel 02.11.2026).

  python3 ig_tagesbeitraege.py --medien <repo> --modus tag   --datum 2026-11-02 --out <ordner>
  python3 ig_tagesbeitraege.py --medien <repo> --modus woche --datum 2026-11-09 --out <ordner>   (datum = Montag der Auswertung, Woche Mo-So davor)
  python3 ig_tagesbeitraege.py --medien <repo> --modus monat --datum 2026-12-01 --out <ordner>   (datum = 1. des Folgemonats)

Ausgabe: PNGs (Karussell 1080x1350: k1..kN, Stories 1080x1920: s1..sN), bei modus tag zusätzlich reel.mp4 (1080x1920),
dazu manifest.json (Dateien, Texte, Status). Keine Kennzahlen, keine Prozente, keine Summen, keine Kurve, keine Beträge.
Exit 0 = ok, 3 = Daten unvollständig (nichts erzeugt).
"""
import argparse, datetime as dt, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ig_spezial as s
import ig_ergebnis_css as C
s.RINGS = ""   # Design 06.12.2026: Stadion-Hintergrund statt Radarringen
RECHT = "18+ · Statistische Einschätzung, keine Gewinngarantie"
NUM = ["01"]   # Nummer im Label (01 Ergebnisse, 02 Woche/Monat)

WT = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
WK = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
MON = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
STATUS_OK = {"gewonnen", "verloren", "storniert"}
PFLICHT = "18+ · Keine Gewinngarantie · Glücksspiel kann süchtig machen · check-dein-spiel.de"
BGDIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "marke", "stadion")
HASH = "#Fußball #Statistik #Analyse"
# V3-Umstellung (Bot 0112a, Daniel 01.12.2026): Live-Einträge bis Betriebstag 30.11. stammen von den damals laufenden Modellen,
# Telegram/Homepage rechnen diese Zeit als Testphase nach. Instagram zeigt die echten Einträge, ohne Live-Zahl auf der Abschlusskarte.
LIVE_V3_AB = dt.date(2026, 12, 1)
TESTHW = ""  # 14.12.2026 (Daniel/Code 3): Testphasen-Hinweis entfällt überall


def mit_testhw(absaetze, flag):
    """Hängt den Testphase-Hinweis an den letzten Absatz (kein eigener Kasten, sonst Überlauf in die Fußzeile)."""
    return absaetze
D = lambda x: dt.date.fromisoformat(x)
dm = lambda d: d.strftime("%d.%m.")


def markt(m):
    m = m.replace(".", ",")
    if m.startswith("Über "): return "Ü " + m[5:].replace(" Tore", "")
    if m.startswith("Unter "): return "U " + m[6:].replace(" Tore", "")
    return m


def lade(medien):
    d = json.load(open(os.path.join(medien, "daten", "signale.json"), encoding="utf-8"))
    return d["signale"], d.get("stand", "")


def eintraege(sig, von, bis, art):
    out = [x for x in sig if x["art"] == art and von <= D(x["datum"]) <= bis]
    return sorted(out, key=lambda x: (x["datum"], x["id"]))


def zeile(x):
    q = f"{x['quote']:.2f}".replace(".", ",")
    return (f"{x['heim']} – {x['gast']}", markt(x["markt"]), q, x["ergebnis"])


def sym(st): return ("✓", "w") if st == "gewonnen" else ("✕", "l") if st == "verloren" else ("–", "l")


def rows(rs, k0=0):
    o = ""
    for i, (sp, mk, q, st) in enumerate(rs):
        t, c = sym(st)
        o += f'<div class="tr"><em>{k0+i+1}</em><div>{sp}</div><span>{mk}</span><b>{q}</b><u class="{c}">{t}</u></div>'
    return o


HEAD = '<div class="th"><span>NR.</span><span>SPIEL</span><span>MARKT</span><span>QUOTE</span><span></span></div>'
LEG = ('<div class="leg"><span><u>✓</u>gewonnen</span><span><u class="l">✕</u>verloren</span>'
       '<span><u class="l">–</u>storniert</span></div>')
EXTRA = """
.tr span{width:150px;font-size:22px}.th span:nth-child(3){width:150px}
.tr div{font-size:27px}
.story .eb{top:330px}.story .tb{top:392px}.story .foot{bottom:300px}.story .top{top:130px}
.tag{display:none}
.nl{font-size:30px;line-height:1.4;color:#a9b8c8;margin-top:26px}
"""


# Story-Layout groß (Freigabe Daniel 03.11.2026): bisheriges Layout, vergrößert, max. 8 Zeilen je Story-Seite
STORY_MAX = 8
EX2 = """
.story .tb{left:56px;right:56px;top:392px}
.story .th{font-size:24px;padding:0 24px 10px}
.story .th span:nth-child(1){width:56px}.story .th span:nth-child(3){width:172px}.story .th span:nth-child(4){width:124px}.story .th span:nth-child(5){width:84px}
.story .tr,.story .big .tr{height:108px;margin-top:9px;border-radius:24px;padding:0 24px;font-size:33px}
.story .tr em,.story .big .tr em{font-size:27px;width:56px}
.story .tr div{white-space:normal;line-height:1.1;overflow:hidden;flex:1;min-width:0;margin-right:16px}
.story .tr span,.story .big .tr span{font-size:28px;width:172px}
.story .tr b,.story .big .tr b{font-size:36px;width:124px}
.story .tr u,.story .big .tr u{width:62px;height:62px;margin-left:22px;font-size:40px}
.story .leg,.story .big .leg{margin-top:26px;font-size:29px}
.story .leg u,.story .big .leg u{width:38px;height:38px;font-size:24px}
.story .nl,.story .big .note{font-size:32px;line-height:1.35;margin-top:26px}
.story .big .note{margin-top:18px}
"""


def skal(seiten, ns):
    """Zeilenhöhe/Schrift je Story-Seite nach Zeilenzahl (4 Zeilen größer, 8 Zeilen kleinste Stufe)."""
    res = []
    for h, n in zip(seiten, ns):
        hh = min(132, 1000 / n - 9); f = hh / 108; g = min(f, 1.15); k = min(f, 1.2)
        st = (f"<style>.story .tr,.story .big .tr{{height:{hh:.0f}px}}.story .tr div{{font-size:{33*f:.0f}px}}"
              f".story .tr span,.story .big .tr span{{font-size:{28*g:.0f}px}}.story .tr b,.story .big .tr b{{font-size:{36*g:.0f}px}}"
              f".story .tr em,.story .big .tr em{{font-size:{27*g:.0f}px}}"
              f".story .tr u,.story .big .tr u{{width:{62*k:.0f}px;height:{62*k:.0f}px;font-size:{40*k:.0f}px}}</style>")
        res.append(h.replace('<div class="story">', '<div class="story">' + st, 1))
    return res


EX3 = """
body>div:not(.story) .tb{left:56px;right:56px}
body>div:not(.story) .th{font-size:22px;padding:0 24px 8px}
body>div:not(.story) .th span:nth-child(1){width:56px}body>div:not(.story) .th span:nth-child(3){width:166px}body>div:not(.story) .th span:nth-child(4){width:120px}body>div:not(.story) .th span:nth-child(5){width:84px}
body>div:not(.story) .tr,body>div:not(.story) .big .tr{margin-top:8px;border-radius:22px;padding:0 24px}
body>div:not(.story) .tr em,body>div:not(.story) .big .tr em{width:56px}
body>div:not(.story) .tr div{white-space:normal;line-height:1.1;overflow:hidden;flex:1;min-width:0;margin-right:16px}
body>div:not(.story) .tr span,body>div:not(.story) .big .tr span{width:166px}
body>div:not(.story) .tr b,body>div:not(.story) .big .tr b{width:120px}
body>div:not(.story) .tr u,body>div:not(.story) .big .tr u{margin-left:20px}
"""


def skal_k(seiten, ns):
    res = []
    for h, n in zip(seiten, ns):
        hh = min(108, 700 / n - 8); f = hh / 90; g = min(f, 1.15)
        st = (f"<style>body>div:not(.story) .tr,body>div:not(.story) .big .tr{{height:{hh:.0f}px;font-size:{31*f:.0f}px}}"
              f"body>div:not(.story) .tr span,body>div:not(.story) .big .tr span{{font-size:{27*g:.0f}px}}"
              f"body>div:not(.story) .tr b,body>div:not(.story) .big .tr b{{font-size:{33*g:.0f}px}}"
              f"body>div:not(.story) .tr em,body>div:not(.story) .big .tr em{{font-size:{26*g:.0f}px}}"
              f"body>div:not(.story) .tr u,body>div:not(.story) .big .tr u{{width:{54*g:.0f}px;height:{54*g:.0f}px;font-size:{34*g:.0f}px}}</style>")
        res.append(h.replace('<div class="">', '<div class="">' + st, 1))
    return res


# ---- Money Race (Entscheidung Daniel 24.11.2026): gleiche Tabelle wie Live, aber kompakter; Abschlusskarte "n von m" ----
MR_MAX = 12   # max. Zeilen je Karussellkarte bzw. Story-Seite (gleichmäßig verteilt)
BLOCKS = [("live", "Live-Wetten"), ("einzel", "Einzelspiele"), ("moneyrace", "Money Race")]  # feste Reihenfolge überall


def teilen(rs, mx):
    """Seiten bis zum Maximum füllen (Daniel 25.11.: 12 pro Seite). Blieben nur 1-2 Zeilen übrig, bekommt die letzte Seite 3 (von der vorletzten)."""
    if len(rs) <= mx: return [rs]
    gr = [list(rs[i:i + mx]) for i in range(0, len(rs), mx)]
    if len(gr[-1]) < 3:
        fehlt = 3 - len(gr[-1]); gr[-1] = gr[-2][-fehlt:] + gr[-1]; gr[-2] = gr[-2][:-fehlt]
    return gr


EX4 = """
.ab{display:block}
.ab .bk{background:#0f1d2c;border:2px solid #1b2c40;border-radius:26px;padding:26px 34px 24px;margin-top:20px}
.ab .bl{font-family:M;font-size:25px;letter-spacing:.16em;color:#8aa0b5;text-transform:uppercase}
.ab .bn{font-family:B;font-weight:800;font-size:92px;line-height:1.05;margin-top:6px;color:#eef3f8}
.ab .bn i{font-style:normal;color:#2edb99}.ab .bn s{text-decoration:none;font-size:48px;font-weight:600;color:#a9b8c8;margin-left:12px}
.ab .bs{font-family:M;font-size:23px;color:#6f8399;margin-top:8px}
.ab .nl{font-size:27px;line-height:1.4;color:#a9b8c8;margin-top:26px}
.story .ab{top:392px}.story .ab .bk{padding:38px 44px 34px;margin-top:30px;border-radius:30px}
.story .ab .bl{font-size:31px}.story .ab .bn{font-size:128px;margin-top:10px}.story .ab .bn s{font-size:66px}.story .ab .bs{font-size:28px;margin-top:12px}
.story .ab .nl{font-size:32px;margin-top:34px}
"""


def mr_style(n, story):
    avail = 1010 if story else 700
    hh = min(72 if story else 62, avail / n - 8)
    pre = "body>div.story .mr" if story else "body>div:not(.story) .mr"
    f = hh / 62.0
    return (f"<style>{pre} .tr{{height:{hh:.0f}px;margin-top:7px;border-radius:{max(12,hh/3):.0f}px;padding:0 22px;font-size:{hh*0.5:.0f}px}}"
            f"{pre} .tr div{{white-space:nowrap;font-size:{hh*0.5:.0f}px}}"
            f"{pre} .tr em{{font-size:{hh*0.38:.0f}px;width:50px}}"
            f"{pre} .tr span{{font-size:{hh*0.42:.0f}px;width:{128*max(f,0.95):.0f}px}}"
            f"{pre} .tr b{{font-size:{hh*0.5:.0f}px;width:{104*max(f,0.95):.0f}px}}"
            f"{pre} .tr u{{width:{hh*0.78:.0f}px;height:{hh*0.78:.0f}px;font-size:{hh*0.5:.0f}px;margin-left:16px}}"
            f"{pre} .th{{font-size:{20 if not story else 24}px;padding:0 22px 6px}}"
            f"{pre} .th span:nth-child(1){{width:50px}}{pre} .th span:nth-child(3){{width:{128*max(f,0.95):.0f}px}}"
            f"{pre} .th span:nth-child(4){{width:{104*max(f,0.95):.0f}px}}{pre} .th span:nth-child(5){{width:{hh*0.78+16:.0f}px}}"
            f"{pre} .leg{{margin-top:18px;font-size:{24 if not story else 28}px}}</style>")


def mr_rows(rs, k0, hh):
    """Wie rows(), aber lange Spielnamen werden verkleinert statt in die Marktspalte zu laufen."""
    o = ""
    for i, (sp, mk, q, st) in enumerate(rs):
        t, c = sym(st); fs = hh * 0.5
        lim = 27 if hh >= 66 else 30 if hh >= 58 else 34
        if len(sp) > lim: fs = max(hh * 0.5 * lim / len(sp), hh * 0.3)
        o += (f'<div class="tr"><em>{k0+i+1}</em><div style="flex:1;min-width:0;overflow:hidden;font-size:{fs:.1f}px;margin-right:12px">{sp}</div>'
              f'<span>{mk}</span><b>{q}</b><u class="{c}">{t}</u></div>')
    return o


def mr_seiten(titel, rs, story=False, hinweis=None):
    teile = teilen(rs, MR_MAX); out = []; k0 = 0
    for i, ch in enumerate(teile):
        suf = f" · {k0+1}–{k0+len(ch)}" if len(teile) > 1 else ""
        note = f'<div class="nl">{hinweis}</div>' if (hinweis and i == len(teile) - 1) else ""
        hh = min(72 if story else 62, (1010 if story else 700) / len(ch) - 8)
        h = page(titel + suf, '<div class="tb mr">' + HEAD + mr_rows(ch, k0, hh) + LEG + note + '</div>', story)
        tag_open = '<div class="story">' if story else '<div class="">'
        out.append(h.replace(tag_open, tag_open + mr_style(len(ch), story), 1)); k0 += len(ch)
    return out


def tag_zahlen(medien, tag):
    """Tageswerte aus ergebnisse.json (gleiche Quelle wie Telegram und Homepage)."""
    try:
        e = json.load(open(os.path.join(medien, "daten", "ergebnisse.json"), encoding="utf-8"))
    except Exception:
        return None
    for x in e.get("tage", []):
        if x.get("datum") == tag.isoformat(): return x
    return None


def abschluss_daten(medien, tag, gruppen):
    """Liefert ([(label, treffer, gesamt, basis)], warnungen). Nur Blöcke, die mit den Einträgen übereinstimmen."""
    z = tag_zahlen(medien, tag); warn = []; out = []
    if not z: return [], ["Abschlusskarte ausgelassen: kein Tageseintrag in ergebnisse.json"]
    feld = {"live": ("live", "wetten"), "einzel": ("einzelspiele", "tipps"), "moneyrace": ("moneyrace", "tipps")}
    basis = {"live": "", "einzel": "", "moneyrace": ""}
    for art, lab in BLOCKS:
        if art == "live" and tag < LIVE_V3_AB: continue  # Live bis 30.11.: ergebnisse.json = V3-Nachrechnung, Einträge = echte Signale
        es = [x for x in gruppen.get(art, []) if x["ergebnis"] in ("gewonnen", "verloren")]
        if not es and not gruppen.get(art): continue
        blk = z.get(feld[art][0])
        if not blk: warn.append(f"Abschlusskarte ausgelassen: Block {lab} fehlt in ergebnisse.json"); return [], warn
        ges, tr = blk.get(feld[art][1]), blk.get("treffer")
        mine = (sum(1 for x in es if x["ergebnis"] == "gewonnen"), len(es))
        if (tr, ges) != mine:
            warn.append(f"Abschlusskarte ausgelassen: {lab} ergebnisse.json {tr}/{ges} gegen Einträge {mine[0]}/{mine[1]}"); return [], warn
        out.append((lab, tr, ges, basis[art]))
    return out, warn


def luecken(medien, von, bis, notbremse=False):
    """Datenlücke (Lehre 01.12.2026): ergebnisse.json meldet Einzelspiele/Money Race/Live (ab 01.12.), signale.json hat für den Tag
    keinen einzigen Eintrag dieser Art -> hart stoppen, statt den Block stillschweigend wegzulassen."""
    fehl = []
    try:
        sig = {(x["datum"], x["art"]) for x in json.load(open(os.path.join(medien, "daten", "signale.json"), encoding="utf-8"))["signale"]}
        tage = json.load(open(os.path.join(medien, "daten", "ergebnisse.json"), encoding="utf-8")).get("tage", [])
    except Exception as e:
        return [f"Lückenprüfung nicht möglich: {e}"]
    try:
        nr_tage = {l.split(";")[0] for l in open(os.path.join(medien, "daten", "nachrechnung_v2f.csv"), encoding="utf-8").read().splitlines()[1:] if l.strip()}
    except Exception:
        nr_tage = set()
    feld = {"live": ("live", "wetten"), "einzel": ("einzelspiele", "tipps"), "moneyrace": ("moneyrace", "tipps")}
    for z in tage:
        try: d = dt.date.fromisoformat(z["datum"])
        except Exception: continue
        if not (von <= d <= bis): continue
        for art, (blk, key) in feld.items():
            if art == "live" and d < LIVE_V3_AB: continue  # bis 30.11. Nachrechnung, keine echten Signale
            if art == "moneyrace" and notbremse: continue
            n = (z.get(blk) or {}).get(key) or 0
            if art == "live" and z["datum"] in nr_tage: continue  # V2F-Nachrechnung: nie versendet, steht bewusst nicht in signale.json
            if n > 0 and (z["datum"], art) not in sig:
                fehl.append(f"Datenlücke {z['datum']}: ergebnisse.json meldet {n} {art}, signale.json hat keinen Eintrag (Bot-Nachtrag prüfen)")
    return fehl


def mr_null_bestaetigt(medien, tag):
    """Money Race: Bot hat den Betriebstag abgeschlossen UND meldet 0 Tipps (Daniel 26.12.2026: kein Fehlalarm bei Tagen ohne Wetten).
    Nur True, wenn ergebnisse.json (Stand nach dem Betriebstag) fuer den Tag einen moneyrace-Block mit basis=betriebstag und tipps==0 hat.
    Fehlt der Block, ist der Stand zu alt oder die Datei unlesbar -> False (Warnung bleibt, wie bisher)."""
    try:
        e = json.load(open(os.path.join(medien, "daten", "ergebnisse.json"), encoding="utf-8"))
        if dt.date.fromisoformat(str(e.get("stand", ""))[:10]) <= tag: return False
        for z in e.get("tage", []):
            if z.get("datum") == tag.isoformat():
                m = z.get("moneyrace")
                return isinstance(m, dict) and m.get("basis") == "betriebstag" and m.get("tipps") == 0
    except Exception:
        return False
    return False


def abschluss_seite(wt, daten, story=False):
    bl = "".join(f'<div class="bk"><div class="bl">{lab}</div><div class="bn"><i>{tr}</i> von {ges}<s>Treffer</s></div>' +
                 (f'<div class="bs">{bas}</div>' if bas else '<div class="bs">&nbsp;</div>') + '</div>' for lab, tr, ges, bas in daten)
    note = '<div class="nl">Alle Auswertungen im Ergebnis-Kanal. Link in der Bio.</div>'
    return page(f"Auswertung · {wt}", '<div class="tb ab">' + bl + note + '</div>', story)


def page(eb, inner, story=False):
    return (f'<div class="{"story" if story else ""}">' + s.RINGS + '<div class="top"><img src="LOGO"><span>Sportwetten <b>Radar</b></span></div>'
            f'<div class="eb">{NUM[0]} · {eb}</div>{inner}<div class="foot"><span>{RECHT}</span><span>@sportwetten_radar</span></div></div>')


def tabellen(titel, rs, k0_max=12, story=False, hinweis=None):
    """Seiten mit je max 12 Zeilen."""
    seiten = []
    n = max(1, -(-len(rs) // k0_max))
    for p in range(n):
        ch = rs[p * k0_max:(p + 1) * k0_max]
        suf = f" · {p*k0_max+1}–{p*k0_max+len(ch)}" if n > 1 else ""
        note = f'<div class="nl">{hinweis}</div>' if (hinweis and story and p == n - 1) else ""
        seiten.append(page(titel + suf, '<div class="tb">' + HEAD + rows(ch, p * k0_max) + LEG + note + '</div>', story))
    return seiten


def einzel_seite(titel, rs, story=False, hinweis=None):
    note = '<div class="note">Bis zu fünf ausgewählte Einzelspiele vor Anpfiff. Ob einzeln oder selbst kombiniert, entscheidet jeder selbst.</div>'
    if story and hinweis: note += f'<div class="nl">{hinweis}</div>'
    return page(titel, '<div class="tb big">' + HEAD + rows(rs) + LEG + note + '</div>', story)


def hinweis_seite(eb, kopf, absaetze):
    return page(eb, f"<div class='tb'><h1 style='font-family:B;font-weight:800;font-size:70px;line-height:1.05'>{kopf}</h1>" +
                "".join(f'<div class="p">{a}</div>' for a in absaetze) + "</div>")


def keine_live_seite(wt):
    """Story 1 an Tagen ohne Live-Wette (Daniel, 23.12.2026): Transparenz statt stillem Weglassen. Keine Zahl, keine Kriterien."""
    return page(f"Live-Wetten · {wt}",
                "<div class='tb'><h1 style='font-family:B;font-weight:800;font-size:88px;line-height:1.05;margin-top:40px'>Keine Live-Wette.</h1>"
                "<div class='p' style='margin-top:36px'>Gestern gab es keine Meldung. Auch das gehört zur Auswertung.</div>"
                "<div class='p'>Die Einzelspiele und Money Race des Tages folgen.</div></div>", True)


def blockliste(live, mr):
    """Nennt in Captions nur die Blöcke, die an dem Tag Einträge haben."""
    teile = (["Live-Wetten"] if live else []) + ["Einzelspielen"] + (["Money Race"] if mr else [])
    return ", ".join(teile[:-1]) + " und " + teile[-1] if len(teile) > 1 else teile[0]


def dots_row(lab, sub, ds):
    if not ds: return f'<div class="wr"><b>{lab}<small>{sub}</small></b><div class="dt" style="color:#6f8399;font-size:24px">keine Einträge</div></div>'
    return (f'<div class="wr"><b>{lab}<small>{sub}</small></b><div class="dt">' +
            "".join(f'<i class="{"" if st=="gewonnen" else "l"}"></i>' for st in ds) + '</div></div>')


EX5 = """
.mrp .dt{flex-wrap:wrap;gap:6px;align-content:center}.mrp .dt i{width:19px;height:19px}.mrp.m .dt i{width:15px;height:15px}.mrp.m .dt{gap:5px}
.mrp .wr{padding:14px 28px;margin-top:9px}.mrp .wr b{width:190px}
.mrp.mt .dt{flex-wrap:nowrap;gap:4px}.mrp.mt .dt i{width:17px;height:17px}.mrp.mt .wr{padding:3px 28px;margin-top:5px;align-items:center}.mrp.mt .wr b{font-size:28px;width:150px;display:flex;gap:12px;align-items:baseline}.mrp.mt .wr b small{font-size:20px;margin:0}
"""


def mr_dots_row(lab, sub, ds, vor_start):
    if vor_start: return f'<div class="wr"><b>{lab}<small>{sub}</small></b><div class="dt" style="color:#6f8399;font-size:24px">vor Start</div></div>'
    return dots_row(lab, sub, ds)


def theme(hoehe):
    bg = "5-totale_story-1080x1920.jpg" if hoehe == 1920 else "1-stadion_feed-1080x1350.jpg"
    scr = ("linear-gradient(180deg,rgba(5,13,19,.92) 0%,rgba(5,13,19,.84) 30%,rgba(5,13,19,.62) 60%,rgba(5,13,19,.90) 100%)" if hoehe == 1920 else
           "linear-gradient(180deg,rgba(5,13,19,.88) 0%,rgba(5,13,19,.74) 35%,rgba(5,13,19,.55) 65%,rgba(5,13,19,.90) 100%)")
    return f"""
html,body{{background:#07121a!important}}
body::before{{content:"";position:absolute;inset:0;z-index:0;background:url(file://{BGDIR}/{bg}) center/cover}}
body::after{{content:"";position:absolute;inset:0;z-index:1;background:{scr}}}
.top,.eb,.main,.tb,.foot,.tag{{z-index:3}}
h1,h1.c{{font-family:I!important;font-weight:600!important;letter-spacing:-.04em!important}}
h1 em,.ab .bn i{{background:linear-gradient(90deg,#2ee6a6,#4fc3f7);-webkit-background-clip:text;background-clip:text;color:transparent!important}}
.top span{{font-family:B;font-weight:800}}.top span b{{color:#2ee6a6;font-weight:800}}
.eb{{color:#2ee6a6!important}}
.tr,.row,.wr,.p,.ab .bk,.d{{background:rgba(12,30,44,.95)!important;border:1px solid rgba(150,185,208,.14)!important;border-radius:16px!important}}
.tr u,.wr b,.ab .bn,.ok,.no,.d b{{font-family:I!important;font-weight:600!important}}
.tr u.w,.ok,.leg u:not(.l),.p.n i{{background:#2ee6a6!important;color:#07121a!important}}
.dt i:not(.l),.dots i:not(.l),.leg i:not(.l){{background:#2ee6a6!important}}
.tr u.l,.dt i.l,.dots i.l,.leg i.l,.leg u.l{{background:#1b2f40!important;border:2px solid #3a5268!important}}
.foot{{font-size:20px!important;align-items:flex-end;color:#8aa2b2!important;gap:16px}}.foot span{{white-space:nowrap}}
.sub,.note,.nl{{color:#bccdd8!important}}
"""


def render_html(seiten, css, hoehe, outdir, prefix):
    from playwright.sync_api import sync_playwright
    logo = "file://" + os.path.join(s.HOME, "logo-icon.png")
    tmp = tempfile.mkdtemp(); files = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        for i, h in enumerate(seiten, 1):
            pg = b.new_page(viewport={"width": 1080, "height": hoehe})
            f = os.path.join(tmp, f"{prefix}{i}.html")
            open(f, "w", encoding="utf-8").write(f'<html><head><meta charset="utf-8"><style>{css}html,body{{height:{hoehe}px!important}}{theme(hoehe)}</style></head><body>{h.replace("LOGO", logo)}</body></html>')
            pg.goto("file://" + f); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
            # lange Spielnamen verkleinern statt abschneiden
            pg.evaluate("document.querySelectorAll('.tr div').forEach(e=>{let f=parseFloat(getComputedStyle(e).fontSize);while(e.scrollWidth>e.clientWidth+1&&f>16){f-=1;e.style.fontSize=f+'px'}})")
            ub = pg.evaluate("(()=>{const m=document.querySelector('.tb');return m?Math.round(m.getBoundingClientRect().bottom):0})()")
            if ub > hoehe - (170 if hoehe == 1350 else 330): print(f"WARNUNG {prefix}{i}: Unterkante {ub}", file=sys.stderr)
            # Inhalt (Kennzeile + Tabelle) vertikal mittig zwischen Logo und Fußzeile setzen (Daniel 01.01.2027)
            pg.evaluate("""(()=>{const q=s=>document.querySelector(s);const eb=q('.eb'),tb=q('.tb'),tp=q('.top'),ft=q('.foot');if(!eb||!tb||!tp||!ft)return;
const a=tp.getBoundingClientRect().bottom,z=ft.getBoundingClientRect().top,t0=eb.getBoundingClientRect().top,t1=tb.getBoundingClientRect().bottom;
let dy=Math.round(((a+z)/2)-((t0+t1)/2));if(dy<=0)return;dy=Math.min(dy,320);[eb,tb].forEach(e=>{e.style.transform='translateY('+dy+'px)'})})()""")
            path = os.path.join(outdir, f"{prefix}{i}.png")
            pg.screenshot(path=path); files.append(os.path.basename(path)); pg.close()
        b.close()
    return files


def reel(live, einzel, titel_tag, out):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import erklaervideo as E
    E.HOCH = True; E.W, E.H = 1080, 1920
    orig = E.folie_html
    E.CSS_HOCH += """
.rt{display:grid;gap:12px;margin-top:30px}.rr{display:flex;align-items:center;gap:20px;background:#0f1d2c;border:2px solid #1b2c40;border-radius:24px;padding:14px 26px;min-height:120px}
.rr em{font-style:normal;font-family:M;font-size:26px;color:#6f8399;width:52px;flex:none}.rr div{flex:1;font-size:37px;line-height:1.15;color:#eef3f8}
.rr small{display:block;font-family:M;font-size:27px;color:#8aa0b5;margin-top:3px}.rr b{font-family:M;font-weight:500;font-size:36px;color:#eef3f8}
.rr u{text-decoration:none;flex:none;width:68px;height:68px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:B;font-weight:800;font-size:40px;margin-left:10px}
.rr u.w{background:#2edb99;color:#0a1620}.rr u.l{background:#26364a;color:#c9d6e3;border:2px solid #3a4f68}
.rn{font-size:30px;color:#a9b8c8;margin-top:22px}
"""
    E.CSS_HOCH += f"""
html,body{{background:#07121a!important}}
body{{background:#07121a!important}}
body::before{{content:"";position:absolute;inset:0;z-index:0;background:url(file://{BGDIR}/5-totale_story-1080x1920.jpg) center/cover}}
body::after{{content:"";position:absolute;inset:0;z-index:1;background:linear-gradient(180deg,rgba(5,13,19,.92) 0%,rgba(5,13,19,.84) 30%,rgba(5,13,19,.64) 60%,rgba(5,13,19,.92) 100%)}}
.top,.main,.foot,.hook{{z-index:3}}
h1{{font-family:I!important;font-weight:600!important;letter-spacing:-.04em!important}}
h1 em{{background:linear-gradient(90deg,#2ee6a6,#4fc3f7)!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}}
.top span{{font-family:B;font-weight:800}}.top span b{{color:#2ee6a6;font-weight:800}}
.eb{{color:#2ee6a6!important}}
.bar{{background:linear-gradient(90deg,#2ee6a6,#4fc3f7)!important}}
.rr{{background:rgba(12,30,44,.95)!important;border:1px solid rgba(150,185,208,.14)!important;border-radius:16px!important}}
.rr div,.rr b,.rr u{{font-family:I!important}}.rr b,.rr u{{font-weight:600!important}}
.rr u.w{{background:#2ee6a6!important;color:#07121a!important}}
.rr u.l{{background:#1b2f40!important;border:2px solid #3a5268!important;color:#bccdd8!important}}
.rn,.sub{{color:#bccdd8!important}}
.foot{{font-size:24px!important;color:#8aa2b2!important;gap:10px}}.foot span{{white-space:nowrap}}
.end .hint{{color:#bccdd8!important}}
"""
    def fh(f, logo):
        top = f'<div class="top"><img src="{logo}"><span>Sportwetten <b>Radar</b></span></div>'
        if f["typ"] == "tabelle":
            r = "".join(f'<div class="rr"><em>{f["k0"]+i+1}</em><div>{sp}<small>{mk}</small></div><b>{q}</b><u class="{sym(st)[1]}">{sym(st)[0]}</u></div>' for i, (sp, mk, q, st) in enumerate(f["rows"]))
            return (top + f'<div class="main"><div class="eb">{f["eyebrow"]}</div><div class="rt">{r}</div>' +
                    (f'<div class="rn">{f["rest"]}</div>' if f.get("rest") else "") + f'</div><div class="foot"><span>{RECHT}</span><span>@sportwetten_radar</span></div>')
        if f["typ"] == "ende":
            return (top + '<div class="main end"><div class="eb">Sportwetten Radar</div><h1 class="k">Jeder Eintrag. <em>Jeden Tag.</em></h1>'
                    '<div class="hint">Alle Auswertungen öffentlich im Ergebnis-Kanal, Link in der Bio · 18+ · Statistische Einschätzung, keine Gewinngarantie · Glücksspiel kann süchtig machen · check-dein-spiel.de</div></div>')
        return orig(f, logo).replace("<span>18+ · Keine Gewinngarantie</span>", f"<span>{RECHT}</span>").replace("<span>sportwetten-radar.net</span>", "<span>@sportwetten_radar</span>")
    E.folie_html = fh
    folien = [{"typ": "hook", "dauer": 2.6, "text": f"Auswertung\nvom [[{titel_tag}.]]"}]
    MAXR = 8
    if live:
        ch = live[:MAXR * 3]
        for k in range(0, len(ch), MAXR):
            part = ch[k:k + MAXR]
            rest = f"Weitere {len(live)-len(ch)} Einträge im Karussell." if (k + MAXR >= len(ch) and len(live) > len(ch)) else ""
            folien.append({"typ": "tabelle", "dauer": max(4.0, 1.2 + 0.6 * len(part)), "k0": k, "rows": part,
                           "eyebrow": f"Live-Wetten · {k+1}–{k+len(part)}" if len(live) > MAXR else "Live-Wetten", "rest": rest})
    if einzel:
        folien.append({"typ": "tabelle", "dauer": max(4.0, 1.2 + 0.6 * len(einzel)), "k0": 0, "rows": einzel, "eyebrow": "Einzelspiele zum Kombinieren"})
    folien.append({"typ": "text", "dauer": 4.0, "eyebrow": "Unsere Regel", "text": "Nichts aussortiert.\nNichts nachträglich geändert."})
    folien.append({"typ": "ende", "dauer": 3.5})
    sp = {"titel": "Auswertung", "folien": folien}
    t2 = tempfile.mkdtemp(); pngs = E.render(sp, s.HOME, t2); return E.baue(sp, pngs, out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--medien", required=True); ap.add_argument("--modus", choices=["tag", "woche", "monat"], required=True)
    ap.add_argument("--datum", required=True); ap.add_argument("--out", required=True); ap.add_argument("--ohne-reel", action="store_true")
    a = ap.parse_args()
    NUM[0] = "01" if a.modus == "tag" else "02"
    sig, stand = lade(a.medien); os.makedirs(a.out, exist_ok=True)
    heute = D(a.datum)
    css = s.CSS.replace("FONTS", "file://" + os.path.join(s.HOME, "assets/fonts")) + C.BASE + C.TAB + C.WOCHE + EXTRA + EX2 + EX3 + EX4 + EX5
    man = {"modus": a.modus, "datum": a.datum, "stand": stand, "status": "ok", "fehler": []}
    if a.modus == "tag":
        tag = heute - dt.timedelta(days=1)
        live, ein = eintraege(sig, tag, tag, "live"), eintraege(sig, tag, tag, "einzel")
        # Notbremse (Entscheidung Daniel 24.11.2026): Datei tools/IG_MONEYRACE_AUS schaltet alle Money-Race-Karten ab
        notbremse = os.path.exists(os.path.join(a.medien, "tools", "IG_MONEYRACE_AUS"))
        mr = [] if notbremse else eintraege(sig, tag, tag, "moneyrace")
        if not live and not ein and not mr: man["status"] = "stopp"; man["fehler"].append(f"keine Einträge für {tag}")
        elif any(x["ergebnis"] not in STATUS_OK for x in live + ein + mr): man["status"] = "stopp"; man["fehler"].append("Einträge ohne Ergebnis")
        elif stand[:10] != a.datum: man["status"] = "stopp"; man["fehler"].append(f"signale.json Stand {stand}, erwartet {a.datum}")
        if man["status"] == "ok":
            lk = luecken(a.medien, tag, tag, notbremse)
            if lk: man["status"] = "stopp"; man["fehler"] += lk
        if man["status"] != "ok": json.dump(man, open(os.path.join(a.out, "manifest.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(man, ensure_ascii=False)); return 3
        lr, er, mrr = [zeile(x) for x in live], [zeile(x) for x in ein], [zeile(x) for x in mr]
        wt = f"{WK[tag.weekday()]} {dm(tag)}"; HW = "Alle Auswertungen im Ergebnis-Kanal. Link in der Bio."
        testtag = bool(lr) and tag < LIVE_V3_AB
        ks, ss = [], []
        nk = []
        if lr:
            ks += tabellen(f"Live-Wetten · {wt}", lr, k0_max=STORY_MAX); nk += [len(lr[i:i + STORY_MAX]) for i in range(0, len(lr), STORY_MAX)]
        if er: ks.append(einzel_seite(f"Einzelspiele · {wt}", er)); nk.append(len(er))
        nh = len(ks) - len(nk)
        ks = skal_k(ks, nk)
        if mrr: ks += mr_seiten(f"Money Race · {wt}", mrr)
        ks.append(hinweis_seite("So lesen", "Gewonnen und verloren stehen nebeneinander.",
                  mit_testhw(["Jeder Eintrag wird ausgewertet, auch die verlorenen. Nichts wird nachträglich geändert.",
                   "Ein einzelner Tag sagt wenig. Die komplette Auswertung steht im Ergebnis-Kanal, Link in der Bio."], testtag)))
        gruppen = {"live": live, "einzel": ein, "moneyrace": mr}
        abdat, abwarn = abschluss_daten(a.medien, tag, gruppen)
        man["warnungen"] = abwarn + ([] if (mrr or notbremse or mr_null_bestaetigt(a.medien, tag)) else [f"Money Race: keine Einträge für {tag} in signale.json (Betriebstag evtl. noch nicht freigegeben)"])
        if abdat: ks.append(abschluss_seite(wt, abdat))
        ns = []
        if lr:
            sl = tabellen(f"Live-Wetten · {wt}", lr, k0_max=STORY_MAX, story=True, hinweis=(TESTHW if testtag else None) if er else ((TESTHW + " " if testtag else "") + HW))
            ss += sl; ns += [len(lr[i:i + STORY_MAX]) for i in range(0, len(lr), STORY_MAX)]
        if er: ss.append(einzel_seite(f"Einzelspiele · {wt}", er, story=True, hinweis=HW)); ns.append(len(er))
        ss = skal(ss, ns)
        if not lr and (er or mrr): ss.insert(0, keine_live_seite(wt))
        if mrr: ss += mr_seiten(f"Money Race · {wt}", mrr, story=True)
        if abdat: ss.append(abschluss_seite(wt, abdat, story=True))
        man["karussell"] = render_html(ks, css, 1350, a.out, "k"); man["stories"] = render_html(ss, css, 1920, a.out, "s")
        if not a.ohne_reel and (lr or er):
            man["reel_sekunden"] = round(reel(lr, er, WT[tag.weekday()], os.path.join(a.out, "reel.mp4")), 1); man["reel"] = "reel.mp4"
        long = f"{WT[tag.weekday()]}, {tag.strftime('%d.%m.%Y')}"
        man["texte"] = {
            "instagram": f"Auswertung vom {long}: alle Einträge von {blockliste(lr, mrr)}, gewonnen wie verloren. Nichts wird aussortiert.\n\nAlle Auswertungen öffentlich im Ergebnis-Kanal. Link in der Bio.\n\n{PFLICHT}\n\n{HASH}",
            "tiktok": f"Auswertung vom {long}: alle Einträge, gewonnen wie verloren. Link in der Bio. {PFLICHT} #Fußball #Statistik",
            "youtube_titel": f"Auswertung {WK[tag.weekday()]} {dm(tag)}: alle Einträge",
            "youtube": f"Auswertung vom {long}: {'alle Live-Wetten und Einzelspiele' if lr else 'alle Einzelspiele'}, gewonnen wie verloren. Nichts wird aussortiert oder nachträglich geändert.\nAlle Auswertungen öffentlich im Ergebnis-Kanal, Link in der Kanalbeschreibung.\n\n{PFLICHT}"}
        man["anzahl"] = {"live": len(lr), "einzel": len(er), "moneyrace": len(mrr)}
    else:
        if a.modus == "woche":
            bis = heute - dt.timedelta(days=1); von = bis - dt.timedelta(days=6); eb = f"Woche {dm(von)}–{dm(bis)}"
            if von.weekday() != 0: man["status"] = "stopp"; man["fehler"].append("datum ist kein Montag")
            gruppen = [(WK[(von + dt.timedelta(days=i)).weekday()], dm(von + dt.timedelta(days=i)), von + dt.timedelta(days=i), von + dt.timedelta(days=i)) for i in range(7)]
        else:
            bis = heute - dt.timedelta(days=1); von = bis.replace(day=1); eb = f"Monatsbericht {MON[bis.month-1]}"
            gruppen = []; cur = von
            while cur <= bis:
                ende = min(cur + dt.timedelta(days=6 - cur.weekday()), bis)
                lab = f"KW {cur.isocalendar()[1]}"; gruppen.append((lab, dm(cur) if cur == ende else f"{dm(cur)}–{dm(ende)}", cur, ende)); cur = ende + dt.timedelta(days=1)
        if stand[:10] != a.datum and not os.environ.get("SKIP_STAND"): man["status"] = "stopp"; man["fehler"].append(f"signale.json Stand {stand}, erwartet {a.datum}")
        live, ein = eintraege(sig, von, bis, "live"), eintraege(sig, von, bis, "einzel")
        notbremse = os.path.exists(os.path.join(a.medien, "tools", "IG_MONEYRACE_AUS"))
        mr_all = [] if notbremse else eintraege(sig, von, bis, "moneyrace")
        mr_start = min([dt.date.fromisoformat(x["datum"]) for x in sig if x["art"] == "moneyrace"] or [bis + dt.timedelta(days=1)])
        if not (live or ein or mr_all): man["status"] = "stopp"; man["fehler"].append("keine Einträge im Zeitraum")
        if any(x["ergebnis"] not in STATUS_OK for x in live + ein + mr_all): man["status"] = "stopp"; man["fehler"].append("Einträge ohne Ergebnis")
        lk = luecken(a.medien, von, bis, notbremse)
        if lk: man["status"] = "stopp"; man["fehler"] += lk
        if man["status"] != "ok": json.dump(man, open(os.path.join(a.out, "manifest.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(man, ensure_ascii=False)); return 3
        cls = "" if a.modus == "woche" else "m"
        testwm = bool(live) and von < LIVE_V3_AB
        def kart(art, titel, big):
            r = "".join(dots_row(l, sb, [x["ergebnis"] for x in eintraege(sig, v, b2, art)]) for l, sb, v, b2 in gruppen)
            extra = '<div class="note">Bis zu fünf ausgewählte Einzelspiele pro Spieltag.</div>' if (art == "einzel" and a.modus == "monat") else ""
            kompakt = ""
            if cls == "m" and big and len(gruppen) > 4:  # ab 5 Kalenderwochen (Dezember 2026: KW 49–53 lief über): Punkte und Zeilenabstand verkleinern, sonst Überlauf
                kompakt = ("<style>.big.m .dt{gap:7px}.big.m .dt i{width:25px;height:25px}"
                           ".big.m .wr{padding:16px 24px;margin-top:10px}.big.m .wr b{font-size:28px}.big.m .wr small{font-size:21px}</style>")
            return page(titel, f'{kompakt}<div class="tb {cls} {big}">{r}{LEG}{extra}</div>')
        ks = ([kart("live", f"{eb} · Live-Wetten", "")] if live else []) + ([kart("einzel", f"{eb} · Einzelspiele", "big w2" if a.modus == "woche" else "big")] if ein else [])
        if a.modus == "woche": gr_mr = gruppen
        else:
            tage = [von + dt.timedelta(days=i) for i in range((bis - von).days + 1)]
            gr_mr = [(WK[d.weekday()], dm(d), d, d) for d in tage if d >= mr_start]
        if mr_all:
            rm = "".join(mr_dots_row(l, sb, [x["ergebnis"] for x in eintraege(sig, v, b2, "moneyrace")], b2 < mr_start) for l, sb, v, b2 in gr_mr)
            mx = max([len(eintraege(sig, v, b2, "moneyrace")) for l, sb, v, b2 in gr_mr] + [1]); pt = max(10, min(19, int(690 / mx) - 6))
            dst = f'<style>.mrp .dt i{{width:{pt}px;height:{pt}px}}.mrp .dt{{gap:6px}}</style>'
            if a.modus == "woche": ks.append(page(f"{eb} · Money Race", f'{dst}<div class="tb {cls} mrp">{rm}{LEG}</div>'))
            else:
                n = -(-len(gr_mr) // 15); per = -(-len(gr_mr) // n)
                for i in range(n):
                    tl = "".join(mr_dots_row(l, sb, [x["ergebnis"] for x in eintraege(sig, v, b2, "moneyrace")], False) for l, sb, v, b2 in gr_mr[i * per:(i + 1) * per])
                    ks.append(page(f"{eb.replace('Monatsbericht', 'Monat')} · Money Race" + (f" · {i+1}/{n}" if n > 1 else ""), f'<div class="tb mrp mt">{tl}{LEG}</div>'))
        else: man.setdefault("warnungen", []).append("Money Race: keine Einträge im Zeitraum" if not notbremse else "Money Race per Notbremse abgeschaltet")
        kopf = "Gute und schwache Tage stehen nebeneinander." if a.modus == "woche" else "Ein Monat. Jeder Tag öffentlich."
        absatz = (["Jeder Eintrag der Woche wird ausgewertet, nichts wird nachträglich geändert. Die Einzelergebnisse aller Tage stehen im Ergebnis-Kanal, Link in der Bio."] if a.modus == "woche" else
                  ["Alle Auswertungen des Monats stehen im Ergebnis-Kanal, die starken Tage wie die schwachen. Nichts wird nachträglich geändert oder gelöscht.",
                   "Ein einzelner Monat ist eine kleine Stichprobe und sagt wenig über den nächsten. Link in der Bio."])
        ks.append(hinweis_seite(eb.split(" · ")[0], kopf, mit_testhw(absatz, testwm)))
        man["karussell"] = render_html(ks, css, 1350, a.out, "k")
        # Story: Live-Karte der Woche/des Monats im Story-Format
        r = "".join(dots_row(l, sb, [x["ergebnis"] for x in eintraege(sig, v, b2, "live")]) for l, sb, v, b2 in gruppen)
        st = page(f"{eb} · Live-Wetten", f'<div class="tb {cls}">{r}{LEG}<div class="nl">{(TESTHW + " ") if testwm else ""}Alle Auswertungen im Ergebnis-Kanal. Link in der Bio.</div></div>', True)
        sts = [st] if live else []
        if ein and a.modus == "monat":  # Einzelspiele auch als Story (Daniel 15.12.2026)
            re_ = "".join(dots_row(l, sb, [x["ergebnis"] for x in eintraege(sig, v, b2, "einzel")]) for l, sb, v, b2 in gruppen)
            sts.append(page(f"{eb.replace('Monatsbericht', 'Monat')} · Einzelspiele", f'<div class="tb {cls}">{re_}{LEG}<div class="nl">Bis zu fünf ausgewählte Einzelspiele pro Spieltag. Alle Auswertungen im Ergebnis-Kanal. Link in der Bio.</div></div>', True))
        if mr_all:
            rm = "".join(mr_dots_row(l, sb, [x["ergebnis"] for x in eintraege(sig, v, b2, "moneyrace")], b2 < mr_start) for l, sb, v, b2 in gr_mr)
            if a.modus == "woche": sts.append(page(f"{eb} · Money Race", f'{dst}<div class="tb {cls} mrp">{rm}{LEG}<div class="nl">Alle Auswertungen im Ergebnis-Kanal. Link in der Bio.</div></div>', True))
            else:
                n = -(-len(gr_mr) // 15); per = -(-len(gr_mr) // n)
                for i in range(n):
                    tl = "".join(mr_dots_row(l, sb, [x["ergebnis"] for x in eintraege(sig, v, b2, "moneyrace")], False) for l, sb, v, b2 in gr_mr[i * per:(i + 1) * per])
                    sts.append(page(f"{eb.replace('Monatsbericht', 'Monat')} · Money Race" + (f" · {i+1}/{n}" if n > 1 else ""), f'<div class="tb mrp mt">{tl}{LEG}<div class="nl">Alle Auswertungen im Ergebnis-Kanal. Link in der Bio.</div></div>', True))
        man["stories"] = render_html(sts, css, 1920, a.out, "s")
        txt = (f"{eb.replace('Woche', 'Wochenauswertung')}: jeder Eintrag der Woche als Punkt, gewonnen wie verloren{' (Live-Wetten, Einzelspiele, Money Race)' if mr_all else ''}." if a.modus == "woche" else
               f"Monatsbericht {MON[bis.month-1]} {bis.year}: jeder Eintrag des Monats als Punkt, gewonnen wie verloren{' (Live-Wetten, Einzelspiele, Money Race)' if mr_all else ''}.")
        man["texte"] = {"instagram": f"{txt}\n\nAlle Auswertungen öffentlich im Ergebnis-Kanal. Link in der Bio.\n\n{PFLICHT}\n\n{HASH}"}
    json.dump(man, open(os.path.join(a.out, "manifest.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(man, ensure_ascii=False)); return 0


if __name__ == "__main__":
    sys.exit(main())
