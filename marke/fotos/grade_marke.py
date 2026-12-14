"""Einheitlicher Farblook für alle Fotos, abgeleitet aus der Markenpalette:
Tiefen = --bg #0a1620, Mitten = Petrol (Mischung --surface/--accent-dim), Lichter = --text #eef4f8 mit Hauch --accent.
Duoton-Verlauf (70 %) + Originalfarbe (30 %), Vignette, feines Korn."""
import cv2, numpy as np, os, sys
OUT='/home/claude/sportwetten-radar.net/assets/fotos/'
def hx(h): h=h.lstrip('#'); return np.array([int(h[4:6],16),int(h[2:4],16),int(h[0:2],16)],np.float32)/255  # BGR
STOPS=[(0.0,hx('#060f16')),(0.28,hx('#0a1620')),(0.55,hx('#134049')),(0.78,hx('#5f9c92')),(1.0,hx('#eef4f8'))]
def ramp(L):
    out=np.zeros(L.shape+(3,),np.float32)
    for (a,ca),(b,cb) in zip(STOPS,STOPS[1:]):
        m=(L>=a)&(L<=b); t=((L[m]-a)/(b-a))[:,None]; out[m]=ca*(1-t)+cb*t
    return out
def grade(img,gain=1.0,mix=0.3):
    f=img.astype(np.float32)/255
    L=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)
    L=np.clip(L*gain,0,1)
    L=np.clip((L-0.04)/0.96,0,1)**1.12
    duo=ramp(L)
    g=f.mean(axis=2,keepdims=True); f2=g+(f-g)*0.6  # entsättigte Originalfarbe
    o=duo*(1-mix)+f2*L[...,None]*mix
    h,w=o.shape[:2]; y,x=np.ogrid[:h,:w]
    r=np.sqrt(((x-w/2)/(w/2))**2+((y-h/2)/(h/2))**2)
    o*=np.clip(1-0.4*np.clip(r-0.5,0,1)**1.2,0,1)[...,None]
    o+=(np.random.default_rng(7).standard_normal((h,w)).astype(np.float32)*0.01)[...,None]
    return (np.clip(o,0,1)*255).astype(np.uint8)
def crop(img,ar,fx=.5,fy=.5,zoom=1.0):
    h,w=img.shape[:2]
    if w/h>ar: ch=h/zoom; cw=ch*ar
    else: cw=w/zoom; ch=cw/ar
    cw=min(cw,w); ch=min(ch,h)
    x=int((w-cw)*fx); y=int((h-ch)*fy); return img[y:y+int(ch),x:x+int(cw)]
def save(img,name,W):
    h,w=img.shape[:2]; img=cv2.resize(img,(W,int(h*W/w)),interpolation=cv2.INTER_AREA)
    cv2.imwrite(OUT+name+'.webp',img,[cv2.IMWRITE_WEBP_QUALITY,76]); return os.path.getsize(OUT+name+'.webp')//1024
SRC='original/AdobeStock_%s.jpeg'
G={}
def g(id_,gain):
    k=(id_,gain)
    if k not in G: G[k]=grade(cv2.imread(SRC%id_),gain)
    return G[k]
# Band-/Kopfbilder (quer 2400, hoch 1080)
for id_,n,gain,fx,fy,mfx in [('315920921','flutlicht',1.0,.3,.5,.25),('233792942','mast',1.1,.5,.6,.5),('384165547','rasen',1.1,.5,.6,.5),
    ('239375308','tribuene',1.1,.5,.5,.5),('119727514','netz',0.8,.5,.5,.4),('312666154','eckfahne',1.0,.62,.6,.62),('216617819','nebel',1.0,.5,.5,.4)]:
    im=g(id_,gain); print(n,save(crop(im,2.2,fx,fy),n+'-quer',2400),save(crop(im,0.75,mfx,fy),n+'-hoch',1080))
# Detailausschnitte für Karten (1200x750)
for id_,n,gain,fx,fy,z in [('315920921','d-lichter',1.0,.15,.35,2.2),('239375308','d-sitze',1.15,.5,.85,2.0),('119727514','d-netz',0.8,.5,.4,2.4),
    ('384165547','d-rasen',1.15,.5,.9,2.0),('233792942','d-linie',1.1,.5,.9,1.8),('312666154','d-fahne',1.0,.6,.7,1.8),('216617819','d-ball',1.0,.5,.75,1.8)]:
    im=g(id_,gain); print(n,save(crop(im,1.6,fx,fy,z),n,1200))

# Runde 2 (14.12.2026): neue Motive
if __name__ == '__main__':
    for id_,n,gain,fx,fy,mfx in [('528283397','tor',1.0,.6,.55,.6),('528494497','platz',1.0,.6,.6,.62),('301358273','regen',1.35,.3,.5,.3),
        ('163399622','ball',1.0,.6,.85,.6),('238229148','sitze',1.0,.5,.6,.5),('323921402','handy',1.3,.7,.55,.72)]:
        im=g(id_,gain); print(n,save(crop(im,2.2,fx,fy),n+'-quer',2400),save(crop(im,0.75,mfx,fy),n+'-hoch',1080))
    for id_,n,gain,fx,fy,z in [('323921402','k-handy',1.3,.72,.5,1.25),('301358273','k-regen',1.35,.2,.45,1.6),('163399622','k-ball',1.0,.65,.55,1.15),('238229148','k-sitze',1.0,.5,.6,1.0)]:
        im=g(id_,gain); print(n,save(crop(im,1.6,fx,fy,z),n,1200))
