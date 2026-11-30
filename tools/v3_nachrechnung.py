#!/usr/bin/env python3
"""V3-Nachrechnung (Idealmodell, Bot-Regeln 3011a) über die Live-Zahlen aus daten/ergebnisse.json legen.

Beschluss Daniel, 30.11.2026: Der Trackrecord auf der Homepage zeigt bis einschließlich Betriebstag 30.11.2026 nur die
mit den Regeln vom 30.11.2026 berechneten Live-Wetten (Testphase, Feld "rueckrechnung" = true, das Wort wird nie angezeigt).
Ab Betriebstag 01.12.2026 zählt jede verschickte Live-Wette aus ergebnisse.json (Bot schreibt sie täglich).

Quelle: daten/v3_nachrechnung.csv (Trennzeichen ";", Spalten betriebstag;spiel;quote;treffer, 1 Einheit je Wette, Reihenfolge = Signalfolge).
Einzelspiele und Money Race bleiben unverändert. Wird von auto_ergebnisse.py und abgleich_zahlen.py gleich verwendet,
damit Homepage und Abgleich dieselbe Grundlage haben. Fehlt die CSV, bleibt alles wie vom Bot geliefert."""
import copy, csv, datetime as dt, json, os

CSV_PFAD = "daten/v3_nachrechnung.csv"
BIS = "2026-11-30"   # letzter Betriebstag der Testphase
AB = "2026-09-18"    # erster Betriebstag mit Nachrechnung (davor fehlen die Eingangsdaten)
EINZEL_RR_BIS = "2026-10-10"  # Einzelspiele: Testphase bis 10.10.2026 (Regeln vom 11.10.2026), bleibt unverändert


def lade(medien):
    p = os.path.join(medien, CSV_PFAD)
    if not os.path.exists(p):
        return None
    out = []
    for r in csv.DictReader(open(p, encoding="utf-8"), delimiter=";"):
        out.append((r["betriebstag"], float(str(r["quote"]).replace(",", ".")), int(r["treffer"])))
    return out


def block(bets):
    """Kennzahlen einer Wettenfolge [(datum, quote, treffer)], 1 Einheit je Wette."""
    n = len(bets)
    if n == 0:
        return {"wetten": 0, "treffer": 0, "rendite": 0.0, "gewinn": 0.0}
    k = sum(b[2] for b in bets)
    gew = sum((b[1] - 1) if b[2] else -1.0 for b in bets)
    serie = best = 0
    for b in bets:
        serie = 0 if b[2] else serie + 1
        best = max(best, serie)
    cum = peak = tief = 0.0
    for b in bets:
        cum += (b[1] - 1) if b[2] else -1.0
        peak = max(peak, cum)
        tief = min(tief, cum - peak)
    tage = {}
    for b in bets:
        tage[b[0]] = tage.get(b[0], 0.0) + ((b[1] - 1) if b[2] else -1.0)
    return {"wetten": n, "treffer": k, "rendite": round(gew / n * 100, 1), "gewinn": round(gew, 1),
            "quote": round(sum(b[1] for b in bets) / n, 2), "verlustserie": best, "rueckgang": round(tief, 1),
            "besterTag": round(max(tage.values()), 1), "schlechtesterTag": round(min(tage.values()), 1)}


def _im(bets, von, bis):
    return [b for b in bets if von <= b[0] <= bis]


def ueberlagere(data, medien):
    bets = lade(medien)
    if bets is None:
        return data
    data = copy.deepcopy(data)
    # Tage
    tl = sorted(data.get("tage", []), key=lambda t: t["datum"])
    for t in tl:
        if t["datum"] <= BIS:
            b = block(_im(bets, t["datum"], t["datum"]))
            t["live"] = {k: b[k] for k in ("wetten", "treffer", "rendite", "gewinn") + (("quote",) if b["wetten"] else ())}
            t["rueckrechnung_einzel"] = t["datum"] <= EINZEL_RR_BIS  # Einzelspiele: eigene Testphase bis 10.10.; unabhängig davon, was der Bot als Markierung liefert
            t["rueckrechnung"] = True
    # Seit Start (kumuliert) für alle Tage neu: Nachrechnung bis BIS, danach Live-Tagesgewinne des Bots
    w = k = 0
    g = 0.0
    for t in tl:
        w += t["live"]["wetten"]
        k += t["live"]["treffer"]
        g += t["live"]["gewinn"] if t["datum"] > BIS else sum((b[1] - 1) if b[2] else -1.0 for b in bets if b[0] == t["datum"])
        t["seitStart"] = {"wetten": w, "treffer": k, "rendite": round(g / w * 100, 1) if w else 0.0, "gewinn": round(g, 1)}
        t.pop("seit_start", None)
        t.pop("seitstart", None)
    # Wochen
    for x in data.get("wochen", []):
        if x["bis"] <= BIS:
            b = _im(bets, x["von"], x["bis"])
            x["live"] = block(b)
            x["rueckrechnung"] = bool(b)
        elif x["von"] <= BIS:
            # Woche über den Stichtag: nur die Tage nach dem Stichtag zählen (Live), Verlustserie aus den Einzelwetten (signale.json)
            tage = [t for t in tl if BIS < t["datum"] <= x["bis"]]
            n = sum(t["live"]["wetten"] for t in tage)
            L = {"wetten": n, "treffer": sum(t["live"]["treffer"] for t in tage)}
            gew = round(sum(t["live"]["gewinn"] for t in tage), 1)
            L["gewinn"], L["rendite"] = gew, (round(gew / n * 100, 1) if n else 0.0)
            qs = [t["live"].get("quote") for t in tage if t["live"]["wetten"]]
            if n and all(isinstance(q, (int, float)) for q in qs):
                L["quote"] = round(sum(t["live"]["quote"] * t["live"]["wetten"] for t in tage if t["live"]["wetten"]) / n, 2)
            vs = _serie_signale(medien, BIS, x["bis"], n)
            if vs is not None:  # nur, wenn die Einzelwetten vollständig zu den Tageszahlen passen, sonst weglassen (nie schätzen)
                L["verlustserie"] = vs
            x["live"] = L
            x["rueckrechnung"] = False
    # Monate (nur ganz vor dem Stichtag liegende Monate werden ersetzt)
    for m in data.get("monate", []):
        von = m["monat"] + "-01"
        y, mo = map(int, m["monat"].split("-"))
        bis = (dt.date(y + (mo == 12), mo % 12 + 1, 1) - dt.timedelta(days=1)).isoformat()
        if bis <= BIS:
            b = _im(bets, von, bis)
            m["live"] = block(b)
            m["rueckrechnung"] = bool(b)
    return data


def _serie_signale(medien, nach, bis, n):
    """Längste Verlustserie der echten Live-Wetten (signale.json) nach dem Stichtag bis zum Datum bis; None, wenn die Anzahl nicht zu n passt."""
    if n == 0:
        return 0
    p = os.path.join(medien, "daten/signale.json")
    if not os.path.exists(p):
        return None
    s = [x for x in json.load(open(p, encoding="utf-8")).get("signale", [])
         if x.get("art") == "live" and nach < x["datum"] <= bis and x.get("ergebnis") in ("gewonnen", "verloren")]
    if len(s) != n:
        return None
    s.sort(key=lambda x: x["id"])
    serie = best = 0
    for x in s:
        serie = serie + 1 if x["ergebnis"] == "verloren" else 0
        best = max(best, serie)
    return best
