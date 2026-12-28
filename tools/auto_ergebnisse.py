#!/usr/bin/env python3
"""Automatik Sportwetten Radar: liest daten/ergebnisse.json (vom Bot), prüft die Zahlen,
aktualisiert den Homepage-Trackrecord (trackrecord-daten.js), erzeugt Monatsbericht-Seiten
und baut die Grafiken für X.

Aufruf:  python3 auto_ergebnisse.py --medien /home/claude/medien --homepage /home/claude/sportwetten-radar.net [--modus woche|monat] [--trocken]
Ausgabe: JSON-Zusammenfassung auf stdout (status ok|stopp, fehler[], aenderungen[], grafiken[]).
Bei status "stopp" wird NICHTS geschrieben.
Commit/Push und das Einplanen in Metricool übernimmt die Claude-Sitzung.
"""
import argparse, datetime as dt, json, math, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v3_nachrechnung

TOL = 0.15  # Toleranz Gewinn vs. Rendite x Wetten / 100 (Rundung)
JAHR_MIN_WETTEN = 100  # Jahreskurve erst ab dieser Zahl gewerteter Live-Wetten
# Rendite/Einsätze werden seit 14.12.2026 nirgends mehr ausgewiesen (auch nicht im Mitgliederkanal).
# Die Felder gewinn/rendite in ergebnisse.json bleiben bestehen, dürfen aber nie angezeigt oder weitergegeben werden.
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August",
          "September", "Oktober", "November", "Dezember"]


def d(s):
    return dt.date.fromisoformat(s)


def de(n, k=1):
    return f"{abs(n):,.{k}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def signed(n, k=1):
    return ("+" if n > 0 else "−" if n < 0 else "") + de(n, k)


# ---------------------------------------------------------------- Durchschnittsquote
# Ø-Quote = Durchschnitt der Quoten ALLER gesetzten Live-Wetten des Zeitraums (nicht nur der gewonnenen).
# Quelle in dieser Reihenfolge: (1) Feld live.quote in ergebnisse.json (vom Bot), (2) Einzelquoten in daten/signale.json,
# aber nur, wenn dort alle Wetten des Zeitraums vorliegen (Anzahl stimmt mit ergebnisse.json überein). Sonst None (nicht anzeigen).
_SIG = {}


def lade_signale(medien):
    p = os.path.join(medien, "daten/signale.json")
    _SIG.clear()
    if not os.path.exists(p):
        return
    for x in json.load(open(p, encoding="utf-8")).get("signale", []):
        if x.get("art") == "live" and x.get("ergebnis") in ("gewonnen", "verloren") and isinstance(x.get("quote"), (int, float)):
            _SIG.setdefault(x["datum"], []).append(x["quote"])


def quote_tag(t):
    q = t.get("live", {}).get("quote")
    if isinstance(q, (int, float)):
        return q, t["live"]["wetten"]
    qs = _SIG.get(t["datum"], [])
    if t["live"]["wetten"] == 0:
        return None, 0
    if len(qs) == t["live"]["wetten"]:
        return sum(qs) / len(qs), len(qs)
    return None, t["live"]["wetten"]


def quote_zeitraum(data, von, bis):
    """Gewichteter Durchschnitt über alle Tage von..bis (ISO-Strings); None, wenn für einen Tag mit Wetten die Quote fehlt."""
    n = 0
    summe = 0.0
    for t in data.get("tage", []):
        if von <= t["datum"] <= bis and t["live"]["wetten"] > 0:
            q, w = quote_tag(t)
            if q is None:
                return None
            summe += q * w
            n += w
    return round(summe / n, 2) if n else None


def quote_block(data, b, von, bis):
    q = b.get("live", {}).get("quote")
    if isinstance(q, (int, float)):
        return round(q, 2)
    return quote_zeitraum(data, von, bis)


def mehrheitsmonat(von):
    tage = [von + dt.timedelta(days=i) for i in range(7)]
    zaehl = {}
    for t in tage:
        zaehl[t.strftime("%Y-%m")] = zaehl.get(t.strftime("%Y-%m"), 0) + 1
    return max(zaehl, key=zaehl.get)


# ---------------------------------------------------------------- Prüfung
def pruefe_block(name, b, fehler, voll=False):
    L, E = b.get("live", {}), b.get("einzelspiele", {})
    for k in ("wetten", "treffer", "rendite"):
        if not isinstance(L.get(k), (int, float)):
            fehler.append(f"{name}: live.{k} fehlt")
            return
    for k in ("tipps", "treffer"):
        if not isinstance(E.get(k), int):
            fehler.append(f"{name}: einzelspiele.{k} fehlt")
    if not (0 <= L["treffer"] <= L["wetten"]):
        fehler.append(f"{name}: Treffer {L['treffer']} > Wetten {L['wetten']}")
    if E.get("tipps") is not None and not (0 <= E.get("treffer", 0) <= E["tipps"]):
        fehler.append(f"{name}: Einzelspiele Treffer > Tipps")
    if abs(L["rendite"]) > 100:
        fehler.append(f"{name}: Rendite {L['rendite']} unplausibel")
    if L["wetten"] == 0 and L["rendite"] != 0:
        fehler.append(f"{name}: Rendite ohne Wetten")
    if isinstance(L.get("gewinn"), (int, float)):
        soll = L["rendite"] * L["wetten"] / 100
        if abs(soll - L["gewinn"]) > TOL + 0.0005 * L["wetten"]:
            fehler.append(f"{name}: Gewinn {L['gewinn']} passt nicht zu Rendite×Wetten ({soll:.2f})")
    if voll:
        for k in ("verlustserie", "rueckgang", "besterTag", "schlechtesterTag"):
            if not isinstance(L.get(k), (int, float)):
                fehler.append(f"{name}: live.{k} fehlt")


# Money-Race-Quotenbereich je Bot-Version, geprüft wird der Tages-Ø der Quote. Gültig-ab = Tag (Betriebstag).
#   2011a/2111b ab 20.11.: 1,25 bis <2,00 | 1412b ab 14.12.: 1,15 bis <1,40
#   1512a (Mindestquote 1,20): Upload am 15.12., Uhrzeit nicht belegt -> 15.12. noch mit 1,15 (Übergangstag), 1,20 ab 16.12.
MR_QUOTEN = [("0000-00-00", 1.25, 2.00), ("2026-12-14", 1.15, 1.40), ("2026-12-16", 1.20, 1.40)]


def mr_quotenbereich(tag):
    qmin, qmax = MR_QUOTEN[0][1:]
    for ab, lo, hi in MR_QUOTEN:
        if tag >= ab:
            qmin, qmax = lo, hi
    return qmin, qmax


def pruefe_mr(data, fehler):
    """Money-Race-Block: Plausibilität und Summenprobe (Tage ergeben Woche und Monat, ab 'ab' angeschnitten)."""
    tmr = {t["datum"]: t["moneyrace"] for t in data.get("tage", []) if isinstance(t.get("moneyrace"), dict)}
    if len({m.get("basis") for m in tmr.values()}) > 1:
        fehler.append("moneyrace: Tage mit gemischter Zählbasis (Kalendertag und Betriebstag) — Umstellung noch nicht vollständig")
    for tag, m in tmr.items():
        if not (isinstance(m.get("tipps"), int) and isinstance(m.get("treffer"), int) and 0 <= m["treffer"] <= m["tipps"]):
            fehler.append(f"Tag {tag}: moneyrace tipps/treffer unplausibel")
        # Quotenbereich je Bot-Version (MR_QUOTEN, Gültig-ab-Tabelle; bei Bot-Regeländerung hier eine Zeile ergänzen)
        qmin, qmax = mr_quotenbereich(tag)
        if m.get("tipps", 0) > 0 and not (qmin <= m.get("quote", 0) < qmax):
            fehler.append(f"Tag {tag}: moneyrace quote {m.get('quote')} außerhalb {qmin:.2f} bis <{qmax:.2f}".replace(".", ","))
    tl_ = sorted(tmr)
    for bj in data.get("jahre", []):
        if not tl_ or bj.get("bis") != tl_[-1]:
            continue  # Jahresblock und Tageseinträge werden gleichzeitig fortgeschrieben; bei Versatz nicht prüfen
        sel = [tmr[x] for x in tmr if x[:4] == str(bj.get("jahr")) and bj.get("ab", "") <= x <= bj["bis"]]
        for k in ("tipps", "treffer", "abgebrochen"):
            if k in bj and sum(t.get(k, 0) for t in sel) != bj[k]:
                fehler.append(f"Jahr {bj.get('jahr')}: Summe Tage moneyrace.{k}={sum(t.get(k, 0) for t in sel)} ≠ Jahresblock {bj[k]}")
        if sel and isinstance(bj.get("verlustserie"), int) and bj["verlustserie"] < max(t.get("verlustserie", 0) for t in sel):
            fehler.append(f"Jahr {bj.get('jahr')}: Verlustserie {bj['verlustserie']} kleiner als größte Tages-Serie")
    for name, b in [("Woche " + w["von"], w) for w in data.get("wochen", [])] + [("Monat " + m["monat"], m) for m in data.get("monate", [])]:
        m = b.get("moneyrace")
        if not isinstance(m, dict):
            continue
        von, bis = zeitraum(b)
        von = max(von, m.get("ab", von))
        if "monat" in b and "von" not in b:
            bis = b["monat"] + "-31"
        tl = [tmr[x] for x in tmr if von <= x <= bis]
        for k in ("tipps", "treffer", "abgebrochen"):
            if k in m and sum(t.get(k, 0) for t in tl) != m[k]:
                fehler.append(f"{name}: Summe Tage moneyrace.{k}={sum(t.get(k, 0) for t in tl)} ≠ {m[k]}")


def pruefe(data):
    fehler = []
    if data.get("version") != 1:
        fehler.append("version != 1")
    tage = {t["datum"]: t for t in data.get("tage", [])}
    for t in tage.values():
        pruefe_block("Tag " + t["datum"], t, fehler)
    pruefe_mr(data, fehler)
    prev = None
    for t in sorted(data.get("tage", []), key=lambda x: x["datum"]):
        z = seit_start(t)
        if z is None:
            continue
        n = "Tag " + t["datum"] + " seitStart"
        if not all(isinstance(z.get(k), (int, float)) for k in ("wetten", "treffer", "rendite", "gewinn")):
            fehler.append(n + ": Felder fehlen")
            prev = None
            continue
        if z["wetten"] and abs(z["gewinn"] / z["wetten"] * 100 - z["rendite"]) > 0.15 + 5.0 / z["wetten"]:
            fehler.append(n + f": Rendite {z['rendite']} passt nicht zu Gewinn/Wetten")
        if prev is not None and isinstance(t.get("live", {}).get("gewinn"), (int, float)):
            if abs((z["gewinn"] - prev["gewinn"]) - t["live"]["gewinn"]) > TOL:
                fehler.append(n + f": Änderung seit Start {z['gewinn'] - prev['gewinn']:.1f} ≠ Tagesgewinn {t['live']['gewinn']}")
            if z["wetten"] - prev["wetten"] != t["live"]["wetten"]:
                fehler.append(n + ": Wetten seit Start passen nicht zur Summe der Tage")
        prev = z
    for w in data.get("wochen", []):
        n = f"Woche {w.get('von')}–{w.get('bis')}"
        try:
            von, bis = d(w["von"]), d(w["bis"])
        except Exception:
            fehler.append(n + ": Datum fehlt")
            continue
        if von.weekday() != 0 or (bis - von).days != 6:
            fehler.append(n + ": keine volle Woche Mo–So")
        if w.get("monat") != mehrheitsmonat(von):
            fehler.append(n + f": monat {w.get('monat')} statt {mehrheitsmonat(von)} (Mehrheitsregel)")
        pruefe_block(n, w, fehler, voll=False)
        # Summe der Tage = Woche (wenn alle 7 Tage vorliegen)
        tl = [tage.get((von + dt.timedelta(days=i)).isoformat()) for i in range(7)]
        if all(tl):
            for k in ("wetten", "treffer"):
                s = sum(t["live"][k] for t in tl)
                if s != w["live"][k]:
                    fehler.append(n + f": Summe Tage live.{k}={s} ≠ Woche {w['live'][k]}")
            for k in ("tipps", "treffer"):
                s = sum(t["einzelspiele"][k] for t in tl)
                if s != w["einzelspiele"][k]:
                    fehler.append(n + f": Summe Tage einzelspiele.{k}={s} ≠ Woche {w['einzelspiele'][k]}")
    for m in data.get("monate", []):
        n = "Monat " + m.get("monat", "?")
        pruefe_block(n, m, fehler, voll=True)
        y, mo = map(int, m["monat"].split("-"))
        erster = dt.date(y, mo, 1)
        letzter = (dt.date(y + (mo == 12), mo % 12 + 1, 1) - dt.timedelta(days=1))
        tl = [tage.get((erster + dt.timedelta(days=i)).isoformat()) for i in range((letzter - erster).days + 1)]
        if all(tl):
            s = sum(t["live"]["wetten"] for t in tl)
            if s != m["live"]["wetten"]:
                fehler.append(n + f": Summe Tage live.wetten={s} ≠ Monat {m['live']['wetten']}")
    return fehler


# ---------------------------------------------------------------- Homepage-Daten
def lade_homepage(hp):
    out = subprocess.run(["node", "-e",
        "global.window={};require(process.argv[1]);console.log(JSON.stringify({m:window.TRACKRECORD,w:window.TRACKRECORD_WOCHEN||[],h:window.TRACKRECORD_WOCHEN_HINWEIS||'',t:window.TRACKRECORD_TAGE||[],j:window.TRACKRECORD_JAHRE||[],et:window.TRACKRECORD_EINZEL_TAGE||[],ej:window.TRACKRECORD_EINZEL_JAHRE||[],mt:window.TRACKRECORD_MR_TAGE||[],mj:window.TRACKRECORD_MR_JAHRE||[]}))",
        os.path.abspath(os.path.join(hp, "trackrecord-daten.js"))], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def js_block(o, ind="  "):
    """Objekt im Stil von trackrecord-daten.js (Schlüssel ohne Anführungszeichen)."""
    s = json.dumps(o, ensure_ascii=False, indent=2)
    s = re.sub(r'"([a-zA-Z_]+)":', r"\1:", s)
    return "\n".join(ind + z for z in s.splitlines())


# Die eine Fußnote (Daniel, 02.11.2026). Sie erscheint nur, wo Tage vor dem 11.10.2026 enthalten sind
# (Erkennung ausschließlich über das Feld "rueckrechnung" in ergebnisse.json, das Feld selbst wird nie angezeigt).
FUSSNOTE_TEXT = "* {a}–{b}: nachträglich berechnet, nicht live verschickt."


def fussnote(data, von=None, bis=None):
    """Die eine Fußnote, mit Zeitraum aus den Tagen mit rueckrechnung=true (nur Logik, das Feld wird nie angezeigt)."""
    tl = [t["datum"] for t in data.get("tage", []) if t.get("rueckrechnung") and (von is None or von <= t["datum"] <= bis)]
    if not tl:
        return None
    im_zeitraum = [t for t in data.get("tage", []) if von is None or von <= t["datum"] <= bis]
    if len(tl) == len(im_zeitraum):  # komplett nachgerechnet (z. B. September): ganzen Zeitraum nennen
        tl = [t["datum"] for t in data.get("tage", []) if t.get("rueckrechnung")]
    a, b = max(min(tl), v3_nachrechnung.AB), v3_nachrechnung.BIS
    f = lambda x: f"{x[8:10]}.{x[5:7]}."
    return FUSSNOTE_TEXT.format(a=f(a), b=f(b))
PFLICHT = "Verlustserien gehören dazu."
QUOTE_DEF = "Ø-Quote: Durchschnitt der Quoten aller gesetzten Live-Wetten im Zeitraum."


# Herkunft je Tag (Daniel, 28.12.2026): Feld "quelle" = nachtraeglich | mitschrift | live (ersetzt "rueckrechnung").
QUELLEN = ("nachtraeglich", "mitschrift", "live")
QUELLE_TEXT = {"nachtraeglich": "Nachträglich berechnet. Die Regeln wurden auf diesen Daten entwickelt. Diese Wetten wurden so nicht versendet.",
               "mitschrift": "In Echtzeit festgehalten, überwiegend nicht als Tipp versendet.",
               "live": "Live versendet."}


def neues_format(data):
    return any("quelle" in t for t in data.get("tage", []))


def bereite_quellen(data):
    """Neues Format: alte Logik-Felder ableiten. Fehlt bei einem Tag die Quelle, wird abgebrochen (lieber Stopp als falsche Kennzeichnung)."""
    for t in data.get("tage", []):
        if t.get("quelle") not in QUELLEN:
            raise SystemExit(f"Tag {t.get('datum')}: Feld quelle fehlt oder ist unbekannt")
        t["rueckrechnung"] = t["quelle"] == "nachtraeglich"
        t.setdefault("rueckrechnung_einzel", t["datum"] <= "2026-10-10")
    for b in data.get("monate", []) + data.get("wochen", []):
        von, bis = zeitraum(b)
        b["rueckrechnung"] = any(t["rueckrechnung"] for t in data["tage"] if von <= t["datum"] <= bis)
    return data


def teile(data, von, bis):
    """Zahlen je Herkunft im Zeitraum (nur neues Format)."""
    out = []
    for q in QUELLEN:
        tl = sorted((t for t in data.get("tage", []) if t.get("quelle") == q and von <= t["datum"] <= bis and t["live"]["wetten"] > 0),
                    key=lambda t: t["datum"])
        if not tl:
            continue
        e = {"q": q, "von": tl[0]["datum"], "bis": tl[-1]["datum"], "wetten": sum(t["live"]["wetten"] for t in tl),
             "treffer": sum(t["live"]["treffer"] for t in tl)}
        qq = quote_zeitraum({"tage": tl}, e["von"], e["bis"])
        if qq is not None:
            e["quote"] = qq
        out.append(e)
    return out


def seit_start(t):
    """Block "seit Start" eines Tages (Feldname im erweiterten JSON: seitStart)."""
    return t.get("seitStart") or t.get("seit_start") or t.get("seitstart")


ALT_FELDER = ("rendite", "gewinn", "rueckgang", "besterTag", "schlechtesterTag")  # werden für Monate/Wochen nicht mehr veröffentlicht


def zeitraum(b):
    if "monat" in b and "von" not in b:
        return b["monat"] + "-01", b["monat"] + "-31"
    return b["von"], b["bis"]


MR_FELDER = ("basis", "tipps", "treffer", "quote", "verlustserie", "abgebrochen", "serien", "ab")


def mr_oeffentlich(b):
    """Money-Race-Block für die Homepage: nur Zahlen, die auch in den Telegram-Kanälen stehen (keine Euro, keine Rendite, kein Step-Verlauf)."""
    m = b.get("moneyrace")
    if not isinstance(m, dict):
        return None
    return {k: m[k] for k in MR_FELDER if k in m}


def homepage_eintrag(b, data):
    L, E = b["live"], b["einzelspiele"]
    live = {"wetten": L["wetten"], "treffer": L["treffer"]}
    q = quote_block(data, b, *zeitraum(b))
    if q is not None:
        live["quote"] = q
    if "verlustserie" in L:
        live["verlustserie"] = L["verlustserie"]
    e = {}
    if "monat" in b:
        e["monat"] = b["monat"]
    if "von" in b:
        e["von"], e["bis"] = b["von"], b["bis"]
    if b.get("rueckrechnung"):
        e["rueckrechnung"] = True
    e["live"] = live
    if neues_format(data):
        e["teile"] = teile(data, *zeitraum(b))
    e["einzelspiele"] = {"tipps": E["tipps"], "treffer": E["treffer"]}
    mr = mr_oeffentlich(b)
    if mr:
        e["moneyrace"] = mr
    return e


def mr_basis(e):
    """Zählbasis des Money-Race-Blocks. Alte Einträge ohne Feld wurden im Kalendertag gezählt (bis Bot 2411d)."""
    return (e.get("moneyrace") or {}).get("basis", "kalendertag")


def gleich(a, b):
    """Vergleicht Homepage-Eintrag mit Bot-Eintrag auf den Kernzahlen."""
    for k in ("wetten", "treffer"):
        if a["live"].get(k) != b["live"].get(k):
            return False
    if a.get("moneyrace") and b.get("moneyrace") and mr_basis(a) == mr_basis(b):
        for k in ("tipps", "treffer"):
            if a["moneyrace"].get(k) != b["moneyrace"].get(k):
                return False
    return a["einzelspiele"] == {"tipps": b["einzelspiele"]["tipps"], "treffer": b["einzelspiele"]["treffer"]}


def ergaenze(alt, neu, data):
    """Bereinigt alte Felder (Einsätze/Rendite je Monat/Woche) und ergänzt Ø-Quote und Verlustserie, nie vorhandene Werte überschreiben."""
    geaendert = False
    mr = mr_oeffentlich(neu)
    if mr and ("moneyrace" not in alt or mr_basis(alt) != mr_basis(neu)):
        # einmalige Ausnahme (Daniel/Code 3, 24.11.2026): Money Race wechselt vom Kalendertag auf den Betriebstag, die Historie wird neu berechnet
        alt["moneyrace"] = mr
        geaendert = True
    for k in ALT_FELDER:
        if k in alt["live"]:
            del alt["live"][k]
            geaendert = True
    if "verlustserie" in neu["live"] and "verlustserie" not in alt["live"]:
        alt["live"]["verlustserie"] = neu["live"]["verlustserie"]
        geaendert = True
    q = quote_block(data, neu, *zeitraum(neu))
    if q is not None and alt["live"].get("quote") != q:
        alt["live"]["quote"] = q
        geaendert = True
    return geaendert


KURVE_AB_WETTEN = 20  # die Trefferquoten-Kurve beginnt erst, wenn das Jahr 20 Live-Wetten hat (davor springt sie zu stark)
X_GRAFIKEN = False  # X-Konto gelöscht (10.11.2026); True nur, wenn Grafiken wieder gebraucht werden


def baue_jahre(data):
    """Kurve (kumulierte Trefferquote in % je Tag, je Kalenderjahr neu beginnend) und Jahresblöcke aus ergebnisse.json.
    Einsätze/Rendite und Kurve eines Jahres werden erst veröffentlicht, wenn das Jahr JAHR_MIN_WETTEN gewertete Live-Wetten hat.
    Gibt (None, None) zurück, solange das erweiterte JSON (Tage mit seitStart) fehlt."""
    tl = sorted(data.get("tage", []), key=lambda x: x["datum"])
    if not tl or not all(isinstance(seit_start(t), dict) and isinstance(seit_start(t).get("gewinn"), (int, float)) for t in tl):
        return None, None
    kurve, jahre = [], []
    for jahr in sorted({t["datum"][:4] for t in tl}):
        tj = [t for t in tl if t["datum"][:4] == jahr]
        vor = [t for t in tl if t["datum"][:4] < jahr]
        v = seit_start(vor[-1]) if vor else {"wetten": 0, "treffer": 0, "gewinn": 0.0}
        z = seit_start(tj[-1])
        w, tr, g = z["wetten"] - v["wetten"], z["treffer"] - v["treffer"], round(z["gewinn"] - v["gewinn"], 1)
        frei = w >= JAHR_MIN_WETTEN
        rendite = z["rendite"] if not vor else (round(g / w * 100, 1) if w else 0.0)
        erster = next((t["datum"] for t in tj if t["live"]["wetten"] > 0), tj[0]["datum"])  # Jahr beginnt mit dem ersten Tag mit Live-Wetten
        j = {"jahr": int(jahr), "ab": erster, "stand": tj[-1]["datum"], "wetten": w, "treffer": tr}
        q = quote_zeitraum(data, tj[0]["datum"], tj[-1]["datum"])
        if q is not None:
            j["quote"] = q
        j["gewinn"] = g if frei else None
        j["rendite"] = rendite if frei else None
        j["rueckrechnung"] = any(t.get("rueckrechnung") for t in tj)
        if neues_format(data):
            j["teile"] = teile(data, tj[0]["datum"], tj[-1]["datum"])
        jahre.append(j)
        if frei:
            for t in tj:
                zt = seit_start(t)
                wt, tt = zt["wetten"] - v["wetten"], zt["treffer"] - v["treffer"]
                if wt >= KURVE_AB_WETTEN:
                    p = {"d": t["datum"], "q": round(tt / wt * 100, 1), "rr": bool(t.get("rueckrechnung"))}
                    if t.get("quelle"):
                        p["s"] = t["quelle"]
                    kurve.append(p)
    return kurve, jahre


EINZEL_MIN_TIPPS = 100  # Einzelspiel-Kurve (Trefferquote) erst ab so vielen Tipps im Jahr, Beginn ab KURVE_AB_WETTEN


def baue_einzel(data):
    """Einzelspiele zum Kombinieren (Daniel, 14.11.2026): kumulierte Trefferquote je Tag, je Kalenderjahr neu beginnend,
    gleiche Schwellen wie bei den Live-Wetten (Beginn ab 20, Veröffentlichung ab 100 Tipps im Jahr). Keine Quote, kein Break-even."""
    tl = sorted(data.get("tage", []), key=lambda x: x["datum"])
    kurve, jahre = [], []
    for jahr in sorted({t["datum"][:4] for t in tl}):
        tj = [t for t in tl if t["datum"][:4] == jahr]
        tipps = sum(t["einzelspiele"]["tipps"] for t in tj)
        treffer = sum(t["einzelspiele"]["treffer"] for t in tj)
        if tipps < EINZEL_MIN_TIPPS:
            continue
        ersten = next((t["datum"] for t in tj if t["einzelspiele"]["tipps"] > 0), tj[0]["datum"])
        jahre.append({"jahr": int(jahr), "ab": ersten, "stand": tj[-1]["datum"], "tipps": tipps, "treffer": treffer,
                      "rueckrechnung": any(t.get("rueckrechnung_einzel", t.get("rueckrechnung")) for t in tj)})
        ct = cr = 0
        for t in tj:
            ct += t["einzelspiele"]["tipps"]
            cr += t["einzelspiele"]["treffer"]
            if ct >= KURVE_AB_WETTEN:
                kurve.append({"d": t["datum"], "q": round(cr / ct * 100, 1), "rr": bool(t.get("rueckrechnung_einzel", t.get("rueckrechnung")))})
    return kurve, jahre


MR_MIN_TIPPS = 100  # Jahresblock und Kurve erst ab 100 Money-Race-Tipps im Kalenderjahr (Daniel, 24.11.2026); Kurve beginnt ab 20


def baue_mr(data):
    """Money Race: kumulierte Trefferquote je Tag (Kalendertag), je Kalenderjahr neu beginnend. Jahr: Tipps, Treffer, Ø-Quote
    (Ø der Tagesquoten, gewichtet mit den Tipps). Keine Euro, keine Rendite, kein Step-Verlauf."""
    tl = sorted((t for t in data.get("tage", []) if isinstance(t.get("moneyrace"), dict)), key=lambda x: x["datum"])
    kurve, jahre = [], []
    for jahr in sorted({t["datum"][:4] for t in tl}):
        tj = [t for t in tl if t["datum"][:4] == jahr]
        tipps = sum(t["moneyrace"]["tipps"] for t in tj)
        treffer = sum(t["moneyrace"]["treffer"] for t in tj)
        if tipps < MR_MIN_TIPPS:
            continue
        qs = sum(t["moneyrace"].get("quote", 0) * t["moneyrace"]["tipps"] for t in tj)
        ersten = next((t["datum"] for t in tj if t["moneyrace"]["tipps"] > 0), tj[0]["datum"])
        eintrag = {"jahr": int(jahr), "ab": ersten, "stand": tj[-1]["datum"], "tipps": tipps, "treffer": treffer,
                   "quote": round(qs / tipps, 2)}
        # Längste Verlustserie über Tagesgrenzen: nur der Jahresblock des Bots kennt sie (nicht aus Tageswerten ableitbar)
        bj = next((x for x in data.get("jahre", []) if str(x.get("jahr")) == jahr and x.get("bis") == tj[-1]["datum"]), None)
        if bj and isinstance(bj.get("verlustserie"), int):
            eintrag["verlustserie"] = bj["verlustserie"]
        jahre.append(eintrag)
        ct = cr = 0
        for t in tj:
            ct += t["moneyrace"]["tipps"]
            cr += t["moneyrace"]["treffer"]
            if ct >= KURVE_AB_WETTEN:
                kurve.append({"d": t["datum"], "q": round(cr / ct * 100, 1)})
    return kurve, jahre


def jahre_homepage(jahre):
    """Jahresblöcke für die Homepage: ohne Einsätze und Rendite (die gibt es nirgends)."""
    return [{k: v for k, v in j.items() if k not in ("gewinn", "rendite")} for j in jahre]


KOPF = """/* =====================================================================
   TRACKRECORD-DATEN  —  wird von tools/auto_ergebnisse.py aus daten/ergebnisse.json
   (und daten/signale.json für die Ø-Quote) geschrieben. Nicht von Hand ändern.

   Anzeige-Regeln (Daniel, 06.11.2026):
   - Tage, Wochen, Monate: Wetten, Treffer (mit Prozent) und Ø-Quote. KEINE Einsätze, KEINE Rendite.
   - Einsätze und Rendite stehen nirgends (seit 14.12.2026 auch nicht im Mitgliederkanal); Jahr zusätzlich mit Break-even = 1 ÷ Ø-Quote.
   - Jahreskurve: kumulierte Trefferquote je Tag, erst ab 100 Live-Wetten im Jahr, Beginn ab 20 Wetten (Entscheidung 09.11.2026).
   - Ø-Quote = Durchschnitt der Quoten aller gesetzten Live-Wetten des Zeitraums.
   - Einzelspiele (Daniel, 14.11.2026): eigene Kurve der kumulierten Trefferquote (ohne Quote), gleiche Schwellen (Beginn ab 20, Veröffentlichung ab 100 Tipps im Jahr).
   ===================================================================== */

"""


def schreibe_homepage(hp, monate, wochen, hinweis, kurve=None, jahre=None, e_kurve=None, e_jahre=None, m_kurve=None, m_jahre=None):
    p = os.path.join(hp, "trackrecord-daten.js")
    mon = ",\n\n".join(js_block(x) for x in sorted(monate, key=lambda x: x["monat"], reverse=True))
    wo = ",\n".join(js_block(x) for x in sorted(wochen, key=lambda x: x["von"]))
    neu = (KOPF + "window.TRACKRECORD = [\n\n" + mon + "\n\n];\n\n"
           "/* Wochen (Mo–So). Der Monat ist der Mehrheitsmonat der Woche. */\n"
           "window.TRACKRECORD_WOCHEN = [\n" + wo + "\n];\n\n"
           "/* Hinweis, wenn für einen Monat keine Wochenwerte angezeigt werden können. */\n"
           "window.TRACKRECORD_WOCHEN_HINWEIS = " + json.dumps(hinweis, ensure_ascii=False) + ";\n\n"
           "/* Kurve: kumulierte Trefferquote in % je Tag, je Kalenderjahr neu beginnend (d = Datum, q = Stand am Tagesende, rr = nur Logik für Fußnote/Hinterlegung).\n"
           "   Ein Jahr erscheint erst ab 100 Live-Wetten. */\n"
           "window.TRACKRECORD_TAGE = [\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in (kurve or [])) + "\n];\n\n"
           "/* Kalenderjahre: Wetten, Treffer, Ø-Quote; keine Einsätze/Rendite. */\n"
           "window.TRACKRECORD_JAHRE = [\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in (jahre or [])) + "\n];\n\n"
           "/* Einzelspiele zum Kombinieren: kumulierte Trefferquote je Tag (ohne Quote) und Kalenderjahre (Tipps, Treffer). Ein Jahr erscheint erst ab 100 Tipps. */\n"
           "window.TRACKRECORD_EINZEL_TAGE = [\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in (e_kurve or [])) + "\n];\n"
           "window.TRACKRECORD_EINZEL_JAHRE = [\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in (e_jahre or [])) + "\n];\n\n"
           "/* Money Race (Kalendertag): kumulierte Trefferquote je Tag und Kalenderjahre (Tipps, Treffer, Ø-Quote). Ein Jahr erscheint erst ab 100 Tipps. Keine Euro, keine Rendite. */\n"
           "window.TRACKRECORD_MR_TAGE = [\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in (m_kurve or [])) + "\n];\n"
           "window.TRACKRECORD_MR_JAHRE = [\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in (m_jahre or [])) + "\n];\n")
    open(p, "w", encoding="utf-8").write(neu)


# ---------------------------------------------------------------- Grafik für X
def zeilen(L, quote=None, klein=False, stern=""):
    """Tag/Woche/Monat (Daniel, 06.11.2026): "n von m Treffer", Trefferquote, Ø-Quote. Keine Einsätze, keine Rendite."""
    c = "z s" if klein else "z"
    if L["wetten"] == 0:
        return f'<div class="{c}">Keine Live-Wetten</div>'
    q = L["treffer"] / L["wetten"] * 100
    out = (f'<div class="{c} lead"><b>{L["treffer"]} von {L["wetten"]}</b> Treffer{stern}</div>'
           f'<div class="{c}">Trefferquote <b>{de(q)} %</b></div>')
    if quote:
        out += f'<div class="{c}">Ø-Quote <b>{de(quote, 2)}</b></div>'
    return out


def jahr_card(J, stern=""):
    """Jahresübersicht: Treffer, Ø-Quote, Break-even. Keine Einsätze, keine Rendite."""
    ab = "" if J["ab"][5:] == "01-01" else f" · ab {J['ab'][8:10]}.{J['ab'][5:7]}."
    q = J["treffer"] / J["wetten"] * 100 if J["wetten"] else 0
    z = f'<div class="z s"><b>{J["treffer"]} von {J["wetten"]}</b> Treffer ({de(q)} %)</div>'
    if J.get("quote"):
        z += f'<div class="z s">Ø-Quote <b>{de(J["quote"], 2)}</b></div>'
    if J.get("breakeven"):
        z += f'<div class="z s">Break-even <b>{de(J["breakeven"])} %</b>{stern}</div>'
    return f'<div class="card"><div class="ct">Jahr {J["jahr"]}{ab}</div>{z}</div>'


def grafik(b, titel, kicker, ziel, hp, jahr=None, fuss_text=None, quote=None):
    L, E = b["live"], b["einzelspiele"]
    eq = E["treffer"] / E["tipps"] * 100 if E["tipps"] else 0
    f = "file://" + os.path.join(os.path.abspath(hp), "assets/fonts/")
    logo = "file://" + os.path.join(os.path.abspath(hp), "assets/logo-icon.png")
    fuss = f'<div class="rr">{fuss_text}</div>' if fuss_text else ""
    stern_live = "*" if (fuss_text and b.get("rueckrechnung")) else ""
    stern_jahr = "*" if (fuss_text and jahr and jahr.get("rueckrechnung")) else ""
    jahr_html = jahr_card(jahr, stern_jahr) if jahr else ""
    einzel = (f'<div class="card"><div class="ct">Einzelspiele zum Kombinieren</div>'
              f'<div class="z s"><b>{E["treffer"]}</b> von {E["tipps"]} Tipps getroffen ({de(eq)} %)</div></div>') if E["tipps"] else ""
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:B;font-weight:800;src:url({f}baloo-2-latin-800-normal.woff2)}}
@font-face{{font-family:B;font-weight:700;src:url({f}baloo-2-latin-700-normal.woff2)}}
@font-face{{font-family:I;font-weight:500;src:url({f}inter-latin-500-normal.woff2)}}
@font-face{{font-family:I;font-weight:700;src:url({f}inter-latin-700-normal.woff2)}}
@font-face{{font-family:M;font-weight:500;src:url({f}ibm-plex-mono-latin-500-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}
body{{width:1080px;height:1350px;background:#0a1620;color:#eef4f8;font-family:I;padding:70px 84px;position:relative;
background-image:linear-gradient(#0f2232 1px,transparent 1px),linear-gradient(90deg,#0f2232 1px,transparent 1px);background-size:120px 120px}}
.top{{display:flex;align-items:center;gap:18px;font-family:B;font-weight:700;font-size:38px}}
.top img{{width:64px;height:64px}} .top span{{color:#2ee6a6}}
.k{{font-family:M;font-size:24px;letter-spacing:.14em;color:#2ee6a6;text-transform:uppercase;margin-top:50px}}
h1{{font-family:B;font-weight:800;font-size:88px;line-height:1.02;margin-top:10px}}
.card{{background:#0f1f30;border:1px solid #1e3448;border-radius:22px;padding:26px 44px;margin-top:24px}}
.ct{{font-family:M;font-size:22px;letter-spacing:.12em;color:#86a0b4;text-transform:uppercase;margin-bottom:12px}}
.z{{font-size:38px;line-height:1.3;color:#86a0b4;font-variant-numeric:tabular-nums}} .z b{{color:#eef4f8;font-weight:700}}
.z.lead{{font-family:B;font-weight:800;font-size:76px;line-height:1.1;color:#eef4f8}} .z.lead b{{color:#eef4f8;font-weight:800}}
.z.s{{font-size:31px}} .z.s.lead{{font-size:52px}}
.rr{{font-size:21px;color:#86a0b4;margin-top:18px}}
.pf{{font-size:21px;color:#4d6478;margin-top:20px;line-height:1.35}}
.foot{{position:absolute;left:84px;right:84px;bottom:56px;display:flex;justify-content:space-between;font-family:M;font-size:22px;color:#4d6478}}
</style></head><body>
<div class="top"><img src="{logo}"><div>Sportwetten <span>Radar</span></div></div>
<div class="k">{kicker}</div><h1>{titel}</h1>
<div class="card"><div class="ct">Live-Wetten</div>{zeilen(L, quote, stern=stern_live)}</div>
{jahr_html}
{einzel}
<div class="pf">{fuss}{'<br>' if fuss else ''}{QUOTE_DEF}<br>{PFLICHT}</div>
<div class="foot"><span>18+ · Keine Gewinngarantie</span><span>sportwetten-radar.net</span></div>
</body></html>"""
    tmp = ziel + ".html"
    open(tmp, "w", encoding="utf-8").write(html)
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium'});"
          "const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto(process.argv[1]);await p.waitForTimeout(400);"
          "await p.screenshot({path:process.argv[2]});await b.close();})();")
    env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
    subprocess.run(["node", "-e", js, "file://" + os.path.abspath(tmp), ziel], check=True, env=env)
    os.remove(tmp)
    return ziel


def kurz(s):
    x = d(s)
    return f"{x.day}.{x.month}."


# ---------------------------------------------------------------- Hauptablauf
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--medien", required=True)
    ap.add_argument("--homepage", required=True)
    ap.add_argument("--modus", choices=["tag", "woche", "monat"], default="woche")
    ap.add_argument("--trocken", action="store_true")
    ap.add_argument("--neuaufbau", action="store_true", help="einmalig: bestehende Monats-/Wochenwerte der Homepage durch die V3-Nachrechnung ersetzen")
    a = ap.parse_args()
    res = {"status": "ok", "fehler": [], "aenderungen": [], "grafiken": []}

    data = json.load(open(os.path.join(a.medien, "daten/ergebnisse.json"), encoding="utf-8"))
    if neues_format(data):
        data = bereite_quellen(data)
    else:
        data = v3_nachrechnung.ueberlagere(data, a.medien)  # altes Format: bis 30.11.2026 V3-Nachrechnung
    res["fehler"] = pruefe(data)

    lade_signale(a.medien)
    hp = lade_homepage(a.homepage)
    monate = {m["monat"]: m for m in hp["m"]}
    wochen = {w["von"]: w for w in hp["w"]}

    # Bestehende Homepage-Werte dürfen nicht stillschweigend überschrieben werden
    for m in data.get("monate", []):
        alt = monate.get(m["monat"])
        if alt and a.neuaufbau and (neues_format(data) or (not gleich(alt, m) and m.get("rueckrechnung"))):
            monate[m["monat"]] = homepage_eintrag(m, data)
            res["aenderungen"].append(f"Monat {m['monat']} neu aufgebaut (V3-Nachrechnung)")
        elif alt and not gleich(alt, m):
            res["fehler"].append(f"Monat {m['monat']}: Bot-Zahlen weichen von der Homepage ab (Homepage {alt['live']}, Bot {m['live']})")
        elif alt and ergaenze(alt, m, data):
            res["aenderungen"].append(f"Monat {m['monat']} ergänzt/bereinigt")
        elif not alt:
            monate[m["monat"]] = homepage_eintrag(m, data)
            res["aenderungen"].append(f"Monat {m['monat']} neu")
    for w in data.get("wochen", []):
        alt = wochen.get(w["von"])
        if alt and a.neuaufbau and (neues_format(data) or (not gleich(alt, w) and w["bis"] <= v3_nachrechnung.BIS)):
            wochen[w["von"]] = homepage_eintrag(w, data)
            res["aenderungen"].append(f"Woche {w['von']}–{w['bis']} neu aufgebaut (V3-Nachrechnung)")
        elif alt and not gleich(alt, w):
            res["fehler"].append(f"Woche {w['von']}: Bot-Zahlen weichen von der Homepage ab")
        elif alt and ergaenze(alt, w, data):
            res["aenderungen"].append(f"Woche {w['von']}–{w['bis']} ergänzt/bereinigt")
        elif not alt:
            wochen[w["von"]] = homepage_eintrag(w, data)
            res["aenderungen"].append(f"Woche {w['von']}–{w['bis']} neu")

    kurve, jahre_voll = baue_jahre(data)
    if kurve is None:
        kurve, jahre_voll = hp["t"], hp["j"]
    jahre = jahre_homepage(jahre_voll)
    e_kurve, e_jahre = baue_einzel(data)
    m_kurve, m_jahre = baue_mr(data)
    if (kurve != hp["t"] or jahre != hp["j"] or e_kurve != hp.get("et", []) or e_jahre != hp.get("ej", [])
            or m_kurve != hp.get("mt", []) or m_jahre != hp.get("mj", [])):
        res["aenderungen"].append("Kurve/Jahresblock aktualisiert")

    if res["fehler"]:
        res["status"] = "stopp"
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 2

    if not a.trocken and res["aenderungen"]:
        schreibe_homepage(a.homepage, list(monate.values()), list(wochen.values()), hp["h"], kurve, jahre, e_kurve, e_jahre, m_kurve, m_jahre)
        ix = os.path.join(a.homepage, "index.html")
        h = open(ix, encoding="utf-8").read()
        h = re.sub(r"trackrecord-daten\.js\?v=[0-9a-z]+", "trackrecord-daten.js?v=" + dt.datetime.now().strftime("%Y%m%d%H%M"), h)
        open(ix, "w", encoding="utf-8").write(h)
        gen = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seiten_generator.py")
        subprocess.run([sys.executable, gen, a.homepage], check=True, capture_output=True)

    def jahr_von(datum):
        j = next((j for j in (jahre_voll or []) if str(j["jahr"]) == datum[:4]), None)
        if not j:
            return None
        j = {k: v for k, v in j.items() if k not in ("gewinn", "rendite")}  # nie weitergeben
        if j.get("quote"):
            j["breakeven"] = math.floor(1000 / round(j["quote"], 2) + 0.5) / 10  # wie Bot und Homepage: 1 ÷ Ø-Quote, 1 Nachkommastelle
        return j

    def ausgabe(b, quote):
        """Nur die erlaubten Zahlen weitergeben (Wetten, Treffer, Ø-Quote) — Einsätze/Rendite nie aus Tag/Woche/Monat."""
        o = {"wetten": b["live"]["wetten"], "treffer": b["live"]["treffer"]}
        if quote is not None:
            o["quote"] = quote
        return o

    # X-Konto gelöscht (10.11.2026): keine Grafiken mehr erzeugen. Die Ausgabe grafiken[] bleibt (Kennzahlen), Datei wird nicht geschrieben.
    ziel_dir = os.path.join(a.medien, "x")
    if a.modus == "tag" and data.get("tage"):
        t = max(data["tage"], key=lambda x: x["datum"])
        wt = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"][d(t["datum"]).weekday()]
        z = os.path.join(ziel_dir, f"{t['datum']}_tagesbilanz.png")
        J = jahr_von(t["datum"])
        q = quote_tag(t)[0]
        q = round(q, 2) if q is not None else None
        if X_GRAFIKEN and not a.trocken:
            os.makedirs(ziel_dir, exist_ok=True)
            grafik(t, f"{wt} {kurz(t['datum'])}", "Tagesbilanz", z, a.homepage, jahr=J,
                   fuss_text=(fussnote(data) if (J and J.get("rueckrechnung")) or t.get("rueckrechnung") else None), quote=q)
        res["grafiken"].append({"art": "tag", "datei": os.path.relpath(z, a.medien), "datum": t["datum"],
                                "live": ausgabe(t, q), "jahr": J, "einzelspiele": t["einzelspiele"], "rueckrechnung": bool(t.get("rueckrechnung"))})
    if a.modus == "woche" and data.get("wochen"):
        w = max(data["wochen"], key=lambda x: x["von"])
        z = os.path.join(ziel_dir, f"{w['bis']}_wochenbilanz.png")
        q = quote_block(data, w, w["von"], w["bis"])
        if X_GRAFIKEN and not a.trocken:
            os.makedirs(ziel_dir, exist_ok=True)
            grafik(w, f"{kurz(w['von'])}–{kurz(w['bis'])}", "Wochenbilanz", z, a.homepage, fuss_text=fussnote(data, w["von"], w["bis"]), quote=q)
        res["grafiken"].append({"art": "woche", "datei": os.path.relpath(z, a.medien), "von": w["von"], "bis": w["bis"],
                                "live": ausgabe(w, q), "jahr": jahr_von(w["bis"]), "verlustserie": w["live"].get("verlustserie"),
                                "einzelspiele": w["einzelspiele"], "rueckrechnung": bool(w.get("rueckrechnung"))})
    if a.modus == "monat" and data.get("monate"):
        m = max(data["monate"], key=lambda x: x["monat"])
        y, mo = map(int, m["monat"].split("-"))
        z = os.path.join(ziel_dir, f"{m['monat']}_monatsbericht.png")
        J = jahr_von(m["monat"] + "-01")
        q = quote_block(data, m, m["monat"] + "-01", m["monat"] + "-31")
        if X_GRAFIKEN and not a.trocken:
            os.makedirs(ziel_dir, exist_ok=True)
            grafik(m, f"{MONATE[mo - 1]} {y}", "Monatsbericht", z, a.homepage, jahr=J,
                   fuss_text=(fussnote(data) if (J and J.get("rueckrechnung")) else fussnote(data, m["monat"] + "-01", m["monat"] + "-31")), quote=q)
        res["grafiken"].append({"art": "monat", "datei": os.path.relpath(z, a.medien), "monat": m["monat"],
                                "live": ausgabe(m, q), "jahr": J, "verlustserie": m["live"].get("verlustserie"),
                                "einzelspiele": m["einzelspiele"], "rueckrechnung": bool(m.get("rueckrechnung"))})
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
