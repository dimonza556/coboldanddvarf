import json, math, random, base64, io, os
from PIL import Image
S=2  # texture pixels per model pixel
OUT='/home/claude/mod/assets/kobolds_dwarves'

def rgb(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def mul(c,k): return tuple(max(0,min(255,int(v*k))) for v in c)

class Model:
    def __init__(s,name): s.name=name; s.bones=[]; s.by={}
    def bone(s,name,pivot,parent=None,rot=(0,0,0)):
        b=dict(name=name,pivot=list(pivot),parent=parent,rot=list(rot),cubes=[]); s.bones.append(b); s.by[name]=b
    def cube(s,bone,x,y,z,w,h,d,mat,inflate=0,glow=False,**kw):
        s.by[bone]['cubes'].append(dict(o=[x,y,z],size=[w,h,d],mat=mat,inflate=inflate,kw=kw,glow=glow))
    def pack(s,W=128):
        cubes=[c for b in s.bones for c in b['cubes']]
        x=y=rowh=0
        for c in sorted(cubes,key=lambda c:-(c['size'][1]+c['size'][2])):
            w,h,d=c['size']; bw,bh=2*(w+d),d+h
            if x+bw>W: x=0; y+=rowh; rowh=0
            c['uv']=[x,y]; x+=bw; rowh=max(rowh,bh)
        H=64
        while H<y+rowh: H*=2
        s.W,s.H=W,H
    def paint(s):
        img=Image.new('RGBA',(s.W*S,s.H*S),(0,0,0,0)); glow=Image.new('RGBA',img.size,(0,0,0,0))
        rnd=random.Random(7)
        for b in s.bones:
            for c in b['cubes']:
                w,h,d=c['size']; u,v=c['uv']
                faces=dict(right=(u,v+d,d,h),front=(u+d,v+d,w,h),left=(u+d+w,v+d,d,h),
                           back=(u+2*d+w,v+d,w,h),top=(u+d,v,w,d),bottom=(u+d+w,v,w,d))
                for f,(fx,fy,fw,fh) in faces.items():
                    pw,ph=fw*S,fh*S
                    for j in range(ph):
                        for i in range(pw):
                            col=texel(c['mat'],i,j,pw,ph,f,rnd,c['kw'])
                            if col is None: continue
                            k={'top':1.08,'bottom':.72}.get(f,1.0)
                            k*=1.08-.18*(j/max(1,ph-1)) if f not in('top','bottom') else 1
                            col2=mul(col,k)
                            img.putpixel((fx*S+i,fy*S+j),col2+(255,))
                            if c['glow'] or col in GLOW: glow.putpixel((fx*S+i,fy*S+j),col+(255,))
        return img,glow

EYE=rgb('ffd21f'); FIRE=rgb('ffb347'); RUNE=rgb('6fe8ff'); GLOW={EYE,FIRE,RUNE}

def texel(m,i,j,w,h,f,r,kw):
    n=1+r.uniform(-.07,.07)
    edge = i==0 or j==0 or i==w-1 or j==h-1
    def c(x,k=1): return mul(rgb(x),n*k)
    if m=='skin':
        if kw.get('face') and f=='front':
            x,y=i,j
            # brows, eyes, cheeks, forehead rune
            if y in(5,6) and (1<=x<=6 or 9<=x<=14): return c('c9c5bc')
            if y in(7,8) and (3<=x<=5 or 10<=x<=12):
                return rgb('f4f1ea') if x in(3,12) else rgb('2b4c6e')
            if y in(10,11) and (1<=x<=3 or 12<=x<=14): return c('d97b62')
            if y in(1,2) and x in(7,8): return c('a8743f')
        return c('d99c74', .8 if edge else 1)
    if m=='beard':
        k=[1.12,.95,.8,1.0][(i+(j//3))%4]
        if kw.get('braid'):
            k=1.18 if ((i+j)//3)%2 else .82
            if abs(i-w//2)<1: k=.6
        return c('8f8a86',k)
    if m=='armor':
        base='47586a'
        if kw.get('trim') and (i<2 or i>=w-2 or j>=h-2 or (kw.get('top') and j<2)):
            return c('c79a3d', .7 if edge else 1.05)
        if kw.get('emblem') and f=='front':
            dx,dy=abs(i-(w-1)/2),abs(j-h*.45)
            if 3.5<dx+dy<=5.5: return c('e0b552')
            if dx+dy<=1.6: return rgb('6fe8ff')
        k=1.12 if (i+j)%8==0 or (i-j)%8==0 else 1
        return c(base,.62 if edge else k)
    if m=='gold':
        k=.65 if edge else (1.25 if (i+j)%7<2 else 1)
        return c('c4963a',k)
    if m=='mail': return c('6d737a', 1.25 if (i%3==0 and j%2==0) else (.6 if (i+j)%2 else .9))
    if m=='steel':
        if kw.get('rune') and f in('front','back') and (i,j) in {(3,4),(4,5),(5,6),(4,7),(3,8),(6,6)}: return rgb('6fe8ff')
        return c('8b97a3', 1.4 if (i<2 or i>=w-2) and kw.get('blade') else (.65 if edge else 1.1-(j%5)*.04))
    if m=='iron': return c('454a52', 1.5 if (j<2 and i%4==1) else (.65 if edge else 1))
    if m=='leather': return c('6b4428', .65 if edge else (1.18 if j%4==0 else 1))
    if m=='wood': return c('7a5232', .75 if i%3==0 else 1)
    if m=='hole': return c('141012')
    if m=='flash': return rgb('fff2a8') if abs(i-w/2)+abs(j-h/2)<w*.4 else rgb('ffb347')
    if m=='lamp':
        if edge or i in(w//2-1,w//2): return c('5a4520')
        return rgb('ffb347')
    if m in('scale','belly'):
        if m=='belly':
            return c('c9785a', .7 if j%4==0 else 1)
        row=j//3; k=.86 if (j%4==3 and (i+row)%2) or (i+row*3)%6==0 else (1.1 if (i+row*3)%6==1 else 1)
        if kw.get('face') and f=='front' and 2<=j<=4 and (i<=2 or i>=w-3):
            return rgb('2a0d05') if i in(0,w-1) else rgb('ffd21f')
        if kw.get('face') and f in('right','left') and 2<=j<=4:
            fi = i if f=='left' else w-1-i   # i measured from the front
            if fi<=2: return rgb('2a0d05') if fi==0 else rgb('ffd21f')
        if kw.get('face') and f in('right','left') and j<=1 and (i if f=='left' else w-1-i)<=4: return c('4d130f')
        if kw.get('stripes') and f!='bottom' and (j//3 if f!='top' else j//3)%2==0: k*=.6
        return c('9a2f22',k)
    if m=='horn': return c('4a2a22', 1.3 if j%3==0 else .9)
    if m=='tooth': return c('efe3c2')
    if m=='claw': return c('2a1d1b', 1.2 if j==0 else 1)
    if m=='cloth':
        if f in('front','back') and j>h-4 and (i//2+j)%3==0: return None
        return c('a58a2e', .65 if i%5==0 else 1)
    if m=='wrap': return c('4b3b48', .65 if (i+j*2)%6<2 else 1.05)
    if m=='rope': return c('5d3f28', .7 if (i+j)%3==0 else 1.1)
    if m=='stone': return c('9a9a96', .65 if edge else 1)
    raise ValueError(m)

def dwarf():
    m=Model('dwarf'); B=m.bone; C=m.cube
    B('root',(0,0,0)); B('body',(0,8,0),'root')
    for s,sx in (('r',1),('l',-1)):
        B('leg_'+s,(3.5*sx,8,0),'root',(0,-10*sx,4*-sx))
        C('leg_'+s,3.5*sx-2.5,3,-2.5,5,5,5,'mail')
        C('leg_'+s,3.5*sx-3,0,-4,6,4,7,'iron')
    C('body',-6,8,-4,12,10,8,'armor',trim=True)
    C('body',-7,13,-4.5,14,6,9,'armor')
    C('body',-6,8,-4,12,2,8,'leather',inflate=.3)
    C('body',-2,7.5,-5.2,4,3,1,'gold')
    # skirt
    C('body',-7,4,-4.8,6,5,1,'armor',trim=True); C('body',1,4,-4.8,6,5,1,'armor',trim=True)
    C('body',-7,4,3.8,14,5,1,'armor',trim=True)
    C('body',-7,4,-3.8,1,5,8,'armor',trim=True); C('body',6,4,-3.8,1,5,8,'armor',trim=True)
    C('body',-5,16,-4,10,4,9,'gold')  # collar
    # lantern
    B('lantern',(-6,9,-3),'body')
    C('lantern',-8,4,-6,3,4,3,'lamp'); C('lantern',-8,8,-6,3,1,3,'gold'); C('lantern',-7,9,-5,1,1,1,'iron')
    B('head',(0,19,-1),'body')
    C('head',-4,18,-5,8,8,8,'skin',face=True)
    C('head',-1.5,20,-7,3,3,2,'skin')  # nose
    C('head',-5,20,-2,1,3,2,'skin'); C('head',4,20,-2,1,3,2,'skin')
    C('head',-4,21,3,8,2,1,'beard')
    C('head',-4,23,-6,3,1,1,'beard'); C('head',1,23,-6,3,1,1,'beard')
    B('whiskers',(0,19,-5),'head')
    C('whiskers',-4.5,19,-6,4,2,2,'beard'); C('whiskers',.5,19,-6,4,2,2,'beard')  # moustache
    C('whiskers',-5,18,-4,1,4,4,'beard'); C('whiskers',4,18,-4,1,4,4,'beard')
    B('beard',(0,19,-5),'head')
    C('beard',-4,15,-7,8,4,2,'beard'); C('beard',-5,16,-6,1,3,2,'beard'); C('beard',4,16,-6,1,3,2,'beard')
    C('beard',-3,13,-7.2,6,2,2,'beard')
    B('beard_tip',(0,13,-6.5),'beard')
    for x,n in ((-3.5,'beard_tip'),(.5,'beard_tip')):
        C(n,x,8,-7.5,3,5,2,'beard',braid=True)
        C(n,x,8,-7.5,3,1,2,'gold',inflate=.25)
        C(n,x+.5,5,-7.2,2,3,1,'beard',braid=True)
    for s,sx in (('r',1),('l',-1)):
        x=9*sx
        B('arm_'+s,(7*sx,17,0),'body',(0,0,40) if s=='r' else (38,0,-30))
        C('arm_'+s,x-2.5,11,-2.5,5,7,5,'mail')
        C('arm_'+s,x-3.5,15,-3.5,7,5,7,'armor',trim=True,inflate=.2)
        C('arm_'+s,x-2,19.5,-2,4,1,4,'gold')
        B('forearm_'+s,(x,12,0),'arm_'+s,(20,0,100) if s=='r' else (42,0,0))
        C('forearm_'+s,x-2.5,7,-2.5,5,5,5,'armor',trim=True,inflate=.15)
        C('forearm_'+s,x-2,4,-2,4,4,4,'iron')
    # axe (right hand) : haft points forward in hand space
    B('axe',(9,6,0),'forearm_r',(-10,0,-162))
    C('axe',8,0,-1,2,22,2,'leather')
    C('axe',7.5,-1,-1.5,3,2,3,'gold'); C('axe',7.5,15,-1.5,3,6,3,'gold',inflate=.1)
    C('axe',8.5,15,-6,1,6,5,'steel',blade=True,rune=True)
    C('axe',8.5,14,-8,1,8,2,'steel',blade=True)
    C('axe',8.5,13,-9,1,3,1,'steel',blade=True); C('axe',8.5,20,-9,1,3,1,'steel',blade=True)
    C('axe',8.5,16,1,1,4,4,'steel',blade=True)
    C('axe',8.5,15,5,1,6,2,'steel',blade=True)
    C('axe',8.5,21,-.5,1,3,1,'gold')
    # blunderbuss (left hand)
    B('gun',(-9,6,0),'forearm_l',(-80,32,26))
    C('gun',-10,5,-6,3,3,8,'gold')
    C('gun',-9.5,5.5,-11,2,2,5,'iron')
    C('gun',-10.5,4.5,-14,4,4,3,'gold'); C('gun',-9.5,5.5,-14.1,2,2,1,'hole')
    C('gun',-9,8,-4,1,2,2,'iron'); C('gun',-9.5,3,-1,2,3,2,'wood'); C('gun',-10,5,2,3,3,3,'wood')
    B('muzzle',(-8.5,6.5,-15),'gun')
    C('muzzle',-10.5,4.5,-18,4,4,4,'flash',glow=True)
    return m

def kobold():
    m=Model('kobold'); B=m.bone; C=m.cube
    B('root',(0,0,0)); B('hips',(0,11,0),'root')
    for s,sx in (('r',1),('l',-1)):
        x=3.5*sx
        B('leg_'+s,(x,11,0),'root',(40,-8*sx,0))
        C('leg_'+s,x-2,5.5,-2,4,7,4,'scale')
        B('shin_'+s,(x,6,0),'leg_'+s,(-78,0,0))
        C('shin_'+s,x-1.5,.5,-1.5,3,6,3,'scale')
        B('foot_'+s,(x,1,0),'shin_'+s,(38,0,0))
        C('foot_'+s,x-2,0,-4,4,2,5,'scale')
        for t in (-2,-.5,1):
            C('foot_'+s,x+t,0,-6,1,1,2,'claw')
    C('hips',-3.5,9,-2.5,7,4,5,'scale')
    C('hips',-4,11,-3,8,2,6,'rope')
    C('hips',-2.5,5,-3.4,5,6,1,'cloth'); C('hips',-3,6,2.4,6,5,1,'cloth')
    B('body',(0,13,0),'hips',(-12,0,0))
    C('body',-3,12,-2,6,4,4,'belly')
    C('body',-4.5,15,-3,9,6,6,'scale')
    C('body',-4,15.5,-3.6,8,5,1,'belly')
    for y,z in ((13,2),(16,3),(19,3)): C('body',-.5,y,z,1,2,2,'horn')
    B('neck',(0,20,-.5),'body',(-18,0,0))
    C('neck',-2,19,-2.5,4,6,4,'scale')
    B('head',(0,24,-1),'neck',(30,0,0))
    C('head',-3.5,23,-4,7,6,6,'scale',face=True)
    C('head',-2.5,24,-10,5,3,6,'scale')
    C('head',-3.5,28,-4.5,3,1,4,'scale'); C('head',.5,28,-4.5,3,1,4,'scale')  # brow ridges
    C('head',-2,27,-9,1,1,1,'horn'); C('head',1,27,-9,1,1,1,'horn')
    for x in (-2.4,1.4):
        for z in (-9.6,-7.6,-5.6): C('head',x,23,z,1,1,1,'tooth')
    B('jaw',(0,23.5,-3),'head',(-6,0,0))
    C('jaw',-2,22,-9,4,1,6,'belly'); C('jaw',-3,22,-4,6,2,3,'scale')
    for x in (-2,1): C('jaw',x,23,-8.8,1,1,1,'tooth')
    for s,sx in (('r',1),('l',-1)):
        B('horn_'+s,(2.5*sx,28,0),'head',(-28,18*sx,0))
        C('horn_'+s,2.5*sx-1,27,0,2,2,5,'horn'); C('horn_'+s,2.5*sx-.5,28,5,1,1,4,'horn')
        B('frill_'+s,(3.5*sx,25,0),'head',(0,35*sx,0))
        C('frill_'+s,3.5*sx-.5,23,0,1,4,3,'horn')
        x=6.5*sx
        B('arm_'+s,(5*sx,20,0),'body',(8,0,22*sx))
        C('arm_'+s,x-1.5,14,-1.5,3,7,3,'scale')
        C('arm_'+s,x-2,18.5,-2,4,3,4,'scale')
        B('forearm_'+s,(x,15,0),'arm_'+s,(40,0,-8*sx))
        C('forearm_'+s,x-1.5,9,-1.5,3,6,3,'scale')
        C('forearm_'+s,x-1.5,10,-1.5,3,4,3,'wrap',inflate=.3)
        C('forearm_'+s,x-1.5,7,-2,3,3,4,'scale')
        for z in (-2,0,1): C('forearm_'+s,x-.5,6,z,1,1,1,'claw')
    # sling in right hand
    B('sling',(6.5,8,-1),'forearm_r',(-32,0,-14))
    C('sling',6,-1,-1.5,1,9,1,'rope',inflate=-.3); C('sling',7,-1,-1.5,1,9,1,'rope',inflate=-.3)
    B('stone',(7,-1,-1),'sling')
    C('stone',5.5,-3,-2.5,3,2,3,'leather'); C('stone',6,-2,-2,2,2,2,'stone')
    # dagger in left hand
    B('dagger',(-6.5,8,0),'forearm_l',(-130,0,6))
    C('dagger',-7,5,-1,1,6,1,'leather'); C('dagger',-8,11,-1.5,3,1,2,'iron')
    C('dagger',-7,12,-1.5,1,6,2,'steel',blade=True); C('dagger',-7,18,-.5,1,2,1,'steel',blade=True)
    # tail
    p='hips'; z=2; y=11
    for i,(t,l,rx) in enumerate(((5,6,28),(4,6,0),(3,5,-25),(2,5,-35),(1,4,-30))):
        n=f'tail{i+1}'
        B(n,(0,y,z),p,(rx,0,0))
        C(n,-t/2,y-t/2,z-.5,t,t,l+1,'scale',stripes=True)
        p=n; z+=l
    return m

# ---------- animations (internal space: +x rot = limb swings forward) ----------
def mech_dog():
    m=Model('mech_dog'); B=m.bone; C=m.cube
    B('root',(0,0,0)); B('body',(0,7,0),'root')
    C('body',-3,5,-5,6,6,10,'gold'); C('body',-3.5,6,-2,7,4,4,'iron',inflate=.1); C('body',-1,11,-3,2,1,6,'iron')
    B('head',(0,10,-5),'body')
    C('head',-3,8,-10,6,6,5,'gold'); C('head',-2,8,-13,4,3,3,'iron'); C('head',-.5,10.5,-13.5,1,1,1,'hole')
    for sx in (-1,1):
        C('head',sx*2-.5,11,-10.3,1,2,1,'lamp',glow=True)
        C('head',sx*2.5-1,14,-8,2,3,1,'leather')
    for name,x,z in (('leg_fr',2,-3.5),('leg_fl',-2,-3.5),('leg_br',2,3.5),('leg_bl',-2,3.5)):
        B(name,(x,6,z),'root')
        C(name,x-1,1,z-1,2,5,2,'iron'); C(name,x-1.5,0,z-2,3,1,3,'gold')
    B('tail',(0,10,5),'body')
    C('tail',-.5,10,5,1,1,4,'iron'); C('tail',-1.5,9,8,3,3,1,'gold')
    return m

def keys(length,n,fn):
    return {round(length*i/n,3):[round(v,2) for v in fn(i/n)] for i in range(n+1)}
def K(*pairs): return {t:list(v) for t,v in pairs}
TAU=2*math.pi; sin=math.sin; cos=math.cos
def wave(L,n,ax,amp,phase=0,freq=1,off=0):
    def f(p):
        v=[0,0,0]; v[ax]=off+amp*sin(TAU*freq*p+phase); return v
    return keys(L,n,f)

def A(length,loop,**bones):
    return dict(length=length,loop=loop,bones=bones)
R=lambda k:{'rotation':k}; P=lambda k:{'position':k}

def tail(L,n,amp,freq=1,lift=0):
    return {f'tail{i}':R(keys(L,n,lambda p,i=i:(lift*sin(TAU*2*freq*p-i*.6),amp*sin(TAU*freq*p-i*.8),0))) for i in range(1,6)}

def dwarf_anims():
    a={}
    L=3
    a['idle']=A(L,True,
        body=P(wave(L,12,1,.35)), head=R(keys(L,12,lambda p:(2*sin(TAU*p-.8),7*sin(TAU*p),0))),
        beard=R(wave(L,12,0,3,-1.2)), beard_tip=R(wave(L,12,0,5,-2)),
        arm_r=R(wave(L,12,2,2)), arm_l=R(wave(L,12,2,-2)), lantern=R(wave(L,12,2,6,-.5)))
    L=1
    a['walk']=A(L,True,
        leg_r=R(wave(L,8,0,32)), leg_l=R(wave(L,8,0,-32)),
        root=P(keys(L,8,lambda p:(0,.9*abs(sin(TAU*p)),0))),
        body=R(keys(L,8,lambda p:(-4,6*sin(TAU*p),4*cos(TAU*p)))),
        arm_r=R(wave(L,8,0,-18)), arm_l=R(wave(L,8,0,18)),
        head=R(wave(L,8,2,-3,math.pi/2)),
        beard=R(wave(L,8,0,7,0,2)), beard_tip=R(wave(L,8,0,11,-1,2)), lantern=R(wave(L,8,0,28)))
    L=2.4
    a['greet']=A(L,True,
        arm_l=R(K((0,(0,0,0)),(.4,(-20,0,-125)),(2.0,(-20,0,-125)),(2.4,(0,0,0)))),
        forearm_l=R(K((0,(0,0,0)),(.4,(10,0,-20)),(.65,(10,0,25)),(.9,(10,0,-25)),(1.15,(10,0,25)),(1.4,(10,0,-25)),(1.65,(10,0,25)),(2.0,(10,0,-20)),(2.4,(0,0,0)))),
        head=R(K((0,(0,0,0)),(.5,(6,0,9)),(1.9,(6,0,9)),(2.4,(0,0,0)))),
        body=P(K((0,(0,0,0)),(.4,(0,.6,0)),(.8,(0,0,0)),(1.2,(0,.6,0)),(1.6,(0,0,0)),(2.4,(0,0,0)))),
        beard=R(wave(L,24,0,4,0,3)))
    L=1.2
    def sub(t,r): return tuple(x-y for x,y in zip(t,r))
    def swing(rest,up,hit): return R(K((0,(0,0,0)),(.4,sub(up,rest)),(.55,sub(up,rest)),(.7,sub(hit,rest)),(.85,sub(hit,rest)),(1.2,(0,0,0))))
    a['axe_attack']=A(L,True,
        arm_r=swing((0,0,40),(150,0,25),(50,0,8)),
        forearm_r=swing((20,0,100),(30,0,5),(15,0,0)),
        axe=swing((-10,0,-162),(5,0,-20),(-145,0,-5)),
        body=R(K((0,(0,0,0)),(.45,(8,-22,0)),(.7,(-18,20,0)),(.85,(-16,18,0)),(1.2,(0,0,0)))),
        head=R(K((0,(0,0,0)),(.45,(-4,18,0)),(.7,(10,-14,0)),(1.2,(0,0,0)))),
        beard=R(K((0,(0,0,0)),(.55,(-6,0,0)),(.75,(20,0,0)),(1.2,(0,0,0)))),
        leg_r=R(K((0,(0,0,0)),(.45,(-12,0,0)),(.7,(10,0,0)),(1.2,(0,0,0)))))
    L=1.6
    a['shoot']=A(L,True,
        arm_l=R(K((0,(0,0,0)),(.35,(42,0,14)),(.7,(42,0,14)),(.78,(54,0,14)),(1.1,(44,0,14)),(1.6,(0,0,0)))),
        forearm_l=R(K((0,(0,0,0)),(.35,(-32,0,0)),(.7,(-32,0,0)),(.78,(-20,0,0)),(1.1,(-32,0,0)),(1.6,(0,0,0)))),
        gun=R(K((0,(0,0,0)),(.35,(-10,0,-16)),(1.1,(-10,0,-16)),(1.6,(0,0,0)))),
        body=R(K((0,(0,0,0)),(.35,(0,-15,0)),(.7,(0,-15,0)),(.78,(14,-10,0)),(1.1,(0,-15,0)),(1.6,(0,0,0)))),
        head=R(K((0,(0,0,0)),(.35,(-4,15,0)),(1.1,(-4,15,0)),(1.6,(0,0,0)))),
        beard=R(K((0,(0,0,0)),(.7,(0,0,0)),(.82,(18,0,0)),(1.1,(0,0,0)))),
        muzzle={'scale':K((0,(0,0,0)),(.69,(0,0,0)),(.72,(1,1,1)),(.82,(1.7,1.7,1.7)),(.9,(0,0,0)),(1.6,(0,0,0)))})
    a['sit']=A(2.4,True,
        root=P(K((0,(0,-5,0)),(2.4,(0,-5,0)))),
        leg_r=R(K((0,(-84,0,0)),(2.4,(-84,0,0)))), leg_l=R(K((0,(-84,0,0)),(2.4,(-84,0,0)))),
        head=R(keys(2.4,12,lambda p:(5*sin(TAU*p),4*sin(TAU*p),0))), beard=R(wave(2.4,12,0,3)),
        arm_l=R(wave(2.4,12,2,3)), arm_r=R(wave(2.4,12,2,-3)))
    a['dance']=A(1.2,True,
        root=P(keys(1.2,12,lambda p:(1.2*sin(TAU*p),1.8*abs(sin(TAU*p)),0))),
        body=R(keys(1.2,12,lambda p:(0,16*sin(TAU*p),7*sin(TAU*p)))), head=R(keys(1.2,12,lambda p:(6*sin(2*TAU*p),0,-10*sin(TAU*p)))),
        arm_r=R(keys(1.2,12,lambda p:(0,0,95+28*sin(TAU*p)))), arm_l=R(keys(1.2,12,lambda p:(-20,0,-95+28*sin(TAU*p)))),
        leg_r=R(keys(1.2,12,lambda p:(-28*max(0,sin(TAU*p)),0,0))), leg_l=R(keys(1.2,12,lambda p:(-28*max(0,-sin(TAU*p)),0,0))),
        beard=R(wave(1.2,12,0,9,0,2)), lantern=R(wave(1.2,12,0,25)))
    a['greet']['bones']['gun']={'scale':K((0,(1,1,1)),(.15,(0,0,0)),(2.25,(0,0,0)),(2.4,(1,1,1)))}
    for k,v in a.items():
        if k!='shoot': v['bones']['muzzle']={'scale':K((0,(0,0,0)),(v['length'],(0,0,0)))}
    return a

def mech_dog_anims():
    return {'idle':A(2,True,head=R(keys(2,12,lambda p:(4*sin(TAU*p),12*sin(TAU*p),0))), tail=R(wave(2,24,1,35,0,4))),
            'walk':A(.6,True,leg_fr=R(wave(.6,8,0,35)), leg_bl=R(wave(.6,8,0,35)), leg_fl=R(wave(.6,8,0,-35)), leg_br=R(wave(.6,8,0,-35)),
                     root=P(keys(.6,8,lambda p:(0,.6*abs(sin(TAU*p)),0))), tail=R(wave(.6,8,1,30,0,2)), head=R(wave(.6,8,0,5,0,2)))}

def bake_sling(an):
    """world-space vertical wheel beside the body, converted to the sling bone's local rotation"""
    import numpy as np
    m=kobold()
    def rot(e):
        x,y,z=[math.radians(v) for v in e]
        Rx=np.array([[1,0,0],[0,cos(x),-sin(x)],[0,sin(x),cos(x)]]); Ry=np.array([[cos(y),0,sin(y)],[0,1,0],[-sin(y),0,cos(y)]])
        Rz=np.array([[cos(z),-sin(z),0],[sin(z),cos(z),0],[0,0,1]]); return Rz@Ry@Rx
    def at(bone,t):
        kf=an['bones'].get(bone,{}).get('rotation')
        v=np.zeros(3)
        if kf:
            ts=sorted(kf); v=np.array([np.interp(t,ts,[kf[k][i] for k in ts]) for i in range(3)])
        return rot(np.array(m.by[bone]['rot'])+v)
    def blend(A_,B_,w):  # rotation interpolation
        D=A_.T@B_; c=max(-1,min(1,(np.trace(D)-1)/2)); th=math.acos(c)
        if th<1e-6: return A_
        k=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]])/(2*sin(th))
        Kx=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
        return A_@(np.eye(3)+sin(w*th)*Kx+(1-cos(w*th))*Kx@Kx)
    rest=np.array(m.by['sling']['rot'],float); prev=rest.copy(); out={}
    L=an['length']; n=48
    for i in range(n+1):
        t=L*i/n
        P=np.eye(3)
        for b in ('hips','body','arm_r','forearm_r'): P=P@at(b,t)
        th=np.interp(t,[0,.2,.95,1.05,1.6],[0,0,1080,1180,1080])
        w=float(np.interp(t,[0,.22,1.15,1.55],[0,1,1,0]))
        T=blend(P@rot(rest),rot((th,0,0)),w); M=P.T@T
        y=math.asin(max(-1,min(1,-M[2,0]))); x=math.atan2(M[2,1],M[2,2]); z=math.atan2(M[1,0],M[0,0])
        e=np.degrees([x,y,z])
        cands=[e,np.array([e[0]+180,180-e[1],e[2]+180])]
        cands=[c+360*np.round((prev-c)/360) for c in cands]
        e=min(cands,key=lambda c:np.abs(c-prev).sum()); prev=e
        out[round(t,3)]=[round(float(v),2) for v in e-rest]
    for k in (0,round(L,3)): out[k]=[360*round(v/360)+0 for v in out[k]]
    an['bones']['sling']={'rotation':out}

def kobold_anims():
    a={}
    L=2.4
    a['idle']=A(L,True,
        body=R(wave(L,12,0,3)), neck=R(wave(L,12,0,-4,-.5)),
        head=R(K((0,(0,0,0)),(.5,(0,25,6)),(.9,(0,25,6)),(1.2,(0,-22,-6)),(1.8,(0,-22,-6)),(2.4,(0,0,0)))),
        jaw=R(K((0,(0,0,0)),(1.9,(0,0,0)),(2.05,(-16,0,0)),(2.2,(0,0,0)),(2.4,(0,0,0)))),
        arm_r=R(wave(L,12,2,3)), arm_l=R(wave(L,12,2,-3)), sling=R(wave(L,12,0,8,-1)), **tail(L,12,14))
    L=.8
    a['walk']=A(L,True,
        leg_r=R(wave(L,8,0,30)), leg_l=R(wave(L,8,0,-30)),
        shin_r=R(wave(L,8,0,22,math.pi/2)), shin_l=R(wave(L,8,0,-22,math.pi/2)),
        foot_r=R(wave(L,8,0,-18,.6)), foot_l=R(wave(L,8,0,18,.6)),
        root=P(keys(L,8,lambda p:(0,1.1*abs(sin(TAU*p)),0))),
        body=R(keys(L,8,lambda p:(-18+3*sin(TAU*2*p),8*sin(TAU*p),0))),
        head=R(keys(L,8,lambda p:(14,-7*sin(TAU*p),0))),
        arm_r=R(wave(L,8,0,-30)), arm_l=R(wave(L,8,0,30)), sling=R(wave(L,8,0,30,-1)), **tail(L,8,18,1,6))
    L=2
    a['hiss']=A(L,True,
        body=R(K((0,(0,0,0)),(.35,(12,0,0)),(.7,(-28,0,0)),(1.5,(-28,0,0)),(2,(0,0,0)))),
        neck=R(K((0,(0,0,0)),(.35,(15,0,0)),(.7,(-12,0,0)),(1.5,(-12,0,0)),(2,(0,0,0)))),
        head=R(K((0,(0,0,0)),(.7,(30,0,0)),(.85,(30,7,0)),(1.0,(30,-7,0)),(1.15,(30,7,0)),(1.3,(30,-7,0)),(1.5,(30,0,0)),(2,(0,0,0)))),
        jaw=R(K((0,(0,0,0)),(.5,(0,0,0)),(.72,(-38,0,0)),(1.5,(-38,0,0)),(1.75,(0,0,0)),(2,(0,0,0)))),
        arm_r=R(K((0,(0,0,0)),(.7,(10,0,45)),(1.5,(10,0,45)),(2,(0,0,0)))),
        arm_l=R(K((0,(0,0,0)),(.7,(10,0,-45)),(1.5,(10,0,-45)),(2,(0,0,0)))),
        frill_r=R(K((0,(0,0,0)),(.7,(0,30,0)),(1.5,(0,30,0)),(2,(0,0,0)))),
        frill_l=R(K((0,(0,0,0)),(.7,(0,-30,0)),(1.5,(0,-30,0)),(2,(0,0,0)))),
        **tail(L,20,12,3,8))
    L=.9
    a['dagger_attack']=A(L,True,
        arm_l=R(K((0,(0,0,0)),(.3,(95,0,-95)),(.34,(30,0,-105)),(.45,(40,0,8)),(.6,(35,0,8)),(.9,(0,0,0)))),
        forearm_l=R(K((0,(0,0,0)),(.3,(15,0,0)),(.45,(-15,0,0)),(.9,(0,0,0)))),
        dagger=R(K((0,(0,0,0)),(.3,(-40,0,0)),(.45,(-10,0,0)),(.6,(-10,0,0)),(.9,(0,0,0)))),
        body=R(K((0,(0,0,0)),(.3,(6,25,0)),(.45,(-25,-28,0)),(.6,(-22,-25,0)),(.9,(0,0,0)))),
        head=R(K((0,(0,0,0)),(.3,(0,-22,0)),(.45,(15,25,0)),(.9,(0,0,0)))),
        jaw=R(K((0,(0,0,0)),(.45,(-28,0,0)),(.9,(0,0,0)))),
        root=P(K((0,(0,0,0)),(.3,(0,0,1)),(.45,(0,0,-4)),(.6,(0,0,-4)),(.9,(0,0,0)))),
        **tail(L,9,22))
    L=1.6
    a['sling_attack']=A(L,True,
        arm_r=R(K((0,(0,0,0)),(.25,(20,0,55)),(.9,(30,0,58)),(1.02,(85,0,12)),(1.2,(60,0,8)),(1.6,(0,0,0)))),
        stone={'scale':K((0,(1,1,1)),(.97,(1,1,1)),(1.0,(0,0,0)),(1.45,(0,0,0)),(1.6,(1,1,1)))},
        body=R(K((0,(0,0,0)),(.4,(6,-14,0)),(.9,(8,-18,0)),(1.02,(-20,18,0)),(1.6,(0,0,0)))),
        head=R(K((0,(0,0,0)),(.4,(-3,12,0)),(.9,(-3,15,0)),(1.02,(10,-14,0)),(1.6,(0,0,0)))),
        jaw=R(K((0,(0,0,0)),(.95,(0,0,0)),(1.05,(-25,0,0)),(1.35,(0,0,0)))),
        **tail(L,16,16))
    bake_sling(a['sling_attack'])
    return a

LABEL={'idle':'Покой','walk':'Ходьба','greet':'Приветствие','axe_attack':'Удар топором','shoot':'Выстрел',
       'hiss':'Шипение (угроза)','dagger_attack':'Удар кинжалом','sling_attack':'Праща'}

def flip(ch,v):
    x,y,z=v
    if ch=='rotation': return [-x or 0,-y or 0,z]
    if ch=='position': return [-x or 0,y,z]
    return v

def export(m,anims):
    m.pack(); img,glow=m.paint(); n=m.name
    for d in ('geo/entity','animations/entity','textures/entity'): os.makedirs(f'{OUT}/{d}',exist_ok=True)
    img.save(f'{OUT}/textures/entity/{n}.png'); glow.save(f'{OUT}/textures/entity/{n}_eyes.png')
    bones=[]
    for b in m.bones:
        px,py,pz=b['pivot']; g=dict(name=b['name'],pivot=[-px or 0,py,pz])
        if b['parent']: g['parent']=b['parent']
        if any(b['rot']): g['rotation']=flip('rotation',b['rot'])
        cs=[]
        for c in b['cubes']:
            x,y,z=c['o']; w=c['size'][0]
            e=dict(origin=[-(x+w) or 0,y,z],size=c['size'],uv=c['uv'])
            if c['inflate']: e['inflate']=c['inflate']
            cs.append(e)
        if cs: g['cubes']=cs
        bones.append(g)
    geo={"format_version":"1.12.0","minecraft:geometry":[{"description":{"identifier":f"geometry.{n}","texture_width":m.W,"texture_height":m.H,"visible_bounds_width":3,"visible_bounds_height":3,"visible_bounds_offset":[0,1,0]},"bones":bones}]}
    json.dump(geo,open(f'{OUT}/geo/entity/{n}.geo.json','w'),indent=1)
    an={}
    for k,a in anims.items():
        for bn in a['bones']: assert bn in m.by,(n,k,bn)
        an[f'animation.{n}.{k}']={"loop":a['loop'],"animation_length":a['length'],"bones":{
            bn:{ch:{str(float(t)):flip(ch,v) for t,v in sorted(kf.items())} for ch,kf in chs.items()} for bn,chs in a['bones'].items()}}
    json.dump({"format_version":"1.8.0","animations":an},open(f'{OUT}/animations/entity/{n}.animation.json','w'),indent=1)
    def uri(i):
        o=io.BytesIO(); i.save(o,'PNG'); return 'data:image/png;base64,'+base64.b64encode(o.getvalue()).decode()
    view=dict(W=m.W,H=m.H,bones=m.bones,tex=uri(img),glow=uri(glow),
        anims={k:dict(label=LABEL.get(k,k),length=a['length'],bones={bn:{ch:sorted(kf.items()) for ch,kf in c.items()} for bn,c in a['bones'].items()}) for k,a in anims.items()})
    print(n,len(bones),'bones',sum(len(b['cubes']) for b in m.bones),'cubes',m.W,m.H)
    return view

data={'dwarf':export(dwarf(),dwarf_anims()),'kobold':export(kobold(),kobold_anims())}
open('/home/claude/web/data.js','w').write('export default '+json.dumps(data))
