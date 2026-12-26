import json,os,urllib.request as U,concurrent.futures as F,zipfile,io,sys
H={'User-Agent':'coroa-de-asfalto'};B='/home/claude/tx-fonte/hd'
def get(u,p):
    if os.path.exists(p) and os.path.getsize(p): return
    for k in range(4):
        try:
            d=U.urlopen(U.Request(u,headers=H),timeout=600).read();open(p+'.t','wb').write(d);os.rename(p+'.t',p);return
        except Exception as e: err=e
    print('FALHA',u,err,flush=True)
files=lambda i:json.loads(U.urlopen(U.Request('https://api.polyhaven.com/files/'+i,headers=H),timeout=60).read())
TX='asphalt_02 forrest_ground_01 mud_forest rock_face_03 snow_02 dark_rock burned_ground_01 mossy_cobblestone large_sandstone_blocks_01 rusty_corrugated_iron concrete_wall_008 red_dirt_mud_01 gravel_ground_01 bark_brown_02 cliff_side aerial_rocks_02 rocks_ground_08 metal_plate_02 coast_sand_rocks_02 asphalt_04 leafy_grass forest_leaves_02 aerial_grass_rock concrete_wall_006 concrete_tile_facade clay_roof_tiles_02 grey_plaster_02 beige_wall_001 brick_wall_09 corrugated_iron_02 painted_metal_shutter rusty_metal_shutter worn_shutter concrete_pavement_02 palm_tree_bark'.split()
INT='phone_shop comfy_cafe auto_service autoshop_01 decor_shop gear_store witsand_woolshop gym_01 crossfit_gym warm_restaurant bush_restaurant warm_bar cowboy_town_saloon carpentry_shop_01 carpentry_shop_02 machine_shop_01 machine_shop_03 aft_lounge anniversary_lounge billiard_hall hotel_room lythwood_room lythwood_lounge hospital_room hospital_room_2 surgery childrens_hospital lebombo kiara_interior art_studio artist_workshop reading_room kart_club newman_cafeteria newman_lobby cinema_lobby yoga_room storeroom small_workshop cayley_interior en_suite wooden_lounge combination_room school_hall relax_inn_seaview_suite unfinished_office blender_institute poly_haven_studio country_club barbershop'.split()
CEU='belfast_sunset_puresky the_sky_is_on_fire kloofendal_overcast_puresky kloppenheim_02_puresky'.split()
J=[]
for t in TX:
    try: f=files(t)
    except Exception as e: print('sem',t,e);continue
    for k,n in(('Diffuse','d'),('nor_gl','n'),('arm','a'),('Displacement','h')):
        if k in f: J.append((f[k]['4k' if n!='h' else '2k']['jpg']['url'],f'{B}/ph/{t}_{n}.jpg'))
J+=[(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/{i}.jpg',f'{B}/int/{i}.jpg') for i in INT]
with F.ThreadPoolExecutor(8) as ex: list(ex.map(lambda a:get(*a),J))
print('ph ok',flush=True)
for h in CEU:
    f=files(h)['hdri'];k='8k';get(f[k]['hdr']['url'],f'{B}/ceu/{h}.hdr')
print('ceu ok',flush=True)
def fac(i):
    p=f'{B}/fac/{i}.zip';get(f'https://ambientcg.com/get?file={i}_4K-JPG.zip',p)
    try: zipfile.ZipFile(p).extractall(f'{B}/fac/{i}')
    except Exception as e: print('zip',i,e,flush=True)
with F.ThreadPoolExecutor(5) as ex: list(ex.map(fac,['Facade'+x for x in '001 005 006 009 013 015 017 018B 019B 020B 021B 022B 023B 024B 025B 012'.split()]))
print('fim',flush=True)
