import json, math, random, gzip, struct, os
OUT='/home/claude/mod/assets_data/data/kobolds_dwarves/structures'
class S:
    def __init__(s): s.v={}; s.gears=[]
    def set(s,x,y,z,b,**p): s.v[(x,y,z)]=(b,p)
    def air(s,x,y,z): s.v.pop((x,y,z),None)
    def fill(s,x0,y0,z0,x1,y1,z1,b,**p):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1):
                    if b is None: s.air(x,y,z)
                    else: s.set(x,y,z,b(x,y,z) if callable(b) else b,**p)
    def gear(s,cx,cy,cz,r,b='copper_block',hub='gold_block',speed=1,axis='z'):
        # hand-drawn cog shapes: hollow rim, separate square teeth, thin spokes
        ART={1:["..#..",".###.","##o##",".###.","..#.."],
             2:["...#...",".#####.",".#.#.#.","###o###",".#.#.#.",".#####.","...#..."],
             3:["....#....",".##.#.##.",".#######.","..#.#.#..","####o####","..#.#.#..",".#######.",".##.#.##.","....#...."],
             4:[".....#.....","..#.###.#..",".#########.","..##.#.##..",".##..#..##.","#####o#####",".##..#..##.","..##.#.##..",".#########.","..#.###.#..",".....#....."]}[r]
        cells={}; h=len(ART)//2
        for j,row in enumerate(ART):
            for i,ch in enumerate(row):
                if ch!='.': cells[(i-h,h-j)]=hub if ch=='o' else b
        pos=[]
        for (u,w),m in cells.items():
            p=(cx+u,cy+w,cz) if axis=='z' else (cx,cy+w,cz+u)
            s.set(*p,m); pos.append(p)
        s.gears.append(dict(r=r,b=b,hub=hub,c=[cx+.5,cy+.5,cz+.5],axis=axis,speed=speed*3.0/(r+1),cells=pos))
    def put(s,o,ox,oy,oz):
        for (x,y,z),v in o.v.items(): s.v[(x+ox,y+oy,z+oz)]=v
        for g in o.gears:
            s.gears.append(dict(r=g['r'],b=g['b'],hub=g['hub'],c=[g['c'][0]+ox,g['c'][1]+oy,g['c'][2]+oz],axis=g['axis'],speed=g['speed'],cells=[(x+ox,y+oy,z+oz) for x,y,z in g['cells']]))

rnd=random.Random(11)
def mix(*w):
    names,ws=zip(*w); return lambda *a: rnd.choices(names,ws)[0]
STONE=mix(('stone_bricks',8),('cracked_stone_bricks',2),('mossy_stone_bricks',1))
DEEP=mix(('deepslate_bricks',8),('cracked_deepslate_bricks',2))
DARK=mix(('blackstone',5),('deepslate',4),('tuff',2),('cobbled_deepslate',2))
def lantern(s,x,y,z,soul=False,hanging=False): s.set(x,y,z,'soul_lantern' if soul else 'lantern',hanging=str(hanging).lower())
def stairs(s,x,y,z,b,facing,half='bottom'): s.set(x,y,z,b,facing=facing,half=half)

def dwarf_house():
    s=S(); s.fill(0,0,0,12,0,10,STONE)
    s.fill(2,0,2,10,0,8,'spruce_planks')
    # walls
    for y in range(1,5):
        for x in range(1,12):
            for z in (1,9): s.set(x,y,z,STONE() if y<3 else 'spruce_planks')
        for z in range(1,10):
            for x in (1,11): s.set(x,y,z,STONE() if y<3 else 'spruce_planks')
    for x,z in ((1,1),(11,1),(1,9),(11,9),(4,1),(8,1)):
        s.fill(x,1,z,x,4,z,'stripped_spruce_log',axis='y')
    s.fill(1,5,1,11,5,1,'dark_oak_log',axis='x'); s.fill(1,5,9,11,5,9,'dark_oak_log',axis='x')
    # door and porch
    s.set(6,1,1,'spruce_door',facing='south',half='lower'); s.set(6,2,1,'spruce_door',facing='south',half='upper')
    s.fill(5,3,0,7,3,0,'spruce_slab',type='top'); lantern(s,5,2,0,hanging=True); lantern(s,7,2,0,hanging=True)
    for x in (2,3,9,10):
        s.set(x,3,1,'glass_pane',axis='x'); s.set(x,2,0,'spruce_trapdoor',facing='north',half='top'); 
    for z in (4,5,6):
        for x in (1,11): s.set(x,3,z,'glass_pane',axis='z')
    # gable roof (ridge along z)
    for i in range(7):
        y=5+i; xl,xr=i,12-i
        for z in range(0,11):
            if xl<xr:
                stairs(s,xl,y,z,'dark_oak_stairs','east'); stairs(s,xr,y,z,'dark_oak_stairs','west')
            else: s.set(xl,y,z,'dark_oak_slab',type='bottom')
        for z in (1,9):
            for x in range(xl+1,xr): s.set(x,y,z,'spruce_planks')
    s.gear(6,8,0,2,'copper_block',speed=1)
    # chimney
    s.fill(9,5,7,10,10,8,mix(('bricks',6),('granite',1))); s.set(9,11,7,'campfire',lit='true'); 
    # inside
    s.set(2,1,8,'red_bed',part='head',facing='south'); s.set(2,1,7,'red_bed',part='foot',facing='south')
    s.set(10,1,8,'furnace',facing='north',lit='true'); s.set(9,1,8,'crafting_table'); s.set(10,1,7,'barrel',facing='up'); s.set(10,2,7,'barrel',facing='up')
    s.fill(4,1,8,6,2,8,'bookshelf'); s.set(4,1,4,'spruce_fence'); s.set(4,2,4,'spruce_pressure_plate')
    stairs(s,3,1,4,'spruce_stairs','west'); stairs(s,5,1,4,'spruce_stairs','east')
    s.fill(6,1,3,7,1,6,'red_carpet')
    lantern(s,6,4,5,hanging=True); s.fill(6,5,5,6,9,5,'chain',axis='y'); s.fill(1,5,5,11,5,5,'dark_oak_log',axis='x'); lantern(s,3,4,5,hanging=True); lantern(s,9,4,5,hanging=True)
    return s

def dwarf_forge():
    s=S(); s.fill(0,0,0,16,0,12,DEEP); s.fill(2,0,2,14,0,9,'polished_andesite')
    s.fill(1,1,11,15,9,11,DEEP)
    for x in (1,15):
        s.fill(x,1,6,x,6,11,DEEP)
    for x in (1,5,11,15):
        s.fill(x,1,1,x,6,1,'polished_deepslate'); s.set(x,1,0,'chiseled_stone_bricks'); s.set(x,4,0,'lantern',hanging='false'); s.set(x,3,0,'deepslate_brick_slab',type='top'); s.set(x,6,1,'chiseled_deepslate')
    # copper vault roof
    for x in range(0,17):
        d=abs(x-8); y=7+round(3.2*math.cos(d/8.6*math.pi/2))
        for z in range(0,13):
            s.set(x,y,z,'cut_copper' if z%4 else 'exposed_cut_copper')
        for yy in range(7,y): 
            s.set(x,yy,11,DEEP()); 
    s.fill(1,7,1,15,7,1,'polished_deepslate')
    # big gears on back wall
    s.gear(5,5,10,4,speed=1); s.gear(11,6,10,2,'exposed_copper',speed=-1.3); s.gear(13,2,10,1,'gold_block','iron_block',speed=2)
    # lava channel behind bars
    s.fill(2,0,10,14,0,10,'lava'); s.fill(2,1,9,14,1,9,'iron_bars',axis='x'); s.fill(7,1,9,9,1,9,None)
    s.fill(2,1,4,2,1,7,'blast_furnace',facing='east',lit='true'); s.fill(2,2,4,2,2,7,'deepslate_brick_slab',type='bottom')
    s.fill(2,3,5,2,9,5,'cut_copper'); 
    s.set(8,1,6,'anvil',facing='east'); s.set(10,1,6,'cauldron'); s.set(6,1,7,'smithing_table'); s.set(14,1,4,'grindstone',facing='west')
    s.fill(14,1,6,14,2,8,'barrel',facing='up'); s.set(12,1,3,'iron_block'); s.set(13,1,3,'raw_copper_block'); s.set(13,2,3,'raw_gold_block')
    for x in (5,11):
        for z in (4,8):
            y=7+round(3.2*math.cos(abs(x-8)/8.6*math.pi/2))
            s.fill(x,6,z,x,y-1,z,'chain',axis='y'); lantern(s,x,5,z,hanging=True)
    return s

def dwarf_tower():
    s=S(); s.fill(0,0,0,10,0,10,STONE); s.fill(1,1,1,9,2,9,DEEP); s.fill(2,1,2,8,2,8,None)
    s.fill(4,1,1,6,2,1,None)
    for x,z in ((1,1),(9,1),(1,9),(9,9)):
        s.fill(x,1,z,x,18,z,'polished_deepslate')
        for y in (6,12,18): s.set(x,y,z,'copper_block')
    for y in (6,12,18):
        for i in range(2,9):
            for x,z in ((i,1),(i,9),(1,i),(9,i)): s.set(x,y,z,'cut_copper')
    s.fill(2,3,9,8,17,9,DEEP)
    for y in (6,12): s.fill(2,y,2,8,y,8,'spruce_slab',type='bottom'); s.fill(4,y,4,6,y,6,None)
    s.gear(5,9,8,3,speed=-.9); s.gear(5,15,8,2,'exposed_copper','gold_block',speed=1.4); s.gear(1,9,5,2,'weathered_copper',speed=1.1,axis='x')
    # lift
    s.fill(4,3,4,6,3,6,'spruce_planks'); s.fill(5,4,5,5,17,5,'chain',axis='y')
    for x,z in ((4,4),(6,4),(4,6),(6,6)): s.set(x,4,z,'spruce_fence')
    # clock lamp + roof
    for i in range(6):
        y=19+i; a,b=i,10-i
        for k in range(a,b+1):
            stairs(s,k,y,a,'dark_oak_stairs','south'); stairs(s,k,y,b,'dark_oak_stairs','north')
            stairs(s,a,y,k,'dark_oak_stairs','east'); stairs(s,b,y,k,'dark_oak_stairs','west')
    s.set(5,24,5,'gold_block'); s.fill(4,20,4,6,22,6,None); lantern(s,5,19,5); s.set(5,18,5,'glowstone')
    for x,z in ((2,0),(8,0)): lantern(s,x,3,z); s.set(x,2,0,'spruce_fence'); s.set(x,1,0,'spruce_fence')
    for x in (2,8):
        for z in (2,8): lantern(s,x,5,z,hanging=True)
    return s

def crystal(s,x,y,z,h,lean=(0,0),r=1,b='amethyst_block'):
    for i in range(h):
        cx=x+round(lean[0]*i/h); cz=z+round(lean[1]*i/h); rr=r if i<h*.55 else 0
        for dx in range(-rr,rr+1):
            for dz in range(-rr,rr+1):
                if abs(dx)+abs(dz)<=rr: s.set(cx+dx,y+i,cz+dz,b)
    s.set(x+lean[0],y+h,z+lean[1],'amethyst_cluster',facing='up')

def kobold_den():
    s=S(); n=random.Random(3)
    s.fill(0,0,0,14,0,14,DARK)
    for x in range(15):
        for y in range(1,11):
            for z in range(15):
                d=math.sqrt(((x-7)/7)**2+(y/9.3)**2+((z-8)/6.6)**2)+n.uniform(-.09,.09)
                if .72<d<=1.03: s.set(x,y,z,DARK())
    # maw entrance
    for x in range(3,12):
        for y in range(1,7):
            for z in range(0,5):
                if ((x-7)/3.4)**2+((y-.5)/5)**2<=1: s.air(x,y,z)
    for x,y in ((5,4),(6,5),(8,5),(9,4)): s.set(x,y,2,'pointed_dripstone',vertical_direction='down',thickness='tip')
    for x in (5,9): s.set(x,1,1,'pointed_dripstone',vertical_direction='up',thickness='tip')
    for x in (3,11): s.fill(x,1,1,x,3,1,'bone_block',axis='y'); s.set(x,4,1,'soul_lantern',hanging='false')
    s.set(7,7,1,'skeleton_skull',rotation='0'); s.set(7,6,1,'polished_blackstone_brick_slab',type='top')
    s.set(7,1,9,'soul_campfire',lit='true')
    s.fill(9,1,10,11,1,11,'red_carpet'); s.set(3,1,10,'barrel',facing='up'); s.set(4,1,11,'gold_block'); s.set(3,1,11,'gilded_blackstone')
    lantern(s,7,6,7,soul=True,hanging=True); s.fill(7,7,7,7,8,7,'chain',axis='y')
    for x,z,h,l in ((1,4,4,(-1,-1)),(13,5,5,(1,-1)),(12,12,3,(1,0))): crystal(s,x,1,z,h,l,1 if h>3 else 0)
    crystal(s,6,8,9,5,(-2,1),1); crystal(s,9,8,8,4,(2,0),0)
    for x,z in ((4,2),(10,2),(2,7),(12,8),(5,12)):
        y=max([y for (a,y,c) in s.v if a==x and c==z],default=0)+1
        s.set(x,y,z,'amethyst_cluster',facing='up')
    return s

def kobold_shrine():
    s=S(); s.fill(0,0,0,18,0,16,DARK)
    for i in range(3):
        s.fill(2+i*2,1+i,4+i*2,16-i*2,1+i,15,mix(('polished_blackstone_bricks',7),('cracked_polished_blackstone_bricks',2),('gilded_blackstone',1)))
        for x in range(7,12): stairs(s,x,1+i,4+i*2-1 if i else 3,'polished_blackstone_brick_stairs','south')
    # throne
    s.fill(8,4,11,10,4,12,'polished_blackstone'); s.set(9,5,11,'red_carpet'); s.fill(8,5,12,10,7,12,'gilded_blackstone'); s.set(9,8,12,'crying_obsidian')
    # dragon skull above the throne: cranium, dark sockets with small glowing eyes, long snout, horns
    s.fill(6,9,13,12,13,15,'bone_block',axis='y'); s.air(6,13,13); s.air(12,13,13)
    for x0 in (7,10):
        s.fill(x0,11,13,x0+1,12,13,'blackstone')
    s.set(8,11,13,'sea_lantern'); s.set(10,11,13,'sea_lantern')
    s.fill(8,9,10,10,10,12,'bone_block',axis='z'); s.set(8,10,10,'blackstone'); s.set(10,10,10,'blackstone')
    for x in (8,10):
        for z in (10,12): s.set(x,8,z,'pointed_dripstone',vertical_direction='down',thickness='tip')
    for x,d in ((6,-1),(12,1)):
        for dx,dy,dz in ((0,4,1),(1,4,1),(1,5,1),(2,5,0),(2,6,0),(3,6,0),(3,7,-1)):
            s.set(x+d*dx,9+dy,14+dz,'polished_basalt',axis='y')
    s.fill(8,4,14,10,8,15,'polished_blackstone_bricks')
    # pillars of crying obsidian + soul fire bowls
    for x in (3,15):
        for z in (6,13):
            s.fill(x,1,z,x,6,z,'polished_basalt',axis='y'); s.set(x,3,z,'crying_obsidian'); s.set(x,7,z,'soul_campfire',lit='true')
    crystal(s,1,1,12,10,(-1,1),1); crystal(s,17,1,11,12,(1,0),1); crystal(s,2,1,15,7,(1,0),1); crystal(s,16,1,15,8,(-1,0),1)
    crystal(s,1,1,2,4,(-1,-1),0); crystal(s,16,1,2,5,(1,-1),1)
    return s

def kobold_tower():
    s=S(); n=random.Random(8); s.fill(0,0,0,12,0,12,DARK)
    for y in range(1,17):
        r=4.3-y*.11
        for x in range(13):
            for z in range(13):
                d=math.hypot(x-6,z-6)
                if r-1.1<d<=r: s.set(x,y,z,'deepslate_tiles' if (y%5) else 'polished_blackstone_bricks')
    s.fill(5,1,2,7,3,3,None); 
    for x in (4,8): s.fill(x,1,2,x,3,2,'bone_block',axis='y'); s.set(x,4,2,'soul_lantern',hanging='false')
    for y in (7,12):
        for p in ((6,3),(3,6),(9,6)):
            z=min(z for (x,yy,z) in s.v if x==p[0] and yy==y) if p==(6,3) else p[1]
            x=p[0]
            if p==(3,6): x=min(x for (x,yy,zz) in s.v if zz==6 and yy==y)
            if p==(9,6): x=max(x for (x,yy,zz) in s.v if zz==6 and yy==y)
            s.set(x,y,z,'purple_stained_glass'); s.set(x,y+1,z,'purple_stained_glass')
    lantern(s,6,9,6,soul=True); s.set(6,8,6,'sea_lantern')
    # crown platform
    for x in range(13):
        for z in range(13):
            d=math.hypot(x-6,z-6)
            if d<=5.3:
                s.set(x,17,z,'polished_blackstone')
                if d>4.3: s.set(x,18,z,'polished_blackstone_brick_wall')
    for x,z in ((6,1),(1,6),(11,6),(6,11)):
        s.fill(x,17,z,x,20,z,'blackstone'); s.set(x,21,z,'pointed_dripstone',vertical_direction='up',thickness='tip')
        s.set(x+(1 if x==1 else -1 if x==11 else 0),16,z+(1 if z==1 else -1 if z==11 else 0),'chain',axis='y')
    for x,z in ((2,2),(10,2),(2,10),(10,10)):
        s.fill(x,14,z,x,16,z,'chain',axis='y'); lantern(s,x,13,z,soul=True,hanging=True)
    crystal(s,6,18,6,8,(0,0),1); 
    for x,z,h in ((1,9,4),(11,10,5),(10,1,3)): crystal(s,x,1,z,h,(0,0),1 if h>3 else 0)
    return s

def cave(W,D,kind):
    s=S(); n=random.Random(21 if kind=='dwarf' else 42)
    floor=mix(('stone',6),('andesite',2),('cobblestone',1)) if kind=='dwarf' else DARK
    wall=mix(('stone',6),('andesite',3),('tuff',2),('deepslate',1)) if kind=='dwarf' else mix(('deepslate',6),('blackstone',2),('smooth_basalt',2))
    s.fill(0,0,0,W,0,D,floor)
    ph=[n.uniform(0,6) for _ in range(4)]
    for x in range(W+1):
        for z in range(D+1):
            edge=min(x, W-x, (D-z)*.9)
            bump=1.8*math.sin(x*.45+ph[0])+1.5*math.sin(z*.6+ph[1])+n.uniform(-1,1)
            if edge<5+bump*.5:
                h=max(1,int((5+bump*.5-edge)*3.4+bump))
                h=min(h,20)
                for y in range(1,h+1): s.set(x,y,z,wall())
                if n.random()<(.05 if kind=='dwarf' else .16):
                    s.set(x,h+1,z,'amethyst_cluster' if kind=='kobold' else 'lantern',**({'facing':'up'} if kind=='kobold' else {'hanging':'false'}))
                elif n.random()<.04: s.set(x,h,z,'glowstone' if kind=='dwarf' else 'amethyst_block')
    # veins in walls
    for (x,y,z),(b,p) in list(s.v.items()):
        if y>1 and n.random()<.025:
            s.v[(x,y,z)]=(n.choice(['gold_ore','copper_ore','iron_ore'] if kind=='dwarf' else ['amethyst_block','crying_obsidian','amethyst_block']),{})
    return s

def dwarf_tavern():
    """an open hall with a bell, long tables, barrels and a feast"""
    s=S()
    for x in range(13):
        for z in range(11): s.set(x,0,z,'spruce_planks' if (x+z)%2 else 'stripped_spruce_wood')
    for x in (0,6,12):
        for z in (0,10):
            for y in range(1,6): s.set(x,y,z,'dark_oak_log',axis='y')
    for x in range(13):
        for z in (0,10): s.set(x,6,z,'stripped_dark_oak_log',axis='x')
        for z in range(1,10): s.set(x,6 if z in (1,9) else 7,z,'spruce_slab' if z in (1,9) else 'dark_oak_slab',type='bottom')
    for x in (3,9):
        for z in (3,7):
            s.set(x,6,z,'chain',axis='y'); lantern(s,x,5,z,hanging=True)
    s.set(6,1,5,'bell',attachment='floor',facing='north')
    for z in (2,8):
        for x in range(3,10):
            if x==6: continue
            s.set(x,1,z,'spruce_fence'); s.set(x,2,z,'spruce_pressure_plate')
        s.set(6,1,z,'barrel',facing='up'); s.set(6,2,z,'cake')
    for z,f in ((3,'south'),(7,'north')):
        for x in (3,5,7,9): s.set(x,1,z,'spruce_stairs',facing=f,half='bottom')
    for z in range(3,8):
        s.set(0,1,z,'barrel',facing='east')
        if z%2: s.set(0,2,z,'barrel',facing='east')
    s.set(12,1,3,'jukebox'); s.set(12,1,4,'note_block'); s.set(12,1,6,'smoker',facing='west'); s.set(12,1,7,'cauldron')
    return s

def village(kind):
    W,D=52,40; s=cave(W,D,kind)
    if kind=='dwarf':
        s.put(dwarf_forge(),18,0,21); s.put(dwarf_house(),6,0,12); s.put(dwarf_house(),35,0,9); s.put(dwarf_tower(),37,0,24); 
        for x in range(4,17):
            for y in range(1,9):
                for z in range(24,35): s.air(x,y,z)
        s.put(dwarf_tavern(),4,0,24)

        for x in range(8,45):
            for z in range(6,11): s.set(x,0,z,mix(('stone_bricks',5),('polished_andesite',2))())
        s.fill(24,0,10,28,0,20,STONE)
        for x,z in ((20,11),(32,11),(20,5),(32,5),(11,6),(42,6)):
            s.fill(x,1,z,x,3,z,'spruce_fence'); lantern(s,x,4,z)
        s.fill(14,1,8,15,1,9,'barrel',facing='up'); s.set(14,2,8,'barrel',facing='up')
    else:
        s.put(kobold_shrine(),17,0,20); s.put(kobold_den(),5,0,8); s.put(kobold_tower(),36,0,16)
        for x,z in ((21,10),(31,10),(19,4),(33,4),(44,8)):
            s.fill(x,1,z,x,3,z,'polished_blackstone_brick_wall'); lantern(s,x,4,z,soul=True)
        crystal(s,42,1,6,6,(2,-1),1); crystal(s,8,1,5,4,(-1,-1),1); crystal(s,45,1,13,8,(1,1),1); crystal(s,4,1,25,9,(-1,0),1)
        for x in range(24,29):
            for z in range(3,23): s.set(x,0,z,'polished_blackstone' if (x+z)%5 else 'crying_obsidian')
    return s

# ---------- minecraft structure .nbt ----------
def T(v):
    if isinstance(v,bool): v=int(v)
    if isinstance(v,int): return 3,struct.pack('>i',v)
    if isinstance(v,str): b=v.encode(); return 8,struct.pack('>H',len(b))+b
    if isinstance(v,list):
        if not v: return 9,b'\x00\x00\x00\x00\x00'
        parts=[T(x) for x in v]; return 9,bytes([parts[0][0]])+struct.pack('>i',len(v))+b''.join(p[1] for p in parts)
    if isinstance(v,dict):
        out=b''
        for k,x in v.items():
            t,d=T(x); out+=bytes([t])+struct.pack('>H',len(k.encode()))+k.encode()+d
        return 10,out+b'\x00'
def connect(s):
    """glass panes, bars, fences and walls need explicit side connections"""
    soft=('air','lantern','chain','cluster','dripstone','carpet','trapdoor','campfire','skull','slab','stairs','door','plate','bed','lava','water','seagrass','kelp','pickle')
    for (x,y,z),(b,p) in list(s.v.items()):
        wall=b.endswith('_wall')
        if not (wall or b.endswith('_fence') or b.endswith('pane') or b=='iron_bars'): continue
        q={}
        for d,(dx,dz) in dict(north=(0,-1),south=(0,1),west=(-1,0),east=(1,0)).items():
            n=s.v.get((x+dx,y,z+dz)); on=bool(n) and not any(k in n[0] for k in soft)
            q[d]=('low' if on else 'none') if wall else str(on).lower()
        if wall: q['up']='true'
        s.v[(x,y,z)]=(b,q)

def nbt(s,path):
    xs,ys,zs=zip(*s.v); size=[max(xs)+1,max(ys)+1,max(zs)+1]; assert min(xs)>=0 and min(ys)>=0 and min(zs)>=0, (path,min(xs),min(ys),min(zs))
    pal=[]; idx={}; blocks=[]
    def state(b,p):
        k=(b,tuple(sorted(p.items())))
        if k not in idx:
            idx[k]=len(pal); e={'Name':'minecraft:'+b}
            if p: e['Properties']={a:str(c) for a,c in p.items()}
            pal.append(e)
        return idx[k]
    # air is written too so that rooms are cleared when placed inside rock
    for x in range(size[0]):
        for y in range(size[1]):
            for z in range(size[2]):
                b,p=s.v.get((x,y,z),('air',{}))
                blocks.append({'pos':[x,y,z],'state':state(b,p)})
    t,d=T({'DataVersion':3465,'size':size,'palette':pal,'blocks':blocks,'entities':[]})
    open(path,'wb').write(gzip.compress(bytes([10,0,0])+d))
    return size

LABELS=dict(dwarf_village='Деревня дворфов',dwarf_house='Дом дворфа',dwarf_forge='Кузня',dwarf_tower='Башня механизмов',
            kobold_village='Царство кобольдов',kobold_den='Логово',kobold_shrine='Святилище кристаллов',kobold_tower='Дозорный шпиль')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); data={}
    scenes=dict(dwarf_village=lambda:village('dwarf'),dwarf_house=dwarf_house,dwarf_forge=dwarf_forge,dwarf_tower=dwarf_tower,
                kobold_village=lambda:village('kobold'),kobold_den=kobold_den,kobold_shrine=kobold_shrine,kobold_tower=kobold_tower)
    for name,f in scenes.items():
        s=f(); connect(s)
        if not name.endswith('village'): print(name,nbt(s,f'{OUT}/{name}.nbt'),len(s.v))
        else: print(name,len(s.v))
        gs={c:i for i,g in enumerate(s.gears) for c in g['cells']}
        pal=[]; idx={}; bl=[]
        for (x,y,z),(b,p) in s.v.items():
            k=json.dumps([b,p],sort_keys=True)
            if k not in idx: idx[k]=len(pal); pal.append([b,p])
            bl.append([x,y,z,idx[k],gs.get((x,y,z),-1)])
        data[name]=dict(label=LABELS[name],pal=pal,blocks=bl,gears=[dict(r=g['r'],b=g['b'],hub=g['hub'],c=g['c'],axis=g['axis'],speed=g['speed']) for g in s.gears])
    open('/home/claude/web/scenes.js','w').write('export default '+json.dumps(data,separators=(',',':')))
