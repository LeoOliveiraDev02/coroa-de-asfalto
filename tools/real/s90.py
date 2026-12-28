import re,math
GLB='/home/claude/modelos/glb/9462b07c.glb'; SAIDA='/home/claude/real/s90'; ESCALA=.9925; DESLOCA=(0,-(-1.61+1.33)/2,-.022); AMOSTRAS=128; ALCANCE=2.5
VIDROS={'vidro','lenteF','lenteL','lenteV','luzdia','seta','vidroP','brilhoL','onda'}
FORA=re.compile(r'Emblem|Lettering|Logo|^Null_null|FrontCamera')
MAT={'Car_Paint':'tinta','Glass':'vidro','Glass_headlights':'lenteF','Black_Glass':'pretoB','Glass_Taillight':'lenteV','Translucent_Glass.001':'brilhoL','Translucent_Glass':'brilhoL','Glass_wavey':'onda','GlassRunninglight':'luzdia','turnsignal':'seta','heaxagon_glass':'seta','Turn_signaltaillight':'seta','Black_Glossy':'pretoB','Plastic':'plastico','Plastic.001':'plastico','Chrome':'cromo','chrome.001':'aco','tailpipes':'cromo','Metal_Rough':'refletor','Metal_Rough.001':'aco','metal_rough.002':'aco','Metal_Turnsignal':'refletor','Metal_Black_Rough':'plastico','rubber':'borracha','null':'nulo','null.002':'nulo','Rims.001':'aro','Tire.001':'pneu','disc.001':'disco','caliper':'pinca','emission':'freio','Taillight':'lanterna','Headlight_Insides':'farol','Front_Seat':'banco','Rear_Seats':'bancoT','Shell':'forro','Dashboard':'painel','DoorPanelFront':'portaF','DoorPanelRear':'portaT','CenterConsole':'console','Steeringwheel':'direcao','crystal':'vidro','infotainmentScreen':'tela','Speedometer':'relogio','x':'plastico','placa':'placa','emblema':'cromo','emblemaP':'pretoB'}
Z=.385; REPETE={'rodaE':[-2.94*ESCALA],'rodaD':[-2.94*ESCALA]}; PIVOS={'rodaE':(.82,-1.61,Z),'rodaD':(-.82,-1.61,Z),'volante':(.385,-.585,.865)}
def regra(n,m):
    if FORA.search(n): return None
    t=MAT.get(m)
    if t is None: print('SEM REGRA',n,m); return None
    c=re.search(r' (FL|FR|RL|RR)_',n)
    if c and not n.startswith('Caliper'): return {'FL':('rodaE',t),'FR':('rodaD',t)}.get(c[1])
    if c: return ('pinca'+c[1],t)
    if n.startswith('SteeringWheel_'): return ('volante',t)
    if n.startswith('Gas/Brake'): return ('corpo','pedal')
    if n.startswith('Taillight glass_Glass_') : return ('corpo','lenteV2')
    if n.startswith('Windsheild _') : return ('corpo','vidro')
    if n.startswith('Windsheild Null') or n.startswith('Windsheild Rear Null') or n.startswith('QuarterPanelGlass Null'): return ('corpo','faixa')
    if n.startswith('Glass Headlight_Black'): return ('corpo','pretoB')
    return ('corpo',t)
VIDROS.add('lenteV2')
def ANTES(bpy,obs):
    import mathutils
    S=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
    def mat(n):
        return bpy.data.materials.get(n) or bpy.data.materials.new(n)
    def placa(y,z,s,w=.40,h=.13):
        pts=[]
        for dx in(-w*.42,0,w*.42):
            for dz in(-h*.4,0,h*.4):
                ok,p,nn,_,o,_=S.ray_cast(dg,mathutils.Vector((dx,y,z+dz)),mathutils.Vector((0,-s,0)))
                if ok: pts.append((p.y*s,dz))
        yb=max(p[0] for p in pts); sup=[p[0] for p in pts if p[1]>0]; inf=[p[0] for p in pts if p[1]<0]; inc=(max(sup)-max(inf))/(h*.8); inc=max(-.18,min(.18,inc)); print('placa',yb*s,inc)
        n=24; V=[];r=.012
        for i in range(4):
            cx,cz=[(1,1),(-1,1),(-1,-1),(1,-1)][i]
            for k in range(6): a=math.pi/2*(i+k/5); V.append(((w/2-r)*cx+math.cos(a)*r,(h/2-r)*cz+math.sin(a)*r))
        vs=[(x*(-s if s>0 else 1)*(1),(yb+.006+c*.004+z_*inc)*s,z+z_) for c in(0,1) for x,z_ in V]; fs=[list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]
        me=bpy.data.meshes.new('placa'); me.from_pydata(vs,[],fs); uv=me.uv_layers.new()
        for l in me.loops: x,z_=V[l.vertex_index%n]; uv.data[l.index].uv=(x/w+.5,z_/h+.5)
        me.validate(); o=bpy.data.objects.new('Placa'+('T' if s>0 else 'F'),me); S.collection.objects.link(o); me.materials.append(mat('placa'))
        import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    placa(-4,.435,-1); placa(4,.52,1)
    # emblema próprio do jogo: anel com um V
    y0=-2.497; zc=.668
    bpy.ops.mesh.primitive_torus_add(major_radius=.052,minor_radius=.0065,major_segments=72,minor_segments=14,location=(0,y0,zc),rotation=(math.pi/2,0,0)); bpy.context.object.name='Marca1'; bpy.context.object.data.materials.append(mat('emblema')); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(radius=.050,depth=.010,vertices=72,location=(0,y0+.004,zc),rotation=(math.pi/2,0,0)); bpy.context.object.name='Marca2'; bpy.context.object.data.materials.append(mat('emblemaP'))
    for s in(1,-1):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(s*.0135,y0-.004,zc+.001),rotation=(0,s*.40,0)); o=bpy.context.object; o.scale=(.0085,.010,.066); o.name='Marca3'; m=o.modifiers.new('b','BEVEL'); m.width=.0022; m.segments=3; bpy.ops.object.modifier_apply(modifier='b'); o.data.materials.append(mat('emblema')); bpy.ops.object.shade_smooth()
    bpy.context.view_layer.update()
def T(a,b=None,c=None): return {k:v for k,v in dict(cor=a,orm=b,nor=c).items() if v}
I=lambda *n:T(*[f'Image_{i}' if i is not None else None for i in n])
TEXTURAS={'aro':I(3,4,5),'pneu':I(6,7,8),'disco':I(0),'pinca':I(None,1,2),'banco':I(18,19,20),'bancoT':I(21,22,23),'forro':I(12,13,14),'painel':I(30,31,32),'portaF':I(15,16,17),'portaT':I(9,10,11),'console':I(24,25,26),'direcao':I(27,28,29),'tela':I(35),'relogio':I(34),'lanterna':I(36,37,38),'farol':I(39,40,41),'luzdia':I(None,42,43),'seta':I(None,None,44)}
