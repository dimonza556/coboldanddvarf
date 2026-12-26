import json, math, random, os, shutil, gzip, struct
import structures as st
from structures import S, village, connect, nbt, mix, lantern, stairs, crystal
DEPTH=6; W,D=52,40
ORE=dict(iron=('iron_ore','deepslate_iron_ore','raw_iron_block'),diamond=('diamond_ore','deepslate_diamond_ore','diamond_block'),emerald=('emerald_ore','deepslate_emerald_ore','emerald_block'))

SWAP=dict(
 diamond={'stone_bricks':'polished_diorite','cracked_stone_bricks':'diorite','mossy_stone_bricks':'calcite','spruce_planks':'birch_planks','stripped_spruce_log':'quartz_pillar','dark_oak_log':'quartz_pillar',
   'dark_oak_stairs':'dark_prismarine_stairs','dark_oak_slab':'dark_prismarine_slab','deepslate_bricks':'quartz_bricks','cracked_deepslate_bricks':'calcite','polished_deepslate':'smooth_quartz','chiseled_deepslate':'chiseled_quartz_block',
   'cut_copper':'prismarine_bricks','exposed_cut_copper':'dark_prismarine','copper_block':'iron_block','exposed_copper':'iron_block','weathered_copper':'iron_block','bricks':'quartz_bricks','granite':'calcite',
   'red_carpet':'light_blue_carpet','lantern':'soul_lantern','stone':'calcite','andesite':'diorite','cobblestone':'tuff','spruce_door':'birch_door','spruce_slab':'birch_slab','spruce_fence':'birch_fence','spruce_trapdoor':'birch_trapdoor'},
 emerald={'stone_bricks':'mossy_stone_bricks','cracked_stone_bricks':'mossy_cobblestone','dark_oak_stairs':'oxidized_cut_copper_stairs','dark_oak_slab':'oxidized_cut_copper_slab',
   'cut_copper':'oxidized_cut_copper','exposed_cut_copper':'oxidized_copper','copper_block':'weathered_copper','exposed_copper':'oxidized_copper','red_carpet':'green_carpet','stone':'moss_block','cobblestone':'mossy_cobblestone','polished_andesite':'mossy_stone_bricks'},
 iron={})

def recolor(s,m):
    for k,(b,p) in list(s.v.items()):
        if b in m:
            nb=m[b]; q=dict(p)
            if nb=='quartz_pillar': q.setdefault('axis','y')
            s.v[k]=(nb,q)
    for g in s.gears: g['b']=m.get(g['b'],g['b']); g['hub']=m.get(g['hub'],g['hub'])

def statue(s,x,y,z,stone,trim,gem):
    """dwarf king statue, 7 wide, 14 tall, faces -z"""
    s.fill(x-3,y,z-1,x+3,y,z+2,trim)
    for a in (-2,1): s.fill(x+a,y+1,z-1,x+a+1,y+2,z+1,stone)
    s.fill(x-2,y+3,z,x+2,y+8,z+1,stone); s.fill(x-2,y+4,z,x+2,y+4,z+1,trim)
    for a in (-3,3): s.fill(x+a,y+5,z,x+a,y+8,z+1,stone); s.set(x+a,y+9,z,trim); s.set(x+a,y+4,z,trim)
    s.fill(x-2,y+9,z,x+2,y+12,z+1,stone)
    for a in (-1,1): s.set(x+a,y+11,z,gem)
    s.set(x,y+10,z-1,stone)
    s.fill(x-2,y+9,z-1,x-1,y+9,z-1,'white_wool'); s.fill(x+1,y+9,z-1,x+2,y+9,z-1,'white_wool'); s.fill(x-1,y+6,z-1,x+1,y+8,z-1,'white_wool'); s.set(x,y+5,z-1,'white_wool'); s.set(x,y+9,z-1,'white_wool')
    s.fill(x-2,y+13,z,x+2,y+13,z+1,trim)
    for a in (-2,0,2): s.set(x+a,y+14,z,trim)
    s.set(x,y+15,z,gem); s.set(x,y+7,z-2,gem)

def diamond_heart(s,cx,y,cz):
    for dx in range(-3,4):
        for dz in range(-3,4):
            d=max(abs(dx),abs(dz)); s.set(cx+dx,y,cz+dz,'smooth_quartz')
            if d==3: s.set(cx+dx,y+1,cz+dz,'quartz_slab',type='bottom')
            elif d>0: s.set(cx+dx,y+1,cz+dz,'water',level='0')
    s.fill(cx,y+1,cz,cx,y+4,cz,'quartz_pillar',axis='y')
    for h,r in enumerate((0,1,2,3,3,2,1)):
        yy=y+5+h
        for dx in range(-r,r+1):
            for dz in range(-r,r+1):
                m=abs(dx)+abs(dz)
                if m<=r: s.set(cx+dx,yy,cz+dz,'light_blue_stained_glass' if m==r else ('sea_lantern' if m==0 else 'diamond_block'))
    s.set(cx,y+12,cz,'end_rod',facing='up')

def emerald_tree(s,cx,y,cz):
    n=random.Random(5)
    for dx in range(-4,5):
        for dz in range(-4,5):
            d=math.hypot(dx,dz)
            if d<=4.6: s.set(cx+dx,y,cz+dz,'moss_block')
            if 2<d<=3.6: s.set(cx+dx,y,cz+dz,'water',level='0')
            elif 3.6<d<=4.6: s.set(cx+dx,y+1,cz+dz,'mossy_stone_brick_wall')
    s.fill(cx,y+1,cz,cx,y+8,cz,'stripped_oak_log',axis='y')
    for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
        s.set(cx+a,y+1,cz+b,'oak_log',axis='y'); s.set(cx+a,y+7,cz+b,'oak_log',axis='x' if a else 'z'); s.set(cx+2*a,y+8,cz+2*b,'oak_log',axis='x' if a else 'z')
    for dx in range(-5,6):
        for dy in range(-2,5):
            for dz in range(-5,6):
                d=math.sqrt(dx*dx+(dy*1.6)**2+dz*dz)
                if d<=5.2 and (d>3 or dy>1) and n.random()<.82:
                    b=n.choices(['azalea_leaves','flowering_azalea_leaves','emerald_block','shroomlight'],[68,14,14,4])[0]
                    p={'persistent':'true'} if 'leaves' in b else {}
                    s.set(cx+dx,y+10+dy,cz+dz,b,**p)
    for dx,dz in ((-4,0),(4,1),(-2,-3),(2,3),(0,-4),(3,-2)):
        ys=[yy for (x,yy,z) in s.v if x==cx+dx and z==cz+dz and yy>y+6]
        if ys:
            top=min(ys)
            for i in range(1,4): s.set(cx+dx,top-i,cz+dz,'cave_vines' if i==3 else 'cave_vines_plant',berries='true')

def vein(s,kind,in_game):
    o,do,block=ORE[kind]; n=random.Random({'iron':1,'diamond':2,'emerald':3}[kind])
    ph=[n.uniform(0,6) for _ in range(6)]
    def rich(x,y,z):
        v=math.sin(x*.33+y*.5+ph[0])+math.sin(z*.41-y*.3+ph[1])+math.sin((x+z)*.19+ph[2])
        return v>.45 and n.random()<dict(iron=.13,diamond=.055,emerald=.065)[kind]
    for x in range(W+1):
        for z in range(D+1):
            for y in range(DEPTH):
                if rich(x,y,z): s.set(x,y,z,block if n.random()<.02 else (do if y<3 else o))
                else: s.set(x,y,z,'deepslate' if y<3 else ('calcite' if kind=='diamond' else 'stone'))
    # open quarry in front of the houses, with a bridge across
    for x in range(16,37):
        for z in range(1,6):
            inset=0
            for y in range(2,DEPTH+1):
                s.air(x,y,z)
            if n.random()<(.75 if kind=='iron' else .3): s.set(x,1,z,do if n.random()<.9 else block)
    for x in range(16,37):
        for y in range(2,DEPTH):
            if n.random()<(.85 if kind=='iron' else .3): s.set(x,y,6,o if n.random()<.92 else block)
    for x in (15,37):
        for z in range(1,6):
            for y in range(2,DEPTH):
                if n.random()<(.85 if kind=='iron' else .3): s.set(x,y,z,o)
    for x in range(24,29):
        for z in range(0,7): s.set(x,DEPTH,z,'spruce_planks' if kind=='iron' else ('smooth_quartz' if kind=='diamond' else 'mossy_stone_bricks'))
    fence='spruce_fence' if kind=='iron' else ('birch_fence' if kind=='diamond' else 'mossy_stone_brick_wall')
    for x in (24,28):
        for z in range(0,7): s.set(x,DEPTH+1,z,fence)
        lantern(s,x,DEPTH+2,0,soul=kind=='diamond'); lantern(s,x,DEPTH+2,6,soul=kind=='diamond')
    for x in (17,21,31,35): lantern(s,x,2,3,soul=kind=='diamond')
    # ore veins climbing the cave walls
    for (x,y,z),(b,p) in list(s.v.items()):
        if y>DEPTH and (x<9 or x>W-9 or z>D-8) and b in ('stone','andesite','tuff','deepslate','calcite','diorite','moss_block','mossy_cobblestone','gold_ore','copper_ore','iron_ore'):
            v=math.sin(x*.5+y*.45+ph[3])+math.sin(z*.55+y*.3+ph[4])
            if v>.55 and n.random()<(.35 if kind=='iron' else .12): s.v[(x,y,z)]=(block if n.random()<.02 else o,{})

def extras(s,kind):
    d=DEPTH
    if kind=='iron':
        # crane over the quarry, mine rails, ore piles
        s.fill(13,d+1,3,13,d+9,3,'spruce_fence'); s.fill(13,d+9,3,20,d+9,3,'dark_oak_log',axis='x'); s.fill(19,d+3,3,19,d+8,3,'chain',axis='y'); s.set(19,d+2,3,'barrel',facing='up')
        for x in range(3,23): s.set(x,d+1,7,'rail',shape='east_west')
        for x,z in ((39,3),(42,5),(10,3)):
            s.fill(x,d+1,z,x+1,d+1,z+1,'raw_iron_block'); s.set(x,d+2,z,'raw_iron_block')
        s.fill(45,d+1,6,46,d+2,7,'iron_block')
    else:
        gem='diamond_block' if kind=='diamond' else 'emerald_block'
        stone,trim=('smooth_quartz','gold_block') if kind=='diamond' else ('polished_andesite','gold_block')
        for x in (6,46): statue(s,x,d+1,4,stone,trim,gem)
        if kind=='diamond': diamond_heart(s,26,d+1,14)
        else: emerald_tree(s,26,d,14)
        for x,z in ((18,9),(34,9),(18,19),(34,19)):
            s.fill(x,d+1,z,x,d+8,z,'quartz_pillar' if kind=='diamond' else 'mossy_stone_bricks',**({'axis':'y'} if kind=='diamond' else {}))
            s.set(x,d+9,z,gem); s.set(x,d+10,z,'sea_lantern' if kind=='diamond' else 'shroomlight')
        for x in (18,34):
            s.fill(x,d+8,10,x,d+8,18,'prismarine_bricks' if kind=='diamond' else 'oxidized_cut_copper')
            for z in (12,16):
                if kind=='diamond': s.fill(x,d+6,z,x,d+7,z,'chain',axis='y'); s.set(x,d+5,z,'sea_lantern')
                else:
                    for i in range(1,4): s.set(x,d+8-i,z,'cave_vines' if i==3 else 'cave_vines_plant',berries='true')

def build(kind,in_game=False):
    base=village('dwarf'); recolor(base,SWAP[kind])
    if kind!='iron':  # plaza in front of the forge is taken by the centrepiece; drop the old street lamps there
        for x in (20,32):
            for y in range(1,5): base.air(x,y,11)
    s=S(); s.put(base,0,DEPTH,0)
    vein(s,kind,in_game); extras(s,kind)
    if in_game: enclose(s,kind)
    connect(s); return s

def enclose(s,kind):
    """closed rock shell; only cells inside the cavern are cleared to air"""
    n=random.Random(77); wall=mix(('calcite' if kind=='diamond' else 'stone',6),('andesite',2),('tuff',2))
    s.inside=set()
    for x in range(W+1):
        for z in range(D+1):
            edge=min(x,W-x,z,D-z)
            ceil=int(DEPTH+22+min(edge,10)*.9+n.uniform(-1,1))
            if 16<=z and 36<=x<=49 and z<=36: ceil=max(ceil,DEPTH+28)   # room for the gear tower
            rim=x<=1 or x>=W-1 or z<=1 or z>=D-1
            for y in range(DEPTH,ceil):
                if (x,y,z) in s.v: continue
                door=z<=1 and 24<=x<=28 and DEPTH<y<=DEPTH+4
                if rim and y>DEPTH and not door: s.set(x,y,z,wall())
                else: s.inside.add((x,y,z))
            top=max([ceil]+[y+1 for y in range(ceil,ceil+6) if (x,y,z) in s.v])
            s.set(x,top,z,wall()); s.set(x,top+1,z,wall())
            if not rim and n.random()<.03:
                s.set(x,top-1,z,wall()); lantern(s,x,top-2,z,soul=kind=='diamond',hanging=True)
    for y in range(DEPTH):
        for x in range(W+1):
            for z in range(D+1):
                if (x,y,z) not in s.v: s.inside.add((x,y,z))

def nbt_village(s,path):
    xs,ys,zs=zip(*s.v); size=[max(xs)+1,max(max(ys),max(p[1] for p in s.inside))+1,max(zs)+1]
    pal=[]; idx={}
    def state(b,p):
        k=(b,tuple(sorted(p.items())))
        if k not in idx:
            idx[k]=len(pal); e={'Name':'minecraft:'+b}
            if p: e['Properties']={a:str(c) for a,c in p.items()}
            pal.append(e)
        return idx[k]
    blocks=[{'pos':list(p),'state':state(*v)} for p,v in s.v.items()]+[{'pos':list(p),'state':state('air',{})} for p in s.inside if p not in s.v]
    t,d=st.T({'DataVersion':3465,'size':size,'palette':pal,'blocks':blocks,'entities':[]})
    open(path,'wb').write(gzip.compress(bytes([10,0,0])+d)); return size

PACK='/home/claude/mod/datapack'
def datapack():
    shutil.rmtree(PACK,ignore_errors=True)
    base=f'{PACK}/data/kobolds_dwarves'
    for d in ('structures','worldgen/structure','worldgen/template_pool','worldgen/structure_set'): os.makedirs(f'{base}/{d}')
    def w(p,o): json.dump(o,open(p,'w'),indent=1)
    w(f'{PACK}/pack.mcmeta',{"pack":{"pack_format":15,"description":"Деревни дворфов на рудных жилах"}})
    for f in os.listdir(st.OUT): shutil.copy(f'{st.OUT}/{f}',f'{base}/structures/{f}')
    stats={}
    for kind in ORE:
        name=f'dwarf_village_{kind}'; s=build(kind,True)
        size=nbt_village(s,f'{base}/structures/{name}.nbt')
        stats[kind]=(size,sum(1 for b,_ in s.v.values() if b.endswith(f'{kind}_ore')))
        w(f'{base}/worldgen/template_pool/{name}.json',{"fallback":"minecraft:empty","elements":[{"weight":1,"element":{"element_type":"minecraft:single_pool_element","location":f"kobolds_dwarves:{name}","processors":"minecraft:empty","projection":"rigid"}}]})
        w(f'{base}/worldgen/structure/{name}.json',{"type":"minecraft:jigsaw","biomes":"#minecraft:is_overworld","step":"underground_structures","spawn_overrides":{},"terrain_adaptation":"none",
            "start_pool":f"kobolds_dwarves:{name}","size":1,"start_height":{"type":"minecraft:uniform","min_inclusive":{"absolute":-48},"max_inclusive":{"absolute":-8}},"max_distance_from_center":80,"use_expansion_hack":False})
    w(f'{base}/worldgen/structure_set/dwarf_villages.json',{"structures":[{"structure":f"kobolds_dwarves:dwarf_village_{k}","weight":wt} for k,wt in (('iron',18),('diamond',1),('emerald',1))],
        "placement":{"type":"minecraft:random_spread","spacing":32,"separation":10,"salt":84127365}})
    print(stats)

PREVIEW_LABEL=dict(dwarf_village_iron='Железная жила',dwarf_village_diamond='Алмазная (редкая)',dwarf_village_emerald='Изумрудная (редкая)')
def preview():
    head='export default '
    data=json.loads(open('/home/claude/web/scenes.js').read()[len(head):])
    for k in [k for k in data if k.startswith('dwarf_village')]: del data[k]
    new={}
    for kind in ORE:
        s=build(kind); gs={c for g in s.gears for c in g['cells']}
        pal=[]; idx={}; bl=[]
        for (x,y,z),(b,p) in s.v.items():
            k=json.dumps([b,p],sort_keys=True)
            if k not in idx: idx[k]=len(pal); pal.append([b,p])
            bl.append([x,y,z,idx[k],0 if (x,y,z) in gs else -1])
        name=f'dwarf_village_{kind}'
        new[name]=dict(label=PREVIEW_LABEL[name],pal=pal,blocks=bl,gears=[dict(r=g['r'],b=g['b'],hub=g['hub'],c=g['c'],axis=g['axis'],speed=g['speed']) for g in s.gears])
    new.update(data)
    open('/home/claude/web/scenes.js','w').write(head+json.dumps(new,separators=(',',':')))
datapack(); preview()
