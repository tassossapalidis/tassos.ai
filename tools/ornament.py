"""Generates the tassos.ai ornament set. Run from the project root: python3 tools/ornament.py
Needs Pillow for the PNG versions. Everything is drawn from the motifs below."""
import math, os, random
OUT='assets/ornament'; ICON='assets/icons'; MARK='assets/mark'
for d in (OUT,ICON,MARK): os.makedirs(d,exist_ok=True)
C=dict(ink='#08060F',night='#110E25',indigo='#362A66',violet='#7E72AE',ruby='#DE1E42',wine='#5E1730',
       emerald='#26A781',pine='#0A4731',gold='#E0B04A',bone='#E5E0CB')
K={'k':'ink','n':'night','i':'indigo','v':'violet','r':'ruby','w':'wine','e':'emerald','p':'pine','g':'gold','b':'bone'}
class Grid:
    def __init__(s,w,h,bg=None): s.w,s.h=w,h; s.d=[[bg]*w for _ in range(h)]
    def put(s,x,y,c):
        if 0<=x<s.w and 0<=y<s.h: s.d[y][x]=c
    def stamp(s,m,cx,cy,rot=False,swap=None):
        h,w=len(m),len(m[0])
        for j in range(h):
            for i in range(w):
                c=m[j][i]
                if c=='.': continue
                if swap: c=swap.get(c,c)
                x,y=(i-w//2,j-h//2); x,y=(y,x) if rot else (x,y); s.put(cx+x,cy+y,c)
    def save(s,path,scale=4):
        runs={}
        for y,row in enumerate(s.d):
            x=0
            while x<s.w:
                c=row[x]; a=x
                while x<s.w and row[x]==c: x+=1
                if c: runs.setdefault(c,[]).append(f'M{a} {y}h{x-a}v1h-{x-a}z')
        p=''.join(f'<path fill="{C[K[c]]}" d="{"".join(r)}"/>' for c,r in runs.items())
        open(path+'.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" shape-rendering="crispEdges">{p}</svg>')
        try: from PIL import Image
        except ImportError: return
        im=Image.new('RGBA',(s.w,s.h)); px=im.load()
        for y in range(s.h):
            for x in range(s.w):
                c=s.d[y][x]
                if c: h=C[K[c]]; px[x,y]=tuple(int(h[i:i+2],16) for i in(1,3,5))+(255,)
        im.resize((s.w*scale,s.h*scale),Image.NEAREST).save(path+'.png',optimize=True)
def mir(rows): return [r+r[-2::-1] for r in rows]          # left half incl. centre column
def quad(rows): m=mir(rows); return m+m[-2::-1]
CARN=mir(['...g...g','..grg.gr','.grrrgrr','.grwrrrw','..grwrwr','...grrrg','.e..grgb','ee...ggb','.eee...e','...eee.e','.....eee','.......e'])
TULIP=mir(['.....r','.r...r','.rr.rw','.rrrrw','.rrrwg','..rrwg','...rrr','.e...e','.ee..e','..ee.e','...eee','.....e'])
ROSE=quad(['...ggg','.ggrrr','.grrwr','grrwgg','grwgbb','grrgbk'])
SEED=quad(['..g','.ge','geb']); DOT=quad(['.v','vb']); PLUS=quad(['.e','eg']); PIP=['g']
CHIP=quad(['...e.e','..eeee','.eepppp'[:6],'eepggg','.epgkk','eepgkr'])
BIG=quad(['.........g','........gr','...gg..grr','..grrg.grw','..grrrggrw','...grrwgww','....gwwwgg','..gggggwgb','.grrrwwgbb','grrwwwgbbk'])
def rug(W=321,H=201):
    g=Grid(W,H); cx,cy=W//2,H//2
    for y in range(H):
        for x in range(W):
            d=min(x,y,W-1-x,H-1-y); hor=min(y,H-1-y)<=min(x,W-1-x); t=abs((x-cx) if hor else (y-cy))
            if d<2: c='k'
            elif d<7: c='p' if (d in(2,6) or (t+d)%6>1) else 'g'
            elif d==7: c='g'
            elif d<27: c='i'
            elif d==27: c='g'
            elif d<33: c='r' if abs(t%10-5)>(d-28) else 'k'
            elif d==33: c='g'
            else:
                a,b=abs(x-cx),abs(y-cy); m=a//4*2+b//2*2; e=(W//2-34-a)//4*2+(H//2-34-b)//2*2
                c='n'
                if m<=54: c='g' if m>=52 else 'k' if m>=48 else 'r'
                if m<=34: c='g' if m>=32 else 'p'
                if m<=18: c='g' if m>=16 else 'k'
                if e<=28: c='g' if e>=26 else 'k' if e>=24 else 'w'
            g.d[y][x]=c
    def q(m,dx,dy,**k):
        for sx in {1,-1}:
            for sy in {1,-1}: g.stamp(m,cx+sx*dx,cy+sy*dy,**k)
    # field lattice: small repeated knots, changing by zone
    for j in range(0,H//2,6):
        for i in range(0,W//2,6):
            for sx in(1,-1):
                for sy in(1,-1):
                    x,y=cx+sx*(i+(j//6%2)*3),cy+sy*j
                    if not(38<=x<W-38 and 38<=y<H-38): continue
                    a,b=abs(x-cx),abs(y-cy); m=a/2+b; e=(W//2-34-a)/2+(H//2-34-b)
                    if 37<m<45: g.stamp(['.g.','gwg','.g.'] if (i+j)//6%3 else ['.b.','bkb','.b.'],x,y)
                    elif 21<m<30: g.stamp(['.e.','ege','.e.'],x,y)
                    elif m>58 and e>32: g.stamp(['.v.','v.v','.v.'] if (i//18+j//18)%2 else ['.e.','e.e','.e.'],x,y)
                    elif e<21: g.stamp(['.r.','rgr','.r.'],x,y)
    # circuit traces leaving the medallion
    def trace(pts,c='g'):
        for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
            n=max(abs(x1-x0),abs(y1-y0))
            for k in range(n+1):
                x,y=x0+round((x1-x0)*k/n),y0+round((y1-y0)*k/n)
                for sx in(1,-1):
                    for sy in(1,-1):
                        for ox,oy in((0,0),(1,0),(-1,0),(0,1),(0,-1)):
                            X,Y=cx+sx*x+ox,cy+sy*y+oy
                            if (ox or oy) and g.d[Y][X] in 'gc': continue
                            g.put(X,Y,c if not(ox or oy) else 'k')
    for pts in ([(62,24),(78,40),(78,54)],[(84,13),(100,29),(114,29)],[(42,34),(52,44),(52,58)],[(100,5),(108,13),(119,13)]):
        trace(pts); q(quad(['kkk','kgg','kgr']),*pts[-1])
    g.stamp(BIG,cx,cy); q(ROSE,50,0); q(ROSE,0,25); q(CHIP,82,0)
    # border flowers joined by a stepped vine
    def border(L,fixed,rot):
        n=2*round((L-34)/48); P=(L-34)/n
        for i in range(n+1):
            t=round(17+i*P); m=ROSE if i%2==0 else CHIP
            for f in (17,fixed): g.stamp(m,*((f,t) if rot else (t,f)))
            if i<n:
                for k in range(7,round(P)-6):
                    z=round(4*math.sin(2*math.pi*(k-6)/(P-12)))*(1 if i<n/2 else -1)
                    for f in(17,fixed):
                        for o,c in((0,'g'),(-1,'e'),(1,'e')):
                            if o and k%5: continue
                            g.put(*((f+z+o,t+k) if rot else(t+k,f+z+o)),c)
    border(W,H-18,False); border(H,W-18,True)
    return g
def glitch(g,seed=7):
    """Rows slip sideways and break into scanlines towards the right edge."""
    r=random.Random(seed); o=Grid(g.w,g.h); y=0
    while y<g.h:
        n=r.choice([1,2,3,5,8,13]); sl=r.choice([0,0,0,0,3,-4,7,-9,14]); cut=r.randint(int(g.w*.62),g.w)
        for j in range(y,min(g.h,y+n)):
            for x in range(g.w):
                s=x-(sl if x>g.w*.45 else 0)
                if not 0<=s<g.w: continue
                c=g.d[j][s]
                if x>cut:
                    k=(x-cut)/(g.w*.33)
                    if j%2 or r.random()<k**.7: c=None
                o.d[j][x]=c
        y+=n
    return o
def field(sz=48):
    g=Grid(sz,sz,None)
    for y in range(sz):
        for x in range(sz):
            a=abs((x%sz)-sz//2)+abs((y%sz)-sz//2)
            if a==sz//2-1 and (x+y)%2==0: g.d[y][x]='i'
    for y in range(0,sz,6):
        for x in range(0,sz,6):
            a=abs(x-sz//2)+abs(y-sz//2)
            for ox,oy in((1,0),(-1,0),(0,1),(0,-1)): 
                if a!=sz//2: g.d[(y+oy)%sz][(x+ox)%sz]='i' if a<sz//2 else 'p'
    g.stamp(ROSE,sz//2,sz//2,swap={'g':'v','r':'i','w':'n','b':'v','k':'n'})
    for ox in(0,sz):
        for oy in(0,sz): g.stamp(CHIP,ox,oy,swap={'e':'p','p':'n','g':'e','k':'n','r':'e'})
    return g
def strip(P=48,H=21):
    g=Grid(P,H,'i')
    for x in range(P):
        for y in(0,H-1): g.d[y][x]='g'
        for y in(1,H-2): g.d[y][x]='k'
        for y in(2,H-3): g.d[y][x]='r' if x%4<2 else 'k'
        z=H//2+round(4*math.cos(2*math.pi*x/P)); g.put(x,z,'g')
        if x%6==0: g.put(x,z-1,'e');g.put(x,z+1,'e')
    for ox in(0,P): g.stamp(ROSE,ox,H//2)
    g.stamp(CHIP,P//2,H//2); return g
def one(m,pad=1,swap=None):
    g=Grid(len(m[0])+2*pad,len(m)+2*pad); g.stamp(m,g.w//2,g.h//2,swap=swap); return g
def turn(g):
    o=Grid(g.h,g.w); o.d=[[g.d[g.h-1-x][y] for x in range(g.h)] for y in range(g.w)]; return o   # quarter turn: right edge becomes the bottom
R=rug(); R.save(f'{OUT}/rug',4); F=glitch(R); F.save(f'{OUT}/rug-glitch',4); turn(F).save(f'{OUT}/rug-glitch-tall',4)
# the runner: panels whose lengths, with the gap after them, are multiples of 48 knots, the repeat of the border.
# site.js lays them end to end until the rug is as long as the page.
STEP=48; SIDE=34; GAP=12; TAIL=110
PANELS=[ # name, steps, outer, inner, corner, centre motif (no colours: a plain band)
 ('red',2,'r','p','w',BIG),('indigo',3,'i','w','p',ROSE),('band',1,'','','',None),('emerald',2,'p','r','i',CHIP),('oxblood',3,'w','i','p',CARN)]
ORDER=['red','indigo','band','emerald','oxblood','band']
def runner(W=201):
    size=[n*STEP-GAP for _,n,*_ in PANELS]+[TAIL]; H=2*SIDE+sum(size)+GAP*len(PANELS)
    g=Grid(W,H); L=SIDE+48*41; f=turn(rug(L,W))              # borrow the border from a much longer rug
    for y in range(H):
        for x in range(W):
            d=min(x,y,W-1-x,H-1-y)
            if d<SIDE:
                g.d[y][x]=f.d[y if y<H-SIDE-TAIL else L-H+y][min(x,W-1-x)]
                if 28<=d<33 and d==min(x,W-1-x): g.d[y][x]='r' if abs(y%12-6)>d-28 else 'k'   # 12 divides the repeat
    cx=W//2; hw=cx-SIDE; at=SIDE; where={}
    for (name,_,c1,c2,c3,mid),L in zip(PANELS+[('end',0,'i','w','p',TULIP)],size):
        n=1; gap=name!='end'; where[name]=[at,at+L+GAP*gap]
        if name=='band':
            for y in range(at,at+L):
                for x in range(SIDE,W-SIDE):
                    k=min(y-at,at+L-1-y); g.d[y][x]='g' if k==0 else 'k' if k==1 else 'g' if k==2 else 'e' if k<5 and abs(x-cx)%6<3 else 'p'
            for i in range(-3,4): g.stamp(CHIP if i%2 else ROSE,cx+i*20,at+L//2)
        hh=L/n/2 if name!='band' else 0; z=4 if hh>60 else 2 if hh>30 else 1        # finer steps on shorter panels
        for y in range(at,at+L if hh else at):
            cy=at+hh*(2*min(n-1,int((y-at)/(2*hh)))+1)
            for x in range(SIDE,W-SIDE):
                q=(abs(x-cx)//2*2)+(int(abs(y-cy))//z*z)*hw/hh; c='n'
                if q<=58: c='g' if q>=54 else 'k' if q>=50 else c1
                if q<=36: c='g' if q>=32 else c2
                if q<=18: c='g' if q>=15 else 'k'
                if 2*hw-q<=30: c='g' if 2*hw-q>=26 else 'k' if 2*hw-q>=23 else c3
                g.d[y][x]=c
        for i in range(n if hh else 0):
            cy=round(at+hh*(2*i+1))
            for j in range(0,int(hh),6):
                for k in range(0,hw,6):
                    for sx in(1,-1):
                        for sy in(1,-1):
                            dx,dy=k+(j//6%2)*3,j; x,y=cx+sx*dx,cy+sy*dy; q=dx+dy*hw/hh
                            if dx>hw-3 or not at+2<=y<at+L-2: continue
                            if 40<q<47: g.stamp(['.g.','gwg','.g.'] if c1!='w' else ['.g.','grg','.g.'],x,y)
                            elif 22<q<29: g.stamp(['.e.','ege','.e.'] if c2=='p' else ['.v.','vbv','.v.'] if c2=='i' else ['.g.','gbg','.g.'],x,y)
                            elif 63<q<98: g.stamp(['.v.','v.v','.v.'] if (k//18+j//18)%2 else ['.e.','e.e','.e.'],x,y)
                            elif q>112: g.stamp(['.r.','rgr','.r.'] if c3=='w' else ['.e.','ege','.e.'] if c3=='p' else ['.v.','vgv','.v.'],x,y)
            g.stamp(mid,cx,cy)
            for sx in(1,-1): g.stamp(CHIP,cx+sx*43,cy)
            if hh<30: continue                               # short panels stay simple
            r=round(26*hh/hw)
            for sy in(1,-1):
                if r>14: g.stamp(ROSE,cx,cy+sy*r)
            for sx in(1,-1):
                for sy in(1,-1):                             # circuit traces
                    y0=round(.62*hh)
                    if y0+24>=hh-3: continue
                    for t in range(24):
                        x,y=cx+sx*(26+min(t,14)),cy+sy*(y0+t)
                        for ox in(-1,1): g.put(x+ox,y,'k')
                        g.put(x,y,'g')
                    g.stamp(quad(['kkk','kgg','kgr']),cx+sx*40,cy+sy*(y0+24))
        at+=L
        if gap:
            for j in range(GAP):
                for x in range(SIDE,W-SIDE):
                    t=abs(x-cx); g.d[at+j][x]='g' if j in(0,GAP-1) else 'r' if abs(t%10-5)>abs(j-5.5) else 'k'
            at+=GAP
    return g,where
N,where=runner()
# a finished rug, for browsers without scripts
whole=Grid(N.w,1); whole.d=N.d[:SIDE]+[r for n in ORDER*2 for r in N.d[where[n][0]:where[n][1]]]+N.d[where['end'][0]:]; whole.h=len(whole.d); whole.save(f'{OUT}/runner',2)
# the runner as text, one letter per knot (left half only, it is symmetrical), for site.js
half=N.w//2+1
assert all(r==r[::-1] for r in N.d), 'runner must mirror left to right'
open(f'{OUT}/runner-grid.js','w').write('window.RUG={w:%d,h:%d,step:%d,panels:%s,order:%s,colors:%s,knots:"%s"};\n'%(N.w,N.h,STEP,str(where).replace(' ',''),str(ORDER).replace(' ',''),str({k:C[v] for k,v in K.items()}).replace(' ',''),''.join(''.join(r[:half]) for r in N.d)))
field().save(f'{OUT}/field-tile',2); strip().save(f'{OUT}/border-tile',3)
for n,m in dict(carnation=CARN,tulip=TULIP,rose=ROSE,chip=CHIP,medallion=BIG,seed=SEED).items(): one(m).save(f'{OUT}/motif-{n}',8)
# section icons: 17x17, gold outline with one jewel colour
IC=dict(
 work=mir(['.ggggggg.'[:9],'gkkkkkkkk','gkeekkeek','gkeeekkee','gkkeeekkk','gkkkeeekk','gkeekkeee','gkeeekkeb','gkeekkeee','gkkkeeekk','gkkeeekkk','gkeeekkee','gkeekkeek','gkkkkkkkk','ggggggggg','g.g.g.g.g','g.g.g.g.g']),
 writing=mir(['....ggggg','....gvvvv','....gvvvv','....ggggg','...grrrrr','..grrrrrr','..grrrrrr','..grrrrrk','...grrrkg','...grrrrk','....grrrw','....grrrw','.....grrw','.....grrw','......grw','.......gw','........g']),
 bio=quad(['......ggg','....ggiii','...giiiii','..giiiiii','.giiiibbb','.giiibbbb','giiibbvvv','giiibvvkk','giiibvkkk']),
 contact=mir(['.........','.........','ggggggggg','gwwwwwwww','grwwwwwww','grrwwwwww','grrrwwwww','grrrrwwww','grrrrrwgg','grrrrrggb','grrrrrwgb','grrrrwwwg','grrrwwwww','grrwwwwww','ggggggggg','.........','.........']))
for n,m in IC.items(): one(m).save(f'{ICON}/{n}',6)
# entry icons, one per job, project and degree, drawn from what each is about
def art(rows=None,*boxes):
    """17x17: optional mirrored rows, then (x,y,w,h,colour) boxes on top."""
    g=Grid(17,17)
    if rows: g.stamp(mir(rows),8,8)
    for x,y,w,h,c in boxes:
        for j in range(h):
            for i in range(w): g.put(x+i,y+j,c)
    return [[c or '.' for c in r] for r in g.d]
_='.........'
ENTRY=dict(
 safety=art(['........g','.....ggge','.ggggeeee']+['.geeeeeee']*7+['..geeeeee']*2+['...geeeee','....geeee','.....geee','......gge','........g'],
   *[(x,y,1,3,'k') for x,y in((4,7),(5,8),(6,9),(7,10),(8,9),(9,8),(10,7),(11,6),(12,5))]),                       # shield and check
 ads=art(None,(1,6,4,5,'g'),(2,7,3,3,'v'),*[(x,8-(x-3)//2,1,2*((x-3)//2)+1,'g') for x in range(5,13)],*[(x,9-(x-3)//2,1,2*((x-3)//2)-1,'r') for x in range(5,13)],
   (12,2,2,13,'g'),(4,11,3,4,'g'),(5,11,1,3,'v'),(15,8,2,1,'e'),(15,5,1,1,'e'),(16,4,1,1,'e'),(15,11,1,1,'e'),(16,12,1,1,'e')),     # megaphone
 investigate=art(None,(4,1,6,1,'g'),(4,12,6,1,'g'),(1,4,1,6,'g'),(12,4,1,6,'g'),(2,3,1,8,'g'),(11,3,1,8,'g'),(3,2,8,1,'g'),(3,11,8,1,'g'),(3,3,8,8,'n'),
   (4,8,1,2,'e'),(6,6,1,4,'e'),(8,4,1,6,'r'),(10,7,1,3,'e'),*[(11+d,11+d,2,2,'g') for d in range(5)]),                                # magnifier over a chart
 fairness=art([_,'........g','..ggggggg','..g....gg','.g.g....g','.g.g....g','g...g...g','g...g...g','rrrrr...g','.rrr....g']+['........g']*4+['......ggg','....ggggg',_],
   (12,8,5,1,'e'),(13,9,3,1,'e')),                                                                                # balanced scales
 health=art([_,'..gggg...','.grrrrg..','grrrrrrg.','grrrrrrrg','grrrrrrrr','grrrrrrrr','grrrrrrrr','.grrrrrrr','.grrrrrrr','..grrrrrr','...grrrrr','....grrrr','.....grrr','......grr','.......gr','........g'],
   *[(x,y,1,h,'b') for x,y,h in((2,8,1),(3,8,1),(4,8,1),(5,6,3),(6,5,2),(7,6,4),(8,9,3),(9,8,4),(10,7,2),(11,7,2),(12,8,1),(13,8,1),(14,8,1))]),                                                                                  # heart and pulse
 news=art([_,'.gggggggg']+['.gnnnnnnn']*13+['.gggggggg',_],(3,3,11,2,'b'),*[(3,y,5,1,'v') for y in(7,9,11,13)],*[(9,y,5,1,'r') for y in(7,9,11,13)]),  # article with two leanings
 traffic=art(['.....gggg']+['.....gkkk']*15+['.....gggg'],(7,2,3,3,'r'),(7,7,3,3,'g'),(7,12,3,3,'e'),
   (1,4,1,9,'v'),(15,4,1,9,'v'),(3,3,2,1,'g'),(12,3,2,1,'g'),(3,13,2,1,'g'),(12,13,2,1,'g'),
   *[(x,y,3,3,'v') for x in(0,14) for y in(2,12)]),                                                               # traffic light wired as a graph
 book=art([_,_,'.ggggg...','.gwwwwgg.','.gwwwwwwg','.gwbbbbwg','.gwwwwwwg','.gwbbbbwg','.gwwwwwwg','.gwbbbbwg','.gwwwwwwg','.gwbbbwwg','.gwwwwwwg','.gggggwwg','......ggg','........g',_]),  # open book
 palm=art(['...eee...','.eeeeeee.','eeep.eeee','ep..eeeee','e..eeeeee','..eee.eee','.eep.eepg','.ep..ep.g','.e...e..g','........g','.......gg','.......gg','.......gg','.......gg','.......gg','..vvvvvgg','vvvvvvvvv'],
   (8,9,1,1,'w'),*[(7,y,3,1,'w') for y in(11,13)]),                                                               # a campus palm (Stanford); not the tree in its logo
 gates=art(['.b.......','bbb......','rrr......','wrw......','rrr.g.g.g','wrw.g.g.g','rrrgggggg','wrw.g.g.g','rrr.g.g.g','wrwggggge','rrr.g.g.g','wrw.g.g.g','rrr.g.g.g','wrw.g.g.g','rrrgggggg','bbb.g.g.g','bbb......']),   # brick piers and an iron gate (Brown); not its crest
 statistics=art(None,*[(x,15-h,2,h,'e') for x,h in((1,2),(4,7),(7,12),(8,12),(11,7),(14,2))],
   *[(x,14-h,2,1,'g') for x,h in((1,2),(4,7),(7,12),(8,12),(11,7),(14,2))],(0,15,17,1,'g')),                      # bell-shaped histogram
 maths=art(['.gggggggg'.replace('.','g')]+['giiiiiiii']*15+['ggggggggg'],(4,3,9,2,'b'),(4,12,9,2,'b'),(11,5,2,1,'b'),(11,11,2,1,'b'),
   *[(4+d,4+d,3,1,'b') for d in range(1,5)],(8,8,3,1,'b'),*[(4+d,12-d,3,1,'b') for d in range(1,5)]))             # sigma
for n,m in ENTRY.items(): one(m).save(f'{ICON}/{n}',6)
# logo: a T woven from two threads across and three down, its loose ends hanging down
L=Grid(18,18)
WEFT=[(1,'g'),(4,'e')]; WARP=[(5,14),(8,17),(11,15)]
for y,c in WEFT:
    for x in range(1,17):
        for j in(0,1): L.put(x,y+j,c)
for i,(x,end) in enumerate(WARP):
    for y in range(1,end):
        row=next((k for k,(t,_c) in enumerate(WEFT) if t<=y<=t+1),None)
        if row is not None and (i+row)%2: continue          # passes under
        for j in(0,1): L.put(x+j,y,'b')
L.save(f'{MARK}/logo',8); L.save(f'{MARK}/favicon',8)
open('assets/palette.css','w').write(':root{\n'+''.join(f'  --{k}: {v};\n' for k,v in C.items())+'}\n')
