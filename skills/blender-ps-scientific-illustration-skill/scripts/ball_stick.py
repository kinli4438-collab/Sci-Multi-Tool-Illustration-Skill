"""Turn an explicit edge graph into a non-destructive ball-and-strut object.

Run inside Blender 5.x. Importing this file does not edit a scene. No bonds
are inferred. A simple edge cannot encode bond order, chirality or periodicity.
"""
import math
import bpy


def check_graph(points, links, tolerance=1e-6):
    """Reject ambiguous samples instead of silently moving or merging atoms."""
    pts, edges = [], []
    cells, seen = {}, set()
    if not math.isfinite(tolerance) or tolerance <= 0:
        raise ValueError("tolerance must be finite and positive")
    for i, p in enumerate(points):
        p = tuple(float(v) for v in p)
        if len(p) != 3 or not all(map(math.isfinite, p)):
            raise ValueError(f"Invalid coordinate at vertex {i}")
        c = tuple(math.floor(v / tolerance) for v in p)
        for x in range(c[0] - 1, c[0] + 2):
            for y in range(c[1] - 1, c[1] + 2):
                for z in range(c[2] - 1, c[2] + 2):
                    for j in cells.get((x, y, z), []):
                        if math.dist(p, pts[j]) <= tolerance:
                            raise ValueError(f"Check coincident vertices {j}, {i}")
        cells.setdefault(c, []).append(i)
        pts.append(p)
    for a, b in links:
        if type(a) is not int or type(b) is not int or min(a,b) < 0 or max(a,b) >= len(pts):
            raise ValueError(f"Invalid zero-based indices: {a}, {b}")
        pair = (min(a,b), max(a,b))
        if a == b or pair in seen:
            raise ValueError(f"Self edge or duplicate edge: {pair}")
        edges.append(pair)
        seen.add(pair)
    if not pts or not edges:
        raise ValueError("Supply vertices and explicit unique edges")
    return pts, edges


def make_graph(name, points, links, ball_material, strut_material,
               ball_radius=0.09, strut_radius=0.03, collection=None, tolerance=1e-6):
    """Create only a new mesh, object and local modifier. Return the object."""
    pts, edges = check_graph(points, links, tolerance)
    if not 0 < strut_radius <= ball_radius or not math.isfinite(ball_radius):
        raise ValueError("Use finite 0 < strut radius <= ball radius")
    if not ball_material or not strut_material:
        raise ValueError("Specify both Blender materials")
    mesh = bpy.data.meshes.new(name + " | Nodes and edges")
    mesh.from_pydata(pts, edges, [])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    (collection or bpy.context.collection).objects.link(obj)
    obj["source_vertices"] = len(pts)
    obj["source_edges"] = len(edges)
    group = bpy.data.node_groups.new(name + " | Ball and strut", "GeometryNodeTree")
    group.is_modifier = True
    group.interface.new_socket(name="Geometry", in_out='INPUT', socket_type="NodeSocketGeometry")
    for label, radius in (("Ball radius",ball_radius), ("Strut radius",strut_radius)):
        sock = group.interface.new_socket(name=label, in_out='INPUT', socket_type="NodeSocketFloat")
        sock.min_value = 0.000001
        sock.default_value = radius
    group.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type="NodeSocketGeometry")

    def node(t, x, y, label):
        item = group.nodes.new(t)
        item.location = (x,y)
        item.label = label
        item.width = 170
        return item

    def wire(a, out_port, b, in_port):
        group.links.new(a.outputs[out_port], b.inputs[in_port])

    src = node('NodeGroupInput',-990,180,"Source graph")
    src2 = node('NodeGroupInput',-990,-245,"Same source graph")
    sphere = node('GeometryNodeMeshIcoSphere',-750,410,"One sphere")
    sphere.inputs['Subdivisions'].default_value = 3
    wire(src,'Ball radius',sphere,'Radius')
    shade_ball = node('GeometryNodeSetShadeSmooth',-530,410,"Smooth ball")
    wire(sphere,'Mesh',shade_ball,'Mesh')
    ball = node('GeometryNodeSetMaterial',-300,410,"Ball finish")
    ball.inputs['Material'].default_value = ball_material
    wire(shade_ball,0,ball,'Geometry')
    inst = node('GeometryNodeInstanceOnPoints',-60,235,"One per vertex")
    wire(src,'Geometry',inst,'Points')
    wire(ball,0,inst,'Instance')
    paths = node('GeometryNodeMeshToCurve',-750,-170,"Edges only")
    wire(src2,'Geometry',paths,'Mesh')
    profile = node('GeometryNodeCurvePrimitiveCircle',-750,-400,"Circular section")
    profile.mode = 'RADIUS'
    profile.inputs['Resolution'].default_value = 16
    wire(src2,'Strut radius',profile,'Radius')
    rods = node('GeometryNodeCurveToMesh',-530,-170,"Make tubes")
    wire(paths,'Curve',rods,'Curve')
    wire(profile,'Curve',rods,'Profile Curve')
    rods.inputs['Fill Caps'].default_value = True
    shade_rod = node('GeometryNodeSetShadeSmooth',-300,-170,"Smooth tubes")
    wire(rods,'Mesh',shade_rod,'Mesh')
    rod = node('GeometryNodeSetMaterial',-60,-170,"Strut finish")
    rod.inputs['Material'].default_value = strut_material
    wire(shade_rod,0,rod,'Geometry')
    join = node('GeometryNodeJoinGeometry',175,60,"Keep instances")
    wire(rod,0,join,'Geometry')
    wire(inst,0,join,'Geometry')
    dest = node('NodeGroupOutput',410,60,"Output")
    wire(join,'Geometry',dest,'Geometry')
    mod = obj.modifiers.new("Radii | Geometry Nodes",'NODES')
    mod.node_group = group
    return obj
