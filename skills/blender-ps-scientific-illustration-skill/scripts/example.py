"""Build an original, illustrative layer stack, with registered Cycles stages.

Usage: blender -b --factory-startup --python-exit-code 1 -P example.py -- --out NEW_FOLDER
Run in a fresh Blender process only. No external textures or downloads.
"""
import argparse
from math import sin, cos, pi, radians, sqrt
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from importlib.util import spec_from_file_location, module_from_spec

spec = spec_from_file_location("science_graph", Path(__file__).with_name("ball_stick.py"))
graph = module_from_spec(spec)
old_cache_flag = sys.dont_write_bytecode
try:
    sys.dont_write_bytecode = True
    spec.loader.exec_module(graph)
finally:
    sys.dont_write_bytecode = old_cache_flag


def finish(name, rgb, rough=0.35, metal=0., transmission=0., ior=1.45):
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    rgba = (*rgb,1.0)
    mat.diffuse_color = rgba
    for k, v in {"Base Color": rgba, "Roughness": rough, "Metallic": metal,
                 "Transmission Weight": transmission, "IOR":ior}.items():
        shader.inputs[k].default_value = v
    return mat


def geometry(name, verts, faces, mat, col):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    col.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def bevel(obj, amount, segs=4, limit=26):
    mod = obj.modifiers.new("Soft rim",'BEVEL')
    mod.width = amount
    mod.segments = segs
    mod.limit_method = 'ANGLE'
    mod.angle_limit = radians(limit)
    mod.harden_normals = True
    return mod


def slab(name, xlo, xhi, ylo, yhi, zlo, zhi, r, b, mat, col):
    corners = [(xhi-r,yhi-r),(xlo+r,yhi-r),(xlo+r,ylo+r),(xhi-r,ylo+r)]
    ring = []
    for i,(cx,cy) in enumerate(corners):
        for j in range(10):
            t = (i + j/9) * pi/2
            ring.append((cx+r*cos(t),cy+r*sin(t)))
    n = len(ring)
    verts = [(x,y,z) for z in (zlo,zhi) for x,y in ring]
    faces = [tuple(reversed(range(n))), tuple(range(n,n*2))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    obj = geometry(name,verts,faces,mat,col)
    for p in list(obj.data.polygons)[2:]:
        p.use_smooth = True
    bevel(obj,b)
    return obj


def honeycomb(radius=0.277):
    # Deliberately schematic. Shared sites are keyed before generating the mesh.
    rows, edges, index = [], set(), {}
    for row in range(-2,3):
        for col in range(-3,4-abs(row%2)):
            cx = sqrt(3)*radius*(col+0.5*(row%2))
            cy = 1.5*radius*row
            ring = []
            for k in range(6):
                th = (k+.5)*pi/3
                key = (round(cx+radius*cos(th),7),round(cy+radius*sin(th),7))
                if key not in index:
                    index[key] = len(rows)
                    rows.append((*key,.102))
                ring.append(index[key])
            for a,b in zip(ring,ring[1:]+ring[:1]):
                edges.add(tuple(sorted((a,b))))
    return rows, sorted(edges)


def peeled_sheet(mat, col):
    # Mesh is parameterized by arc length. Its underside meets the pad plane.
    start, end, pivot = -3.365, 3.365, -1.28
    half, radius, angle = 1.565, 1.16, radians(143.)
    corner, z0 = .17,.2041
    verts, faces, flat = [],[],[]
    n,m=192,20
    for i in range(n+1):
        u = start+(end-start)*i/n
        border = min(u-start,end-u)
        hw = half if border>corner else half-corner+sqrt(max(0.,corner**2-(corner-border)**2))
        d = max(0.,u-pivot)
        a = min(angle,d/radius)
        tail = max(0.,d-radius*angle)
        x = min(u,pivot)+radius*sin(a)+tail*cos(a)
        z = z0+radius*(1-cos(a))+tail*sin(a)
        for j in range(m+1):
            y = hw*(2*j/m-1)
            verts.append((x,y,z))
            flat.append((u,y,z0))
            if i<n and j<m:
                k=i*(m+1)+j
                faces.append((k,k+m+1,k+m+2,k+1))
    ob = geometry("03 | Lifted polymer film",verts,faces,mat,col)
    for p in ob.data.polygons:
        p.use_smooth = True
    # Store both poses as exact shapes. Avoid interpolating as an elastic simulation.
    ob.shape_key_add(name="Peeled")
    pose=ob.shape_key_add(name="Flat")
    for v,pt in zip(pose.data,flat):
        v.co=pt
    pose.value=0
    ob["poses"] = "Flat=0 peeled, Flat=1 laid down. Intermediate values are illustrative."
    s=ob.modifiers.new("Thickness drawn outward",'SOLIDIFY')
    s.thickness=.068
    s.offset=1
    s.use_even_offset=True
    bevel(ob,.022,4)
    return ob


def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()


def lighting(name, loc, power, dims, rgb, col):
    light=bpy.data.lights.new(name,'AREA')
    light.shape='RECTANGLE'
    light.size,light.size_y=dims
    light.energy,light.color=power,rgb
    obj=bpy.data.objects.new(name,light)
    col.objects.link(obj)
    obj.location=loc
    aim(obj,(0,0,.3))
    return obj


def build_scene(sc):
    def collection(name):
        c = bpy.data.collections.new(name)
        sc.collection.children.link(c)
        return c
    base=collection("01   Substrate and contacts")
    graph_col=collection("02   Editable honeycomb")
    film=collection("03   Polymer film")
    rig=collection("04   Locked view and area lights")
    naval=finish("Bottom | blue graphite",(.034,.075,.13),.34,.22)
    porcelain=finish("Top | ceramic",(.71,.828,.90),.32,.06)
    band=finish("Edge | blue grey",(.178,.258,.419),.31,.55)
    gold=finish("Contact | warm metal",(.865,.39,.075),.245,.91)
    ball=finish("Node | graphite blue",(.026,.045,.106),.245,.54)
    strut=finish("Strut | blue steel",(.112,.195,.394),.24,.55)
    polymer=finish("Film | translucent periwinkle",(.325,.435,.865),.105,.0,.94,1.405)
    slab("01 | Substrate",-3.65,3.65,-1.95,1.95,-.56,-.26,.285,.068,naval,base)
    slab("01 | Interlayer",-3.585,3.585,-1.89,1.89,-.26,-.195,.25,.018,band,base)
    slab("01 | Ceramic",-3.62,3.62,-1.92,1.92,-.195,0,.267,.044,porcelain,base)
    for sign,label in [(-1,"L"),(1,"R")]:
        a,b=sorted((sign*2.53,sign*3.22))
        slab("01 | Contact "+label,a,b,-1.24,1.24,0,.204,.125,.032,gold,base)
        for n in (-1,0,1):
            a,b=sorted((sign*1.675,sign*2.565))
            y=n*.831
            slab(f"01 | Trace {label}{n:+d}",a,b,y-.091,y+.091,.001,.147,.05,.019,gold,base)
    pts,edges = honeycomb()
    net = graph.make_graph("02 | Schematic sites",pts,edges,ball,strut,.102,.038,graph_col)
    sheet = peeled_sheet(polymer,film)
    cam = bpy.data.objects.new("View | Orthographic",bpy.data.cameras.new("Ortho"))
    rig.objects.link(cam)
    cam.location=(7.4,-13.7,10.1)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=9.75
    aim(cam,(0,0,1.06))
    cam.lock_location=cam.lock_rotation=(True,True,True)
    sc.camera=cam
    lighting("Key | soft box",(-3.,-4.2,8.7),760,(4,3.4),(1,.95,.87),rig)
    lighting("Fill | side",(5.,-.7,5.),470,(3,5),(.78,.91,1.),rig)
    lighting("Rim | long reflection",(-2.,5.,5.5),680,(6.,1.12),(.88,.97,1),rig)
    strip=lighting("Strip | film contour",(1.7,4.35,5.65),42,(.65,4.6),(.83,.99,1.),rig)
    aim(strip,(-.80,0,2.54))
    strip.rotation_euler.rotate_axis("Z",radians(-18))
    lighting("Front strip",(0.,-6.,2.5),190,(5.,.85),(1.,.95,.9),rig)
    w=bpy.data.worlds.new("Studio daylight")
    if w.node_tree is None:
        w.use_nodes=True
    w.node_tree.nodes['Background'].inputs['Color'].default_value=(.84,.9,1,1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value= .36
    sc.world=w
    sc["purpose"]="Illustrative geometry. No material, lattice constants, measurements or simulation implied."
    sc["film_poses"]="Select 03 film > Shape Keys > Flat = 0 or 1."
    bpy.context.view_layer.objects.active=net
    net.select_set(True)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_perspective='CAMERA'
                space.shading.color_type='MATERIAL'
                space.overlay.show_floor=False
                space.overlay.show_axis_x=False
                space.overlay.show_axis_y=False
                space.overlay.show_extras=False
                space.overlay.show_cursor=False
                space.overlay.show_outline_selected=False
    return net,sheet


def render(sc, out, name):
    sc.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    if not (out/(name+'.png')).is_file():
        raise RuntimeError("Output missing: "+name)


def matte(sc,sheet,out):
    # A coverage matte is intentionally opaque even where the material transmits.
    # The world is invisible. The only object is an opaque white emitter on black.
    sc.render.film_transparent=False
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.
    for ob in sc.objects:
        if ob!=sheet and ob.type != 'CAMERA':
            ob.hide_render=True
    mat=bpy.data.materials.new("White mask")
    if mat.node_tree is None:
        mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    output=nt.nodes.new('ShaderNodeOutputMaterial')
    white=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(white.outputs[0],output.inputs['Surface'])
    sheet.data.materials[0]=mat
    sc.view_settings.view_transform='Raw'
    sc.view_settings.look='None'
    sc.render.image_settings.color_mode='BW'
    sc.cycles.samples=8
    sc.cycles.use_denoising=False
    render(sc,out,"05_peel_mask")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--width",type=int,default=1200)
    parser.add_argument("--samples",type=int,default=24)
    parser.add_argument("--mode",choices=["all","preview","scene"],default="all")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    if not bpy.app.background or bpy.data.filepath or "--factory-startup" not in sys.argv:
        raise RuntimeError("Run in a fresh blender -b --factory-startup process without an input file.")
    if not (320<=args.width<=8192 and 1<=args.samples<=2048):
        raise ValueError("Width must be 320–8192, samples must be 1–2048")
    out=args.out.expanduser().resolve()
    out.mkdir(exist_ok=False,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    sc=bpy.context.scene
    sc.render.engine="CYCLES"
    sc.cycles.device='CPU'
    sc.cycles.samples=args.samples
    sc.cycles.use_denoising=True
    sc.cycles.seed=29
    sc.cycles.max_bounces=12
    sc.cycles.transmission_bounces=8
    sc.render.resolution_percentage=100
    sc.render.resolution_x=args.width
    sc.render.resolution_y=round(.75*args.width)
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.color_depth='16'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.filepath="//render_"
    net,sheet=build_scene(sc)
    bpy.context.view_layer.update()
    print("Graph", len(net.data.vertices), len(net.data.edges),flush=True)
    # Save before temporary visibility and material overrides.
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"interface.blend"),compress=True)
    if args.mode=='scene':
        return
    render(sc,out,"04_peel")
    if args.mode=='all':
        flat = sheet.data.shape_keys.key_blocks['Flat']
        flat.value=1.
        render(sc,out,"03_flat")
        flat.value=0.
        sheet.hide_render=True
        render(sc,out,"02_lattice")
        net.hide_render=True
        render(sc,out,"01_substrate")
        sheet.hide_render=False
        matte(sc,sheet,out)


if __name__=="__main__":
    main()
