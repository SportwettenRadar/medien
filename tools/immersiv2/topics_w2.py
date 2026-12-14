# Neue Wissens-Reels im neuen Look (v2: Hook-Zahl ab Bild 1, Szenenwechsel 2-4 s). Aufruf: python3 topics_w2.py frames|video NAME
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
import math
def fmtd(v,d=1): return f"{v:.{d}f}".replace('.',',')
def rv(n,d,start=.2,tail=.8): return [round(start+i*(d-tail-start)/max(1,n-1),2) if n>1 else start for i in range(n)]
def bigf(cap,v,dec=0,suf='',pre='',ring=None,top=None,bot=None,sub=None,c='a',d=3.5,subT=1.4,fr=None,fs=270,mw=720):
    s=dict(type='big',fast=True,d=d,cap=cap,v=v,dec=dec,suf=suf,pre=pre,ring=ring,top=top,bot=bot,sub=sub,c=c,subT=subT)
    if fr is not None: s['from']=fr
    if fs: s['fs']=fs
    if mw: s['mw']=mw
    return s
def barsf(cap,items,mx,d=4,ref=None,refL=None): 
    s=dict(type='bars',d=d,cap=cap,items=items,max=mx,rv=rv(len(items),d,.2,1.0))
    if ref is not None: s['ref']=ref; s['refL']=refL; s['refT']=1.2
    return s
def vbarsf(cap,items,mx,d=4,xl=None): return dict(type='vbars',d=d,cap=cap,items=items,max=mx,rv=rv(len(items),d,.15,.9),xl=xl)
def stepsf(cap,items,d=4,tl=False): return dict(type='steps',d=d,cap=cap,items=items,tl=tl,rv=rv(len(items),d,.2,.9))
def dotsf(cap,seq,cols,a,b,l1,l2,d,note=None,noteT=None,sym=None): return dict(type='dots',d=d,cap=cap,seq=seq,cols=cols,a=a,b=b,l1=l1,l2=l2,sym=sym,pre=0,note=note,noteT=noteT)
def wordf(txt,d=3.0,c='t',fs=104,sub=None,cap=None,subT=1.2): return dict(type='word',d=d,txt=txt,c=c,fs=fs,sub=sub,cap=cap,subT=subT)
def msgf(cap,rows,d=4.5,hl=None,head='MELDUNG'): return dict(type='msg',d=d,cap=cap,rows=rows,rv=rv(len(rows),d,.15,1.2),hl=hl,head=head)
def curvef(cap,xs,ys,xmax,xticks,yticks,d,xl,ymin,ymax,calls,yfmt=None,c='a',xu='',tstart=.3,tend=None):
    tend=tend or d-.7
    S=dict(type='curve',d=d,cap=cap,xmax=xmax,xmin=0,ymax=ymax,ymin=ymin,yticks=yticks,xticks=xticks,xu=xu,xl=xl,xlab=xl.upper(),cm=None,path=[[tstart,xs[0]],[tend,xmax]],calls=calls,series=[dict(xs=xs,ys=ys,c=c,n='')])
    if yfmt: S['yfmt']=yfmt
    return S
NOTE='Rechenbeispiel · 18+ · Keine Gewinngarantie'
def pun(*l): return [list(x) if isinstance(x,(list,tuple)) else [x] for x in l]
def END(l1,l2=None,n=NOTE): return dict(l1=l1,l2=l2,n=n)
V={}
def reg(name):
    def d(f): V[name]=f; return f
    return d
def B(name,eb,t1,t2,scenes,punch,end,note=None,**k): return build(name,eb,t1,t2,scenes,punch,end,note=note,v2=True,**k)

@reg('2026-12-15_verdoppeln')
def _():
    r=random.Random(5); idx=set(r.sample(range(100),18)); seq=[1 if i in idx else 0 for i in range(100)]
    s1=bigf('Nach 7 Verlusten in Folge',127,0,'',pre='−',fr=1,top='SUMME DER VERLUSTE',c='w',sub='Verdoppeln nach jedem Verlust',d=3.6,subT=1.3)
    its=[dict(l=str(2**i),v=2**i,dec=0,suf='',c='w' if i>=5 else 'a') for i in range(7)]
    s2=vbarsf('Jede Stufe doppelt so hoch',its,64,d=4.0,xl='Einsatz je Verlustwette · Summe 127')
    s3=bigf('Die achte Wette',128,0,'',top='NÄCHSTER EINSATZ',c='b',sub='Doppelt so viel wie die letzte Stufe.',d=3.2,subT=1.1)
    s4=dotsf('100 Wetten bei 55 % Trefferquote',seq,17,.3,2.6,'MIT 7ER-SERIE','ANTEIL',d=4.2,note='7er-Serie in 100 Wetten: 18 % (bei 55 % Trefferquote)',noteT=2.7)
    items=[dict(l='Verdoppeln',v=127,dec=0,pre='−',suf='',c='w'),dict(l='Gleicher Einsatz',v=7,dec=0,pre='−',suf='',c='a')]
    s5=barsf('Nach derselben Serie',items,127,d=4.0)
    return B('2026-12-15_verdoppeln','MYTHOS · VERDOPPELN','−127 Einheiten','nach 7 Verlusten',[s1,s2,s3,s4,s5],pun(['7 statt 127.','a']),END('Sportwetten Radar'),bpm=100,key=2,prog=1)

@reg('2026-12-19_stichprobe')
def _():
    r=random.Random(11); flips=[r.random()<.5 for _ in range(500)]
    xs=[1]+list(range(5,501,5)); ys=[]
    for n in xs: ys.append(sum(flips[:n])/n)
    ys=[min(max(y,.2),.8) for y in ys]
    s1=bigf('Kurze Serie gegen lange Serie',10,0,' vs. 500',top='TIPPS',fr=2,c='a',fs=210,mw=760,d=3.2,sub='Wem würdest du glauben?',subT=1.3)
    seq=[1,0,1,1,0,0,1,0,1,0]
    s2=dotsf('10 Münzwürfe',seq,10,.3,2.4,'KOPF','ANTEIL',d=3.8,note='Reiner Zufall, 50 %',noteT=2.5,sym=['K','Z'])
    s3=barsf('Bei einer fairen Münze',[dict(l='7 oder mehr Treffer von 10',v=17.2,dec=1,suf=' %',c='a',n='Fast jeder Sechste.')],25,d=3.2)
    s4=barsf('Bei einer fairen Münze',[dict(l='8 oder mehr Treffer von 10',v=5.5,dec=1,suf=' %',c='b',n='Auch das passiert regelmäßig.')],25,d=3.0)
    calls=[dict(s=.9,e=2.2,x=10,l1='Nach 10 Tipps',l2='stark schwankend'),dict(s=3.6,e=5.6,x=500,l1='Nach 500 Tipps',l2='nahe 50 %')]
    s5=curvef('Trefferquote einer fairen Münze',xs,ys,500,[0,100,250,500],[.3,.5,.7],6.0,'Tipps',.2,.8,calls,xu='',tstart=.3,tend=5.3)
    return B('2026-12-19_stichprobe','MYTHOS · STICHPROBE','10 vs. 500 Tipps',None,[s1,s2,s3,s4,s5],pun(['Darum zählt','t'],['jeder Tipp.','a']),END('Sportwetten Radar'),bpm=96,key=0,prog=2)

@reg('2026-12-22_marge')
def _():
    c1=dict(s=2.4,e=3.2,x=1000,l1='Nach 1.000 Wetten',l2='±0')
    c2=dict(s=2.4,e=3.2,x=1000,l1='Nach 1.000 Wetten',l2='−50')
    xs=[0,1000]
    s1=bigf('Der Unterschied zwischen 2,00 und 1,90',0.10,2,'',top='QUOTENUNTERSCHIED',c='w',fs=270,mw=720,d=3.2,sub='Klingt nach fast nichts.',subT=1.2,fr=0.02)
    s2=bigf('Faire Münze: Kopf oder Zahl',50,0,' / 50',top='MÜNZE',fr=50,c='a',fs=230,mw=720,d=2.6,sub='Jede Seite hat 50 %.',subT=.5)
    s3=curvef('Quote 2,00 · 1.000 Wetten à 1 Einheit',xs,[0,0],1000,[0,250,500,750,1000],[-50,-25,0],3.6,'Wetten',-60,10,[c1],yfmt='raw',c='a',tstart=.2,tend=2.8)
    s4=curvef('Quote 1,90 · 1.000 Wetten à 1 Einheit',xs,[0,-50],1000,[0,250,500,750,1000],[-50,-25,0],3.6,'Wetten',-60,10,[c2],yfmt='raw',c='w',tstart=.2,tend=2.8)
    s5=bigf('Auf 1.000 Wetten',50,0,'',pre='−',top='EINHEITEN IM SCHNITT',c='w',fs=270,mw=720,d=3.2,sub='Ohne einen falschen Tipp.',subT=1.2)
    return B('2026-12-22_marge','MATHE · MARGE','0,10 = 50 Einsätze',None,[s1,s2,s3,s4,s5],pun(['Das ist','t'],['die Marge.','a']),END('Sportwetten Radar'),bpm=100,key=3,prog=0)

@reg('2026-12-29_kombi')
def _():
    ps=[80*(.8**i) for i in range(6)]
    s1=bigf('Sechs Favoriten mit je 80 %',26,0,' %',top='ALLE SECHS TREFFEN',fr=80,c='b',fs=270,mw=720,d=3.4,sub='Jeder einzelne wirkt sicher.',subT=1.4)
    its=[dict(l=str(i+1),v=round(p,1),dec=1,suf='',c='a' if i<5 else 'b') for i,p in enumerate(ps)]
    s2=vbarsf('Chance in %, je ein Favorit mehr',its,85,d=4.2,xl='Favoriten in der Kombi')
    s3=barsf('Alle Tipps treffen',[dict(l='3 Favoriten',v=51.2,dec=0,suf=' %',c='a'),dict(l='10 Favoriten',v=10.7,dec=0,suf=' %',c='w')],100,d=3.6)
    s4=bigf('Chancen multiplizieren sich',26,0,' %',ring=.262,top='ALLE SECHS',c='b',fs=230,mw=720,d=3.4,sub='Jeder einzelne ist wahrscheinlich. Alle zusammen nicht.',subT=1.0,fr=26)
    return B('2026-12-29_kombi','MYTHOS · KOMBI','6 Favoriten','= 26 %',[s1,s2,s3,s4],pun(['Chancen','t'],['multiplizieren sich.','a']),END('Sportwetten Radar'),bpm=104,key=-2,prog=1)

@reg('2027-01-05_remis')
def _():
    s1=bigf('Beispielspiel im einfachen Modell',25.5,1,' %',top='REMIS',c='a',fs=250,mw=720,d=3.0,sub='Jedes 4. Spiel endet unentschieden.',subT=1.2)
    pit=dict(type='pitch',d=3.8,cap='Heim erwartet 1,5 Tore, Gast 1,2',
        players=[dict(k='h',kf=[[0,-8,14],[3.8,-8,14]],s=.1),dict(k='h',kf=[[0,-3,19],[3.8,-3,19]],s=.2),dict(k='h',kf=[[0,6,12],[3.8,6,12]],s=.3),dict(k='b',kf=[[0,-5,6],[3.8,-5,6]],s=.4),dict(k='b',kf=[[0,4,8],[3.8,4,8]],s=.5)],
        bubbles=[dict(txt='Heim 1,5 Tore',x=-3,y=24,c='a',s=.5),dict(txt='Gast 1,2 Tore',x=-3,y=31,c='b',s=1.3)],
        ball=[[0,0,16],[3.8,0,16]],snd=[])
    s3=barsf('So endet das Beispielspiel',[dict(l='Heimsieg',v=44.1,dec=1,suf=' %',c='b'),dict(l='Remis',v=25.5,dec=1,suf=' %',c='a'),dict(l='Auswärtssieg',v=30.4,dec=1,suf=' %',c='b')],50,d=3.8)
    s4=barsf('Einzelne Ergebnisse',[dict(l='0:0',v=6.7,dec=1,suf=' %',c='m'),dict(l='1:1',v=12.1,dec=1,suf=' %',c='a')],15,d=3.2)
    return B('2027-01-05_remis','SPIELFELD · REMIS','Jedes 4. Spiel','endet Remis',[s1,pit,s3,s4],pun(['Das Unentschieden','t'],['wird fast immer','t'],['unterschätzt.','a']),END('Sportwetten Radar'),bpm=96,key=1,prog=2)

@reg('2027-01-06_versprechen')
def _():
    it=[dict(h='Live-Analyse',b='ok'),dict(h='Offene Ergebnisse',b='ok'),dict(h='Entscheidung bei dir',b='ok')]
    return B('2027-01-06_versprechen','HINTER DEN KULISSEN · VERSPRECHEN','Was wir dir','nicht verkaufen',
        [wordf('Keine Garantie.',3.0,'w'),wordf('Keine sicheren Tipps.',3.0,'w'),wordf('Keine geschönten Zahlen.',3.2,'w'),stepsf('Was es gibt',it,d=5.0)],
        pun(['Ab 8. Januar.','a'],['Nur ab 18.','t']),END('Sportwetten Radar'),bpm=92,key=0,prog=0)

@reg('2027-01-08_launch')
def _():
    it=[dict(h='Spiel läuft',b='1'),dict(h='Daten und Quoten',b='2'),dict(h='Abweichung',b='3'),dict(h='Meldung per Telegram',b='4'),dict(h='Ergebnis öffentlich',b='5')]
    return B('2027-01-08_launch','START · HEUTE','Ab heute live',None,
        [wordf('Ab heute live',2.6,'a',fs=150),stepsf('So läuft es',it,d=5.2,tl=True),wordf('Treffer und Nieten, alles im Kanal',3.2,'t',fs=92),wordf('Alle Infos auf der Website',3.0,'b',fs=96)],
        pun(['Die Entscheidung','t'],['bleibt bei dir.','a']),END('Sportwetten Radar',None,'18+ · Keine Gewinngarantie · check-dein-spiel.de'),bpm=104,key=2,prog=1)

@reg('2027-01-09_meldung')
def _():
    rows=[['Minute','67'],['Spielstand','1:0'],['Markt','Über 1,5 Tore'],['Quote','1,55'],['Grund','Druckphase']]
    it=[dict(h='Minute und Spielstand',s='Wann und wie steht es?',b='1'),dict(h='Markt und Quote',s='Worauf, zu welchem Preis?',b='2'),dict(h='Grund',s='Warum schlägt das Modell an?',b='3')]
    return B('2027-01-09_meldung','SO GEHT\'S · MELDUNG','So liest du','eine Meldung',
        [msgf('Beispiel-Meldung',rows,d=4.2,hl=3),stepsf('Drei Dinge zuerst',it,d=4.6),wordf('Zu spät gesehen?',2.8,'t',fs=110,sub='Quote vergleichen, nicht hinterherlaufen.',subT=.8),wordf('Jede Meldung landet im Ergebnis-Kanal',3.0,'a',fs=92)],
        pun(['Lesen. Prüfen.','t'],['Selbst entscheiden.','a']),END('Sportwetten Radar',None,'Beispiel · 18+ · Keine Gewinngarantie'),note='Beispiel · keine Empfehlung',bpm=100,key=-3,prog=2)

@reg('2027-01-10_regeln')
def _():
    items=[dict(l='Verdoppeln',v=127,dec=0,pre='−',suf='',c='w'),dict(l='Gleicher Einsatz',v=7,dec=0,pre='−',suf='',c='a')]
    return B('2027-01-10_regeln','VERANTWORTUNG · REGELN','3 Regeln','vor dem Anpfiff',
        [wordf('3 Regeln',2.2,'a',fs=170),wordf('1 · Monatslimit festlegen',3.0,'t',fs=96),wordf('2 · Einsatz bleibt gleich',3.0,'t',fs=96),wordf('3 · Stoppzeit setzen',3.0,'t',fs=96),barsf('Nach 7 Verlusten in Folge',items,127,d=4.0)],
        pun(['Regeln vorher.','a'],['Nicht danach.','t']),END('Sportwetten Radar',None,'18+ · Keine Gewinngarantie · check-dein-spiel.de'),note='Hilfe: check-dein-spiel.de · 0800 1 37 27 00 (kostenfrei)',bpm=92,key=0,prog=0)


@reg('2026-12-31_rueckblick')
def _():
    it=[dict(h='1. Dezember: Erste echte Wetten',s='Ab jetzt zählt der echte Zeitpunkt.',b='1'),dict(h='Seitdem: Jedes Ergebnis wird öffentlich',s='Im Ergebnis-Kanal auf Telegram.',b='2'),dict(h='8. Januar 2027: Der Start',s='Live-Wetten-Analyse für Fußball per Telegram.',b='3')]
    return B('2026-12-31_rueckblick','HINTER DEN KULISSEN · RÜCKBLICK','2026 in Bildern:','Der Weg zum Start',
        [wordf('2026 in drei Stationen',2.6,'a',fs=120),stepsf('Der Weg zum Start',it,d=6.6,tl=True),wordf('Danke für 2026.',2.8,'t',fs=120,sub='Auf ein ehrliches 2027.',subT=.9)],
        pun(['Ein Jahr.','t'],['Ein Plan.','a']),END('Danke für 2026.','Auf ein ehrliches 2027.','18+ · Keine Gewinngarantie'),bpm=96,key=0,prog=1)

@reg('2027-01-09_breakeven')
def _():
    s1=bigf('60 % Treffer und trotzdem im Minus?',60,0,' %',top='TREFFERQUOTE',fr=40,c='a',fs=270,mw=720,d=3.4,sub='Klingt nach einem guten Wert.',subT=1.3)
    items=[dict(l='Trefferquote',v=60,dec=0,suf=' %',c='a'),dict(l='Break-even bei Quote 1,60',v=62.5,dec=1,suf=' %',c='w')]
    s2=barsf('Die Gewinnschwelle liegt höher',items,70,d=4.2)
    s3=bigf('Nach 100 Wetten à 1 Einheit',4,0,'',pre='−',top='EINHEITEN',c='w',fs=270,mw=720,d=3.4,sub='60 Treffer bei Quote 1,60.',subT=1.2)
    s4=wordf('Break-even = 1 ÷ Quote',3.2,'b',fs=100,sub='1 ÷ 1,60 = 62,5 %',subT=.9)
    return B('2027-01-09_breakeven','MATHE · BREAK-EVEN','60 % Treffer',None,[s1,s2,s3,s4],pun(['Die Quote','t'],['entscheidet mit.','a']),END('Sportwetten Radar',None,'Rechenbeispiel · 18+ · Keine Gewinngarantie'),bpm=100,key=2,prog=0)

# ---------- Reel 4: Wochenbilanz aus echten Ergebnissen (Ergebnis-Regeln: nur "n von m", keine Prozente/Summen/Beträge) ----------
import json, datetime
WT=['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag']
@reg('2026-12-23_schwache-tage')
def _():
    n=40; pwin=.55
    for sd in range(1,500):
        r=random.Random(sd); seq=[1 if r.random()<pwin else 0 for _ in range(n)]
        run=m=0
        for x in seq:
            run=0 if x else run+1; m=max(m,run)
        if m==4 and 20<=sum(seq)<=24: break
    q=1-pwin;k=4;st=[0.0]*k;st[0]=1.0;hit=0.0
    for _ in range(n):
        nx=[0.0]*k
        for j in range(k):
            nx[0]+=st[j]*pwin
            if j+1<k: nx[j+1]+=st[j]*q
            else: hit+=st[j]*q
        st=nx
    p=round(hit*100,0)
    s1=bigf('4 Pleiten in Folge bei 55 % Trefferquote',p,0,' %',top='SO OFT IN 40 WETTEN',fr=30,c='w',sub='Auch ein guter Durchschnitt hat schwache Phasen.',d=3.6,subT=1.3)
    s2=dotsf('Simulation: 40 Wetten, Trefferquote 55 % (grün = Treffer)',seq,10,.3,3.0,'TREFFER','TREFFERQUOTE',d=4.2,note='Eine Serie aus 4 Verlusten ist normal.',noteT=2.8)
    return B('2026-12-23_schwache-tage','MYTHOS · SCHWACHE TAGE','Auch gute Systeme','haben schwache Tage',[s1,s2],pun(['Schwache Phasen','t'],['sind normal.','a']),END('Zufall schwankt.','Das ist kein Fehler.','Simulation, vereinfachtes Modell · 18+ · Keine Gewinngarantie'),bpm=100,key=1,prog=0)

def wochenbilanz(von, medien='/home/claude/medien'):
    """von = Montag (JJJJ-MM-TT). Liest daten/ergebnisse.json (Tage der Woche, Live-Wetten). Exit 3 bei unvollständigen Daten."""
    d0=datetime.date.fromisoformat(von); tage={x['datum']:x for x in json.load(open(f'{medien}/daten/ergebnisse.json'))['tage']}
    rows=[]
    for i in range(7):
        ds=(d0+datetime.timedelta(days=i)).isoformat()
        if ds not in tage: print('FEHLT',ds); sys.exit(3)
        l=tage[ds]['live']; rows.append((ds,i,int(l['treffer']),int(l['wetten'])))
    akt=[r for r in rows if r[3]>0]
    if not akt: print('keine Wetten in der Woche'); sys.exit(3)
    worst=min(akt,key=lambda r:(r[2]/r[3],r[2],-r[3]))
    n,m=worst[2],worst[3]; N=sum(r[2] for r in akt); M=sum(r[3] for r in akt)
    end=d0+datetime.timedelta(days=6); name=f'{(end+datetime.timedelta(days=1)).isoformat()}_wochenbilanz'
    s1=bigf('Aus den echten Ergebnissen der Woche',n,0,f' von {m}',top='UNSER SCHLECHTESTER TAG',c='w',fs=230,mw=760,d=3.4,sub=WT[worst[1]],subT=1.0)
    items=[dict(l=WT[r[1]][:2],v=r[2],dec=0,suf=f' von {r[3]}',c='w' if r is worst else 'a') for r in akt]
    s2=barsf('Jeder Tag der Woche: Treffer von Wetten',items,max(r[3] for r in akt),d=4.6)
    s3=bigf('Die ganze Woche',N,0,f' von {M}',top='WOCHE · TREFFER',c='a',fs=230,mw=760,d=3.4,sub='Alle Tage zählen.',subT=1.2)
    cfg=B(name,'AUSWERTUNG · WOCHENBILANZ','Unser schlechtester','Tag der Woche',[s1,s2,s3],pun(['Auch dieser','t'],['Tag zählt.','a']),END('Sportwetten Radar',None,'18+ · Keine Gewinngarantie'),note='Aus den echten Ergebnissen der Woche · keine Empfehlung',bpm=96,key=0,prog=1)
    fm=lambda dd:f'{dd.day:02d}.{dd.month:02d}.'
    cap=(f"Welcher Tag wäre bei dir der schlechteste gewesen?\n\nWochenbilanz {fm(d0)} bis {fm(end)}: {N} von {M} Treffern. Schlechtester Tag: {WT[worst[1]]} mit {n} von {m}. Jede Auswertung steht vollständig im Ergebnis-Kanal, Link in der Bio.\n\n"
         "18+ · Keine Gewinngarantie. Wetten kann Geld kosten. Hilfe bei Spielproblemen: check-dein-spiel.de\n\n#Fußball #Statistik #Analyse")
    return cfg, cap, dict(worst=WT[worst[1]],n=n,m=m,N=N,M=M)

if __name__=='__main__':
    mode,name=sys.argv[1],sys.argv[2]
    if mode in ('wochen-frames','wochen-video'):
        cfg,cap,info=wochenbilanz(name); print(info)
        if mode=='wochen-frames':
            frames(cfg,[0.0,1.0,5.0,9.5,13.0]); print(cfg['name'],cfg['dur'])
        else:
            out=video(cfg,'/home/claude/medien/immersiv'); open(f"/home/claude/medien/immersiv/{cfg['name']}.json",'w').write(json.dumps(dict(caption=cap,info=info),ensure_ascii=False,indent=1)); print(out)
        sys.exit(0)
    cfg=V[name]()
    if mode=='frames':
        ts=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
        if ts is None:
            ts=[0.0,.5]
            for S in cfg['scenes']: ts+=[S['t0']+S['d']*.7]
            ts+=[cfg['punch']['t0']+1.0,cfg['end']['t0']+1.5]
        frames(cfg,ts); print(name,cfg['dur'],ts)
    else: print(video(cfg,'/home/claude/medien/immersiv'))
