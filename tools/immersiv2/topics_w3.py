# Wissens-Reels Welle 3 (Jan/Feb 2027, Di 12:00 und Fr 19:30). Aufruf: python3 topics_w3.py frames|video NAME [zeiten]
# Alle Zahlen sind Rechenbeispiele (vereinfachtes Modell), keine Aussage zu unseren Ergebnissen. Keine Modellkriterien, keine Anzahl Wetten.
import sys, os, random, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topics_w2 import *   # Helfer, V, reg, B, frames, video
from math import comb

H18='18+ · Keine Gewinngarantie · check-dein-spiel.de'
CAPEND='18+ · Keine Gewinngarantie. Wetten kann Geld kosten. Hilfe bei Spielproblemen: check-dein-spiel.de\n\n#Fußball #Statistik #Analyse'
CAPS={}   # name -> (titel, hook, text)

def cap(name,titel,hook,text): CAPS[name]=(titel,hook,text)

# ---- 15.01. Auswertung lesen ----
@reg('2027-01-15_auswertung-lesen')
def _():
    s1=bigf('Beispiel einer Tagesauswertung',3,0,' von 5',top='TREFFER',c='a',fs=250,mw=760,d=3.0,sub='Das sind 60 %. Reicht das?',subT=1.2)
    it=[dict(h='Treffer von Wetten',s='Beispiel: 3 von 5',b='1'),dict(h='Ø-Quote',s='Beispiel: 1,58',b='2'),dict(h='Break-even',s='1 ÷ 1,58 = 63,3 %',b='3')]
    s2=stepsf('Drei Zahlen lesen',it,d=5.0)
    items=[dict(l='Trefferquote',v=60,dec=0,suf=' %',c='a'),dict(l='Break-even bei Ø 1,58',v=63.3,dec=1,suf=' %',c='w')]
    s3=barsf('Ein Tag, zwei Werte',items,70,d=4.0)
    s4=wordf('Ein Tag sagt wenig.',3.0,'t',fs=110,sub='Erst viele Tage zeigen ein Bild.',subT=.9)
    return B('2027-01-15_auswertung-lesen','SO GEHT\'S · AUSWERTUNG','So liest du','unsere Auswertung',[s1,s2,s3,s4],pun(['Zahlen lesen.','t'],['Ruhig bleiben.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · '+H18),note='Rechenbeispiel · keine Empfehlung',bpm=98,key=0,prog=1)
cap('2027-01-15_auswertung-lesen','So liest du unsere Auswertung','Reichen 60 % Treffer?','Treffer von Wetten, Ø-Quote und Break-even gehören zusammen. Im Beispiel: 3 von 5 Treffern bei Ø-Quote 1,58. Break-even = 1 ÷ 1,58 = 63,3 %. Ein einzelner Tag sagt wenig, erst viele Tage zeigen ein Bild.\nRechenbeispiel, keine Empfehlung.')

# ---- 19.01. Hot Hand ----
@reg('2027-01-19_hot-hand')
def _():
    s1=bigf('Bei 60 % Trefferquote und 100 Wetten',98,0,' %',top='MINDESTENS 5 TREFFER IN FOLGE',fr=40,c='a',fs=270,mw=720,d=3.6,sub='Das ist Zufall, keine Form.',subT=1.3)
    r=random.Random(21)
    for _ in range(300):
        seq=[1 if r.random()<.6 else 0 for _ in range(100)]
        run=m=0
        for x in seq:
            run=run+1 if x else 0; m=max(m,run)
        if m==6: break
    s2=dotsf('Simulation: 100 Wetten, Trefferquote 60 %',seq,20,.3,3.4,'TREFFER','TREFFERQUOTE',d=4.6,note='Längste Serie in dieser Simulation: 6 Treffer',noteT=3.2)
    s3=bigf('Fünf Treffer hintereinander',7.8,1,' %',top='START JETZT',c='b',fs=250,mw=760,d=3.2,sub='0,6 hoch 5. Einmal gezogen ist das selten.',subT=1.1)
    s4=wordf('Die nächste Wette weiß nichts davon.',3.2,'t',fs=96)
    return B('2027-01-19_hot-hand','MYTHOS · SERIEN','5 Treffer in Folge:','Form oder Zufall?',[s1,s2,s3,s4],pun(['Serien','t'],['gehören dazu.','a']),END('Sportwetten Radar',None,'Simulation, vereinfachtes Modell · '+H18),note='Simulation · vereinfachtes Modell · keine Empfehlung',bpm=102,key=2,prog=0)
cap('2027-01-19_hot-hand','5 Treffer in Folge: Form oder Zufall?','Wann ist eine Serie wirklich Form?','Bei 60 % Trefferquote und 100 Wetten gibt es mit etwa 98 % Wahrscheinlichkeit irgendwo mindestens 5 Treffer in Folge. Fünf Treffer direkt hintereinander ab einem festen Startpunkt: 0,6 hoch 5 = 7,8 %. Serien sind normal und sagen nichts über die nächste Wette.\nSimulation, vereinfachtes Modell, keine Empfehlung.')

# ---- 22.01. Nach drei Verlusten ----
@reg('2027-01-22_nach-drei-verlusten')
def _():
    it=[dict(h='Stopp. Pause machen.',s='Mindestens bis morgen.',b='1'),dict(h='Limit prüfen.',s='Monat und Tag, vorher festgelegt.',b='2'),dict(h='Nichts zurückholen.',s='Kein Verdoppeln, kein höherer Einsatz.',b='3')]
    return B('2027-01-22_nach-drei-verlusten','VERANTWORTUNG · PAUSE','Nach drei Verlusten','in Folge',
        [wordf('3 Verluste in Folge.',2.6,'w',fs=118,sub='Jetzt entscheidet der Kopf.',subT=.9),stepsf('Drei Schritte',it,d=5.8),wordf('Hilfe ist kostenlos.',3.2,'a',fs=110,sub='check-dein-spiel.de · 0800 1 37 27 00',subT=.8)],
        pun(['Erst Pause.','t'],['Dann Plan.','a']),END('Sportwetten Radar',None,H18),note='Hilfe: check-dein-spiel.de · 0800 1 37 27 00 (kostenfrei)',bpm=90,key=0,prog=0)
cap('2027-01-22_nach-drei-verlusten','Nach drei Verlusten in Folge','Was tust du jetzt?','Pause machen, Limit prüfen, nichts zurückholen. Wer nach Verlusten höher setzt, erhöht das Risiko. Hilfe bei Spielproblemen: check-dein-spiel.de oder BZgA-Telefon 0800 1 37 27 00 (kostenfrei).')

# ---- 26.01. Bestätigung ----
@reg('2027-01-26_bestaetigung')
def _():
    seq=[1,0,0,1,0,1,0,0,1,0]
    s1=bigf('10 Wetten, 4 Treffer',4,0,' von 10',top='WAS BLEIBT IM KOPF?',c='a',fs=250,mw=760,d=3.0,sub='Meist die Treffer, kaum die Nieten.',subT=1.2)
    s2=dotsf('Dieselben 10 Wetten, vollständig',seq,10,.3,3.2,'TREFFER','TREFFERQUOTE',d=4.0,note='Das Gedächtnis sortiert. Die Liste nicht.',noteT=2.6)
    it=[dict(h='Alles aufschreiben.',s='Auch die verlorenen Wetten.',b='1'),dict(h='Zahlen vor Gefühl.',s='n von m statt „lief gut“.',b='2'),dict(h='Mindestens 100 Wetten ansehen.',s='Nicht die letzten drei.',b='3')]
    s3=stepsf('Drei Gegenmittel',it,d=5.2)
    return B('2027-01-26_bestaetigung','MYTHOS · ERINNERUNG','Warum du nur','Treffer merkst',[s1,s2,s3],pun(['Die Liste','t'],['lügt nicht.','a']),END('Sportwetten Radar',None,'Beispiel · '+H18),note='Beispiel · keine Empfehlung',bpm=94,key=-2,prog=1)
cap('2027-01-26_bestaetigung','Warum du nur Treffer merkst','Wie gut ist dein Gedächtnis wirklich?','Treffer bleiben im Kopf, Nieten verblassen. Darum: alles aufschreiben, n von m statt Bauchgefühl, mindestens 100 Wetten ansehen. Im Beispiel: 4 Treffer aus 10 Wetten.\nBeispiel, keine Empfehlung.')

# ---- 29.01. Über 1,5 ----
@reg('2027-01-29_ueber15')
def _():
    lam=2.7; p0=math.exp(-lam); p1=lam*p0; ue=1-p0-p1
    s1=bigf('Im Schnitt 2,7 Tore je Spiel',ue*100,1,' %',top='MINDESTENS 2 TORE',fr=30,c='a',fs=250,mw=760,d=3.4,sub='Beispielrechnung mit der Poisson-Verteilung.',subT=1.2)
    items=[dict(l='0 Tore',v=round(p0*100,1),dec=1,suf=' %',c='m'),dict(l='1 Tor',v=round(p1*100,1),dec=1,suf=' %',c='m'),dict(l='2 oder mehr',v=round(ue*100,1),dec=1,suf=' %',c='a')]
    s2=barsf('So verteilen sich die Tore',items,80,d=4.0)
    s3=bigf('Faire Quote für Über 1,5',1/ue,2,'',top='1 ÷ 0,751',c='b',fs=250,mw=760,d=3.2,sub='Echte Quoten liegen wegen der Marge darunter.',subT=1.1)
    return B('2027-01-29_ueber15','MATHE · ÜBER 1,5','Über 1,5 Tore:','Wie wahrscheinlich?',[s1,s2,s3],pun(['Erst rechnen.','t'],['Dann vergleichen.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · '+H18),note='Rechenbeispiel · vereinfachtes Modell · keine Empfehlung',bpm=100,key=1,prog=2)
cap('2027-01-29_ueber15','Über 1,5 Tore: Wie wahrscheinlich?','Wie oft fallen mindestens 2 Tore?','Bei im Schnitt 2,7 Toren je Spiel ergibt das einfache Modell (Poisson): 0 Tore 6,7 %, 1 Tor 18,1 %, mindestens 2 Tore 75,1 %. Die faire Quote läge bei 1 ÷ 0,751 = 1,33. Echte Quoten enthalten eine Marge.\nRechenbeispiel, vereinfachtes Modell, keine Empfehlung.')

# ---- 02.02. Zehn Wetten ----
@reg('2027-02-02_zehn-wetten')
def _():
    pk=lambda k:comb(10,k)*.6**k*.4**(10-k)
    lo=sum(pk(k) for k in range(0,4))*100; hi=sum(pk(k) for k in range(8,11))*100
    s1=bigf('Trefferquote 60 %, 10 Wetten',lo,1,' %',top='NUR 3 TREFFER ODER WENIGER',fr=20,c='w',fs=250,mw=760,d=3.4,sub='Etwa jedes 18. Mal.',subT=1.2)
    s2=barsf('Treffer aus 10 Wetten bei 60 %',[dict(l='3 oder weniger',v=round(lo,1),dec=1,suf=' %',c='w'),dict(l='8 oder mehr',v=round(hi,1),dec=1,suf=' %',c='b')],20,d=4.0)
    s3=wordf('Zehn Wetten sind keine Probe.',3.2,'t',fs=104,sub='Weder nach oben noch nach unten.',subT=.9)
    return B('2027-02-02_zehn-wetten','MATHE · STICHPROBE','10 Wetten,','kein Urteil',[s1,s2,s3],pun(['Erst viele Wetten','t'],['zeigen ein Bild.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · '+H18),note='Rechenbeispiel · keine Empfehlung',bpm=96,key=-1,prog=1)
cap('2027-02-02_zehn-wetten','10 Wetten, kein Urteil','Pech oder Fehler?','Bei einer Trefferquote von 60 % sind in 10 Wetten höchstens 3 Treffer in etwa 5,5 % der Fälle zu erwarten, 8 oder mehr in etwa 16,7 %. Zehn Wetten sagen weder nach oben noch nach unten viel aus.\nRechenbeispiel, keine Empfehlung.')

# ---- 05.02. Value ----
@reg('2027-02-05_value')
def _():
    s1=bigf('Quote 1,60 verlangt',62.5,1,' %',top='BREAK-EVEN',c='a',fs=250,mw=760,d=3.0,sub='Mehr als 62,5 % Treffer braucht es.',subT=1.2)
    s2=bigf('Du schätzt 65 %',4.0,1,' %',pre='+',top='ERWARTUNG JE EINHEIT',fr=0,c='a',fs=250,mw=760,d=3.2,sub='Bei Quote 1,60, im Schnitt.',subT=1.1)
    s2b=bigf('Die wahre Chance: 62 %',0.8,1,' %',pre='−',top='ERWARTUNG JE EINHEIT',fr=0,c='w',fs=250,mw=760,d=3.2,sub='Schon im Minus.',subT=1.1)
    s3=wordf('Drei Prozentpunkte',3.0,'b',fs=108,sub='Mehr oder weniger Treffer drehen das Vorzeichen.',subT=.9)
    s4=wordf('Schätzungen sind unsicher.',3.2,'t',fs=100,sub='Darum zählen viele Wetten, nicht eine.',subT=.9)
    return B('2027-02-05_value','MATHE · VALUE','Was heißt','„Value“?',[s1,s2,s2b,s3,s4],pun(['Value ist','t'],['eine Schätzung.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · '+H18),note='Rechenbeispiel · keine Empfehlung',bpm=98,key=0,prog=2)
cap('2027-02-05_value','Was heißt „Value“?','Was ist eine Wette wert?','Bei Quote 1,60 liegt der Break-even bei 62,5 %. Schätzt du 65 %, ergibt das im Schnitt +0,04 je Einheit. Liegt die wahre Chance nur bei 62 %, sind es −0,008. Schon kleine Fehler in der Schätzung drehen das Vorzeichen.\nRechenbeispiel, keine Empfehlung.')

# ---- 09.02. Fünf Kurven ----
@reg('2027-02-09_fuenf-kurven')
def _():
    n=200; r=random.Random(3); cols=['a','b','t','m','w']
    series=[]
    for i in range(5):
        y=0; xs=[0]; ys=[0]
        for k in range(1,n+1):
            y+= .6 if r.random()<.625 else -1   # Quote 1,60: Gewinn .6, Verlust 1; fair bei 62,5 %
            if k%5==0: xs.append(k); ys.append(round(y,2))
        series.append(dict(xs=xs,ys=ys,c=cols[i],n=''))
    lo=min(min(s['ys']) for s in series); hi=max(max(s['ys']) for s in series)
    S=curvef('5 Läufe, je 200 Wetten, Quote 1,60, Trefferquote 62,5 %',series[0]['xs'],series[0]['ys'],200,[0,50,100,150,200],[int(lo//10*10),0,int(hi//10*10+10)],6.4,'Wetten',lo-8,hi+8,[dict(s=4.2,e=6.2,x=200,l1='Gleiche Chancen',l2='fünf Verläufe')],yfmt='raw',c='a',tstart=.3,tend=5.4)
    S['series']=series
    s1=bigf('Gleiche Trefferquote, gleiche Quote',5,0,' Läufe',top='ABSOLUT FAIR',c='a',fs=210,mw=780,d=3.0,sub='Im Schnitt 0. Und trotzdem?',subT=1.2)
    return B('2027-02-09_fuenf-kurven','MATHE · SCHWANKUNG','Gleiche Chancen,','fünf Verläufe',[s1,S],pun(['Zufall','t'],['sieht nie gleich aus.','a']),END('Sportwetten Radar',None,'Simulation, vereinfachtes Modell · '+H18),note='Simulation · vereinfachtes Modell · keine Empfehlung',bpm=100,key=3,prog=1)
cap('2027-02-09_fuenf-kurven','Gleiche Chancen, fünf Verläufe','Warum sehen fünf faire Läufe so verschieden aus?','Fünf Simulationen mit je 200 Wetten, Quote 1,60 und Trefferquote 62,5 % (Break-even, im Schnitt 0). Die Verläufe gehen trotzdem weit auseinander. Zufall schwankt, auch ohne Fehler.\nSimulation, vereinfachtes Modell, keine Empfehlung.')

# ---- 12.02. Regression ----
@reg('2027-02-12_regression')
def _():
    s1=bigf('Eine Woche mit 9 von 10 Treffern',9,0,' von 10',top='SUPERWOCHE',fr=0,c='a',fs=250,mw=760,d=3.0,sub='Und die Woche danach?',subT=1.1)
    items=[dict(l='Superwoche',v=9,dec=0,suf=' von 10',c='a'),dict(l='Woche danach, im Schnitt',v=5.5,dec=1,suf=' von 10',c='b')]
    s2=barsf('Bei einer wahren Trefferquote von 55 %',items,10,d=4.4)
    s3=wordf('Zurück zum Mittelwert.',3.0,'t',fs=104,sub='Kein Einbruch. Nur wieder normal.',subT=.9)
    return B('2027-02-12_regression','MATHE · MITTELWERT','Nach der Superwoche','kommt der Alltag',[s1,s2,s3],pun(['Glück','t'],['hat kein Gedächtnis.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · '+H18),note='Rechenbeispiel · keine Empfehlung',bpm=96,key=-2,prog=0)
cap('2027-02-12_regression','Nach der Superwoche kommt der Alltag','Warum folgt auf eine Topwoche oft eine normale?','Bei einer wahren Trefferquote von 55 % erwartet man pro Woche mit 10 Wetten im Schnitt 5,5 Treffer, egal wie die Woche davor lief. Eine Superwoche mit 9 von 10 sagt wenig über die nächste.\nRechenbeispiel, keine Empfehlung.')

# ---- 16.02. Zu spät gesehen ----
@reg('2027-02-16_zu-spaet')
def _():
    qs=[1.60,1.50,1.40,1.30]
    items=[dict(l=f'Quote {fmtd(q,2)}',v=round(100/q,1),dec=1,suf=' %',c='a' if i==0 else 'w') for i,q in enumerate(qs)]
    s1=bigf('Die Quote fällt von 1,60 auf 1,40',71.4,1,' %',top='NEUER BREAK-EVEN',fr=62.5,c='w',fs=250,mw=760,d=3.4,sub='Vorher 62,5 %.',subT=1.2)
    s2=barsf('Break-even steigt, wenn die Quote sinkt',items,80,d=4.6)
    s3=wordf('Zu spät gesehen?',2.8,'t',fs=110,sub='Dann nicht hinterherlaufen.',subT=.8)
    return B('2027-02-16_zu-spaet','MATHE · QUOTE','Fällt die Quote,','steigt die Hürde',[s1,s2,s3],pun(['Quote prüfen.','t'],['Dann entscheiden.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · '+H18),note='Rechenbeispiel · keine Empfehlung',bpm=100,key=0,prog=2)
cap('2027-02-16_zu-spaet','Fällt die Quote, steigt die Hürde','Was kostet eine fallende Quote?','Break-even = 1 ÷ Quote: bei 1,60 sind es 62,5 %, bei 1,50 66,7 %, bei 1,40 71,4 %, bei 1,30 76,9 %. Je niedriger die Quote, desto höher muss die Trefferquote sein. Darum: Quote vor dem Einsatz prüfen.\nRechenbeispiel, keine Empfehlung.')

# ---- 19.02. Unabhängig ----
@reg('2027-02-19_unabhaengig')
def _():
    seq=[0,0,0,1,0,1,1,0,1,1]
    s1=bigf('Drei Verluste in Folge',60,0,' %',top='CHANCE IM NÄCHSTEN SPIEL',fr=60,c='a',fs=250,mw=760,d=3.2,sub='Bei 60 % Trefferquote. Unverändert.',subT=1.2)
    s2=dotsf('10 Wetten, 60 % Trefferquote',seq,10,.3,3.2,'TREFFER','TREFFERQUOTE',d=4.0,note='Jede Wette startet wieder bei 60 %.',noteT=2.6)
    s3=wordf('Die Serie davor zählt nicht.',3.0,'t',fs=100,sub='Nicht nach Verlusten. Nicht nach Treffern.',subT=.9)
    return B('2027-02-19_unabhaengig','MYTHOS · UNABHÄNGIG','Jede Wette','startet neu',[s1,s2,s3],pun(['Kein „jetzt','t'],['muss es klappen“.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · '+H18),note='Rechenbeispiel · keine Empfehlung',bpm=94,key=1,prog=1)
cap('2027-02-19_unabhaengig','Jede Wette startet neu','Muss nach drei Verlusten ein Treffer kommen?','Nein. Bei unabhängigen Wetten bleibt die Chance gleich, egal wie die Serie davor aussah. Das gilt nach Verlusten genauso wie nach Treffern.\nRechenbeispiel, keine Empfehlung.')

# ---- 23.02. Tagebuch ----
@reg('2027-02-23_tagebuch')
def _():
    it=[dict(h='Datum und Quote',s='Vor dem Einsatz notieren.',b='1'),dict(h='Einsatz im Rahmen',s='Laut deinem Limit, nicht nach Gefühl.',b='2'),dict(h='Ergebnis eintragen',s='Treffer und Niete, ohne Auswahl.',b='3')]
    return B('2027-02-23_tagebuch','SO GEHT\'S · TAGEBUCH','Drei Zahlen','pro Wette notieren',
        [wordf('Was du nicht misst,',2.4,'t',fs=108,sub='Gibt es nur im Kopf.',subT=.8),stepsf('Dein Wett-Tagebuch',it,d=5.6),wordf('Nach 100 Einträgen siehst du mehr.',3.2,'a',fs=94)],
        pun(['Aufschreiben.','t'],['Auswerten.','a']),END('Sportwetten Radar',None,H18),note='Beispiel · keine Empfehlung',bpm=96,key=0,prog=2)
cap('2027-02-23_tagebuch','Drei Zahlen pro Wette notieren','Wie viele deiner Wetten kennst du genau?','Datum und Quote vor dem Einsatz, Einsatz im Rahmen deines Limits, Ergebnis ohne Auswahl. Nach 100 Einträgen siehst du mehr als aus dem Bauchgefühl.\nBeispiel, keine Empfehlung.')

# ---- 26.02. Chance in Quote ----
@reg('2027-02-26_chance-in-quote')
def _():
    its=[dict(l='50 %',v=2.00,dec=2,suf='',c='a'),dict(l='40 %',v=2.50,dec=2,suf='',c='a'),dict(l='25 %',v=4.00,dec=2,suf='',c='a'),dict(l='10 %',v=10.00,dec=2,suf='',c='b')]
    s1=bigf('Chance 50 %: welche Quote?',2.0,2,'',top='FAIRE QUOTE',fr=1.0,c='a',fs=270,mw=720,d=3.0,sub='1 ÷ 0,50 = 2,00',subT=1.2)
    s2=vbarsf('Faire Quote je Chance',its,10,d=4.4,xl='Chance')
    s3=wordf('Echte Quoten liegen darunter.',3.0,'t',fs=100,sub='Die Differenz heißt Marge.',subT=.9)
    return B('2027-02-26_chance-in-quote','MATHE · QUOTE','Aus Chance','wird Quote',[s1,s2,s3],pun(['1 ÷ Chance.','t'],['Mehr ist es nicht.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · '+H18),note='Rechenbeispiel · keine Empfehlung',bpm=102,key=2,prog=0)
cap('2027-02-26_chance-in-quote','Aus Chance wird Quote','Welche Quote passt zu welcher Chance?','Faire Quote = 1 ÷ Chance: 50 % ergibt 2,00, 40 % ergibt 2,50, 25 % ergibt 4,00, 10 % ergibt 10,00. Echte Quoten liegen wegen der Marge darunter.\nRechenbeispiel, keine Empfehlung.')

def caption(name):
    t,h,x=CAPS[name]; return f"{t}\n\n{h} {x}\n\n{CAPEND}"

if __name__=='__main__':
    mode,name=sys.argv[1],sys.argv[2]
    cfg=V[name]()
    if mode=='frames':
        ts=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
        if ts is None:
            ts=[0.0,.5]
            for S in cfg['scenes']: ts+=[S['t0']+S['d']*.7]
            ts+=[cfg['punch']['t0']+1.0,cfg['end']['t0']+1.5]
        frames(cfg,ts); print(name,cfg['dur'],ts)
    elif mode=='video':
        print(video(cfg,'/home/claude/medien/immersiv'))
        t,h,x=CAPS[name]
        json.dump(dict(caption=caption(name),title=t,hook=h),open(f'/home/claude/medien/immersiv/{name}.json','w'),ensure_ascii=False,indent=1)
