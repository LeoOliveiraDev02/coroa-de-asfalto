import re,math
GLB='/home/claude/modelos/glb/0897a975.glb'; SAIDA='/home/claude/real/tri9'; ESCALA=.00618; FRENTE='Y+'; DESLOCA=(0,0,.36); AMOSTRAS=160; ALCANCE=1.4; EPS=.0006; CHAO=(1.5,2.1)
VIDROS={'vidro','lenteF','lenteV','leite'}
MAT={'Aluminum':'aluminio','Dull_Metal':'aco','Black_Powder_Coating':'pretoF','Tires':'pneu','Black_Plastic':'plastico','Dark_Metal':'escuro','Black_Paint':'pretoA','Flat_Black_Paint':'pretoF','Chain_Inner_Plates':'corrente','Chain_Outer_Plates':'corrente','Chain_Rollers':'aco','Engine_Bolt':'aluminio','Engine_Gray_Rough':'motor','Engine_Gray_Smooth':'motorL','Engine_Bronze':'motorL','Wheels':'aro','Black_Rubber':'borracha','Black_Dull_Metal':'pretoF','Electrical':'borracha','Anodized':'ouro','Shiny_Metal':'aco','Paint':'tinta','Glass':'vidro','Brass':'latao','Headers':'escape','Banjo_Bolt':'escuro','Caliper_Spring':'aco','Brake_Pads':'escuro','Seat':'banco','Headlight_Casing':'plastico','Chrome':'cromo','Black_Plastic_Shiny':'pretoB','SMD_LED':'led','SMD_LED_Center':'led','White_PCB':'led','Milky_Plastic':'leite','Brake_Fluid':'latao','Coolant_Bottle':'plastico','Throttle_Cables':'borracha','Clutch_Cable':'borracha','Shock_Coil':'mola','Forks':'ouroF','Red_Plastic_Shiny':'botao','Material.004':'freio','Projector_Source':'led','Dark_Shiny':'pretoB','outer_link_surface__0':'aco','x':'aco','placa':'placa','friso':'friso','espelho':'cromo','espelhoP':'plastico'}
GARFO=re.compile(r'^(fork_tube|lower recievers|bar clamps|bar ends|bars bolts|handlebar|grips|clutch lever|clutch pivot|clutch cable adjuster|brake lever|front brake|front caliper|front fender|front pad|front spacer|front axle|headlight|Headlight|led strips|projector|hazard|horn|ignition|instrument|left controls|right controls|master cylinder|rear turn signal\.001|rear turn signal lens\.001|ride mode|starter kill|throttle cables (bolts|boot|housing)|traction control|turn signal switch|adjustment_screw|head nut|lower triple|abs sensor|abs cable|fork pinch|reach adjuster|banjo bolt_|banjo fitting_|buttons|Retro)')
RF=re.compile(r'^(front rim|front tire|front rotor|fromt rotor|front abs|FrisoF)'); RT=re.compile(r'^(rear tire|rear wheel geometry|rear rotor|rear abs (ring|bolts|sensor ring)|rear sprocket|sprocket nuts|sprocket studs|FrisoT)')
PIVOS={'rodaF':(0,117.69,47.95),'rodaT':(0,-117.7,49.7),'garfo':(0,67.5,141.8),'descanso':(-20,-20,45)}
def regra(n,m):
    t=MAT.get(m)
    if t is None: print('SEM REGRA',n,m); return None
    if n.startswith('frame_'): t='quadro'
    if n.startswith('front fender_'): t='paralama'
    if n.startswith('tail_plastics'): t='paralama'
    if n.startswith(('front rotor outer','rear rotor_')): t='disco'
    if n.startswith('handlebars_'): t='aluminio'
    if n.startswith('license plate'): return None
    if n.startswith('headlight glass') or 'signal' in n and t=='vidro': t='lenteF'
    if n.startswith('tail light glass'): t='lenteV'
    if n.startswith(('kickstand_','kickstand spring cover')): return ('descanso',t)
    if n.startswith('kickstand spring_'): return None
    if n.startswith('engine mounts'): t='quadro'
    if RF.search(n): return ('rodaF',t)
    if RT.search(n): return ('rodaT',t)
    if GARFO.search(n): return ('garfo',t)
    return ('corpo',t)
def ANTES(bpy,obs):
    import mathutils,bmesh
    V=mathutils.Vector; S=bpy.context.scene; mat=lambda n: bpy.data.materials.get(n) or bpy.data.materials.new(n)
    dg=bpy.context.evaluated_depsgraph_get()
    # superfícies grandes ficam lisas de perto
    for o in obs:
        if re.match(r'^(fuel tank_|front fender_|tail_plastics|seat_|tank sides|scoops|tank dressing|subframe cover|headlight faceplate\.001|grips|handlebars_)',o.name):
            me=o.data=o.data.copy(); b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=max(o.dimensions)/max(o.scale)*2e-5 if 0 else 1e-5*max((max(v.co)-0 for v in b.verts),default=1)+1e-7); bmesh.ops.join_triangles(b,faces=b.faces,angle_face_threshold=.7,angle_shape_threshold=.7); cr=b.edges.layers.float.get('crease_edge') or b.edges.layers.float.new('crease_edge')
            for e in b.edges:
                if len(e.link_faces)!=2 or e.calc_face_angle(0)>math.radians(38): e[cr]=1.0
            b.to_mesh(me); b.free()
            if me.attributes.get('custom_normal'): me.attributes.remove(me.attributes['custom_normal'])
            m=o.modifiers.new('s','SUBSURF'); m.levels=2 if len(me.polygons)<1500 else 1; m.render_levels=m.levels; bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
            print('liso',o.name,len(me.polygons))
    def pega(o,d):
        ok,p,*_=S.ray_cast(dg,V(o),V(d)); return p if ok else None
    # friso laranja no aro, dos dois lados
    for nome,cy,cz,r in(('FrisoF',117.69,47.95,36.05),('FrisoT',-117.7,49.7,36.05)):
        for s in(1,-1):
            x={'FrisoF':7.27,'FrisoT':11.42}[nome]+.05; n=180; vs=[]
            for k in range(n):
                a=k/n*2*math.pi
                for q in(-.55,.55): vs.append((s*x,cy+math.cos(a)*(r+q),cz+math.sin(a)*(r+q)))
            fs=[[k*2,(k*2+2)%(2*n),(k*2+3)%(2*n),k*2+1][::-s] for k in range(n)]; me=bpy.data.meshes.new(nome); me.from_pydata(vs,[],fs); me.materials.append(mat('friso')); o=bpy.data.objects.new(nome+('d' if s>0 else 'e'),me); S.collection.objects.link(o); print(me.polygons[0].normal[:])
    # retrovisores: haste e concha com espelho
    for s in(1,-1):
        c=bpy.data.curves.new('h','CURVE'); c.dimensions='3D'; c.bevel_depth=.95; c.bevel_resolution=6; c.resolution_u=16; sp=c.splines.new('BEZIER'); pts=[(s*30,50.5,178),(s*30.4,50,187.5),(s*38,46.5,197),(s*45,44.5,201.5)]; sp.bezier_points.add(3)
        for bp,p in zip(sp.bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
        o=bpy.data.objects.new('RetroH',c); S.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.name='RetroH%d'%s; o.data.materials.append(mat('espelhoP')); bpy.ops.object.shade_smooth()
        b=bmesh.new(); nu,nv=96,22; g=[]; C=[(-11.2,-2.6),(-10.6,1.8),(-6.0,4.5),(1.5,5.7),(8.6,4.9),(13.6,1.9),(13.4,-.4),(8.6,-3.0),(1.0,-4.7),(-7.0,-4.9)]; nc=len(C); cont=[]
        for i in range(nu):
            t=i/nu*nc; k=int(t); f=t-k; p=[C[(k+j-1)%nc] for j in range(4)]; cont.append([.5*((2*p[1][c])+(-p[0][c]+p[2][c])*f+(2*p[0][c]-5*p[1][c]+4*p[2][c]-p[3][c])*f*f+(-p[0][c]+3*p[1][c]-3*p[2][c]+p[3][c])*f**3) for c in(0,1)])
        if s>0: cont=cont[::-1]
        for X,Z in cont: g.append([(X*s*k,-(5.2*(1-k**3.2)**.55)*(1-.18*X/13),Z*k) for k in [math.sin(j/(nv-1)*math.pi/2) for j in range(nv)]])
        vv=[[b.verts.new(V((x,-y,z))) for x,y,z in l] for l in g]
        for i in range(nu):
            for j in range(nv-1): b.faces.new((vv[i][j],vv[(i+1)%nu][j],vv[(i+1)%nu][j+1],vv[i][j+1]))
        bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4); me=bpy.data.meshes.new('conc'); b.to_mesh(me); 
        o=bpy.data.objects.new('RetroC%d'%s,me); S.collection.objects.link(o); me.materials.append(mat('espelhoP')); M=mathutils.Matrix.Translation((s*54,45.2,205))@mathutils.Euler((math.radians(4),math.radians(-s*6),math.radians(-s*12))).to_matrix().to_4x4(); o.matrix_world=M
        b.normal_update(); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); [setattr(p,'use_smooth',True) for p in me.polygons]
        f=[g[i][-1] for i in range(nu)]; vs=[(x*.93,-.15,z*.93) for x,_,z in f]+[(x,0,z) for x,_,z in f]; fa=[list(range(nu))]; m2=bpy.data.meshes.new('esp'); m2.from_pydata(vs,[],fa); m2.materials.append(mat('espelho')); o2=bpy.data.objects.new('RetroE%d'%s,m2); S.collection.objects.link(o2); o2.matrix_world=M
        m3=bpy.data.meshes.new('esb'); m3.from_pydata(vs,[],[[i,(i+1)%nu,nu+(i+1)%nu,nu+i] for i in range(nu)]); m3.materials.append(mat('espelhoP')); o3=bpy.data.objects.new('RetroB%d'%s,m3); S.collection.objects.link(o3); o3.matrix_world=M
    # placa traseira, com moldura
    me=bpy.data.meshes.new('placa'); w,h=15.2,12.6; me.from_pydata([(-w,-113.2,112.6),(w,-113.2,112.6),(w,-106.0,112.6+2*h*.94),(-w,-106.0,112.6+2*h*.94)],[],[[1,0,3,2]]); uv=me.uv_layers.new(); 
    for l in me.loops: uv.data[l.index].uv=[(1,0),(0,0),(0,1),(1,1)][l.vertex_index]
    me.materials.append(mat('placa')); o=bpy.data.objects.new('PlacaT',me); S.collection.objects.link(o); print('placa n',me.polygons[0].normal[:])
    bpy.context.view_layer.update()
