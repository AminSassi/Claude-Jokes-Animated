import json,os,urllib.request,concurrent.futures as cf
R='D:/Work/Weird Stories/assets/ph/'
UA={'User-Agent':'asset-fetch/1.0'}
M='''GothicBed_01 ClassicNightstand_01 painted_wooden_nightstand desk_lamp_arm_01 alarm_clock_01 vintage_telephone_wall_clock wall_clock Sofa_01 sofa_02 sofa_03 modern_arm_chair_01 ArmChair_01 modern_coffee_table_01 CoffeeTable_01 Television_01 television_02 potted_plant_01 potted_plant_02 potted_plant_04 fancy_picture_frame_01 fancy_picture_frame_02 hanging_picture_frame_01 hanging_picture_frame_02 hanging_picture_frame_03 wooden_bookshelf_worn modern_wooden_cabinet modern_ceiling_lamp_01 hanging_industrial_lamp Chandelier_01 dining_table dining_chair_02 painted_wooden_chair_01 WoodenTable_01 round_wooden_table_01 side_table_01 throw_pillows_01 electric_stove vintage_microwave painted_wooden_cabinet painted_wooden_cabinet_02 drawer_cabinet carved_wooden_plate wooden_bowl_01 brass_candleholders wine_bottles_01 tea_set_01 cardboard_box_01 wooden_crate_01 steel_frame_shelves_01 metal_office_desk classic_laptop SchoolDesk_01 SchoolChair_01 GreenChair_01 plastic_monobloc_chair_01 bar_chair_round_01 plunger rubber_duck_toy all_purpose_cleaner ornate_mirror_01 metal_trash_can vintage_wooden_drawer_01 strawberry_chocolate_cake croissant hamburger_buns food_apple_01 street_rat boombox football wooden_picnic_table garden_gnome garden_sprinkler_01 watering_can_metal_01 planter_box_01 painted_wooden_bench street_lamp_01 fire_hydrant fir_tree_01 island_tree_01 tree_small_02 dead_tree_trunk fern_02 shrub_01 shrub_03 rock_07 rock_moss_set_01 stone_01 namaqualand_boulder_02 grass_medium_01 folding_wooden_stool standing_chalkboard_01 vintage_grandfather_clock_01 outdoor_table_chair_set_01 round_spectacles digital_wrist_watch clipboard Shelf_01 tree_stump_01 office_notepads barrel_03 lateral_sea_marker metal_detector vintage_suitcase book_encyclopedia_set_01 marble_bust_01 horse_statue_01'''.split()
T='''wood_floor laminate_floor_02 wood_floor_worn herringbone_parquet beige_wall_001 painted_plaster_wall white_plaster_02 grey_plaster_02 brown_leather floor_tiles_06 long_white_tiles bathroom_tiles_x tiled_floor_001 interior_tiles concrete_floor_02 concrete_wall_006 brick_wall_001 red_brick_03 aerial_grass_rock leafy_grass grass_path_3 sparse_grass aerial_grass_rock grass_path_2 forrest_ground_01 forest_leaves_02 brown_mud_leaves_01 snow_02 snow_03 asphalt_02 clean_asphalt concrete_pavement sand_01 aerial_beach_01 dirty_carpet fabric_pattern_07 fabric_pattern_05 denim_fabric wood_planks_grey oak_veneer_01 dark_wood marble_01 rough_linen wood_table_001 roof_07 blue_painted_planks white_planks_clean brown_planks_03 plywood'''.split()
H='kloofendal_48d_partly_cloudy_puresky qwantani_puresky autumn_park moonless_golf dikhololo_night rosendal_plains_2 studio_small_09 lebombo snowy_field snowy_forest'.split()
def J(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
def D(u,f):
    if os.path.exists(f): return 0
    os.makedirs(os.path.dirname(f),exist_ok=True); b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=180).read(); open(f+'.part','wb').write(b); os.replace(f+'.part',f); return len(b)
def model(m):
    try:
        g=J('https://api.polyhaven.com/files/'+m)['gltf']; g=g[sorted(g,key=lambda k:int(k[:-1]))[0]]['gltf']; n=D(g['url'],R+f'{m}/{m}.gltf')
        for p,v in g['include'].items(): n+=D(v['url'],R+f'{m}/{p}')
        return m,n
    except Exception as e: return m,'FAIL '+str(e)[:80]
def tex(t):
    try:
        j=J('https://api.polyhaven.com/files/'+t); n=0
        for k,o in (('Diffuse','diff'),('nor_gl','nor'),('Rough','rough')):
            if k in j: n+=D(j[k]['1k']['jpg']['url'],R+f'../tex/{t}_{o}.jpg')
        return t,n
    except Exception as e: return t,'FAIL '+str(e)[:80]
def hdr(t):
    try: return t,D(J('https://api.polyhaven.com/files/'+t)['hdri']['1k']['hdr']['url'],R+f'../hdr/{t}.hdr')
    except Exception as e: return t,'FAIL '+str(e)[:80]
with cf.ThreadPoolExecutor(5) as x:
    r=list(x.map(model,M))+list(x.map(tex,T))+list(x.map(hdr,H))
print([q for q in r if isinstance(q[1],str)]); print(sum(q[1] for q in r if not isinstance(q[1],str))/1e6,'MB')
