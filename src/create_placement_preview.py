"""Dimension-based reference scene, NOT the lost MakerWorld V3 production model.

All support/corner/grille shapes are illustrative. No printing or assembly
clearance claim is made. The external light carrier is deliberately absent.
"""
from pathlib import Path
import base64
import json
import math
import numpy as np
from build123d import (
    Align, Box, Circle, Color, Compound, Cylinder, Pos, RectangleRounded,
    Rot, extrude, export_gltf, export_step,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'preview'
HC = 122.0  # illustrative stand/head position, not a recovered source dimension
PARTS = []
BLUE = (0.12, 0.36, 0.51)
DARK = (0.07, 0.09, 0.10)


def add(name, shape, color, group):
    shape.label = name
    shape.color = Color(*color)
    valid = shape.is_valid() if callable(shape.is_valid) else shape.is_valid
    if not valid:
        raise ValueError(f'Invalid reference shape: {name}')
    PARTS.append({'name': name, 'shape': shape, 'color': color, 'group': group})
    return shape


def rr(w, d, r, h):
    return extrude(RectangleRounded(w, d, r), amount=h)


def head_shape(profile, depth):
    return Pos(0, 0, HC) * Rot(-90, 0, 0) * extrude(profile, amount=depth)


def build():
    # Case footprint and reserved electronic dimensions match the saved notes.
    outer = Pos(0, 0, 2.4) * rr(86, 58, 20, 46)
    inner = Pos(0, 0, 2.3) * rr(82.8, 54.8, 18.4, 44.1)
    case = outer-inner
    case -= Pos(0, -28, 33.4)*Box(29.4, 8, 22.4)
    case -= Pos(0, 28, 30)*Cylinder(5.5, 8, rotation=(90, 0, 0))
    for x in [-43, 43]:
        for y in [-6, -3, 0, 3, 6]:
            case -= Pos(x, y, 13.5)*Box(7, 1.8, 9)
    add('Taban gövdesi — yaklaşık dış biçim', case, BLUE, 'case')
    add('Alt kapak', rr(86, 58, 20, 2.4), (0.24, 0.28, 0.31), 'cover')
    bezel = Pos(0, -30, 33.4)*Box(31, 2, 26)
    bezel -= Pos(0, -30, 33.4)*Box(27, 4, 22)
    add('Çift anahtar çerçevesi', bezel, DARK, 'switch')
    for name, z in [('FAN anahtarı', 39.1), ('IŞIK anahtarı', 27.7)]:
        add(name, Pos(0, -30.5, z)*Box(26, 2.5, 9.5), (0.75, 0.08, 0.065), 'switch')
    jack = Pos(0, 30, 30)*Cylinder(7, 2, rotation=(90, 0, 0))
    jack -= Pos(0, 30, 30)*Cylinder(3, 4, rotation=(90, 0, 0))
    add('DC jak — temsili', jack, DARK, 'jack')
    add('Güç kartı 54×32 zarfı', Pos(0, 8, 6.4)*Box(54, 32, 1.6), (0.10, 0.43, 0.23), 'boards')
    for x in [-18, 18]:
        add('Güç kartı pin zarfı', Pos(x, 8, 10.2)*Box(4, 24, 6), DARK, 'boards')
    for x in [-5, 5]:
        add('Regülatör bileşeni — temsili', Pos(x, 7, 9)*Box(7, 10, 3.6), (0.28, 0.29, 0.30), 'boards')
    add('Mini360 kartı 17×11', Pos(0, -19, 6.4)*Box(17, 11, 1.6), (0.12, 0.35, 0.55), 'boards')
    add('Mini360 trimpotu — temsili', Pos(-4.5, -19, 8.2)*Box(4, 5, 2), (0.68, 0.59, 0.23), 'boards')

    # Support is an illustrative connector. Original leg geometry is missing.
    stand = Pos(0, 13, 50.4)*Box(46, 26, 4)
    for x in [-18, 18]:
        stand += Pos(x, 13, 65.4)*Box(6, 19, 30)
    add('Ayak — temsili biçim', stand, (0.20, 0.24, 0.28), 'stand')

    outer_profile = RectangleRounded(95, 95, 23.5)
    back_ring = outer_profile-RectangleRounded(81.8, 81.8, 16.9)
    back = head_shape(back_ring, 32.6)
    rear_plate = Pos(0, 30.2, 0)*head_shape(outer_profile-Circle(38), 2.4)
    add('Başlık arka gövdesi — yaklaşık', back+rear_plate, BLUE, 'headbody')
    collar = head_shape(outer_profile-RectangleRounded(77, 77, 14), -5.8)
    hood = extrude(outer_profile-RectangleRounded(89.8, 89.8, 20.9), amount=-23)
    hood = hood & (Pos(0, -41.5, -11.5)*Box(110, 18, 26))
    hood = Pos(0, 0, HC)*Rot(-90, 0, 0)*hood
    add('Ön çerçeve / iç üst dudak — yaklaşık', collar+hood, BLUE, 'headfront')

    fan = Pos(0, 14.9, HC)*Box(80, 25, 80)
    fan -= Pos(0, 14.9, HC)*Cylinder(37.5, 29, rotation=(90, 0, 0))
    add('80×80×25 fan çerçevesi', fan, (0.17, 0.19, 0.21), 'fan')
    rotor = Pos(0, 14.9, HC)*Cylinder(14, 9, rotation=(90, 0, 0))
    for a in range(0, 360, 45):
        rotor += Pos(0, 0, HC)*Rot(0, a, 0)*Pos(23, 14.9, 0)*Box(24, 5, 11)
    add('Fan kanatları — temsili', rotor, (0.035, 0.045, 0.05), 'fan')
    add('5 mm karbon filtre zarfı', Pos(0, -2.5, 0)*head_shape(RectangleRounded(75, 75, 14), 5), (0.22, 0.23, 0.235), 'filter')
    grille = None
    for x in [-30, -18, -6, 6, 18, 30]:
        bar = Pos(x, -6.5, HC)*Box(1.4, 1.4, 73)
        grille = bar if grille is None else grille+bar
    for z in [-30, -18, -6, 6, 18, 30]:
        grille += Pos(0, -6.5, HC+z)*Box(73, 1.4, 1.4)
    add('Geniş ızgara — temsili', grille, (0.065, 0.085, 0.095), 'filter')

    # The two LEDs sit INSIDE the roof. There is no exterior bracket or boss.
    for i, x in enumerate([-12.5, 12.5], 1):
        add(f'LED {i} yalıtıcı yapıştırıcı', Pos(x, -16, HC+44.6)*Box(24, 11, .6), (0.67, 0.68, 0.66), 'led')
        add(f'LED {i} PCB 24×11', Pos(x, -16, HC+43.5)*Box(24, 11, 1.6), (0.045, 0.075, 0.055), 'led')
        for j, y in enumerate([-12.8, -16, -19.2], 1):
            add(f'LED {i}.{j} — temsili paket', Pos(x+4, y, HC+41.9)*Box(3, 2.8, 1.6), (0.97, 0.88, 0.55), 'led')
    return Compound(label='V3 yerleşim önizlemesi — ÜRETİM MODELİ DEĞİL', children=[p['shape'] for p in PARTS])


def main():
    OUT.mkdir(exist_ok=True)
    assembly = build()
    scene = {'title': 'Duman emici — V3 yerleşim önizlemesi', 'headCenter': HC,
             'is_original_v3': False, 'is_manufacturing_model': False,
             'notice': 'Ölçü notlarından hazırlanmış yerleşim önizlemesi; orijinal MakerWorld geometrisi değildir.',
             'parts': []}
    for part in PARTS:
        points, faces = part['shape'].tessellate(.22, .28)
        vertices = np.asarray([[v.X, v.Y, v.Z] for v in points], dtype=float)
        triangles = vertices[np.asarray(faces)]
        normals = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
        normals /= np.maximum(np.linalg.norm(normals, axis=1), 1e-12)[:, None]
        data = np.column_stack((triangles.reshape(-1, 3), np.repeat(normals, 3, axis=0))).astype('<f4')
        bb = part['shape'].bounding_box()
        scene['parts'].append({'name': part['name'], 'group': part['group'], 'color': part['color'],
                               'vertexCount': len(data), 'mesh': base64.b64encode(data.tobytes()).decode(),
                               'bounds': [bb.min.X, bb.min.Y, bb.min.Z, bb.max.X, bb.max.Y, bb.max.Z]})
    (OUT/'scene.json').write_text(json.dumps(scene, ensure_ascii=False), encoding='utf-8')
    glb = OUT/'V3-yerlesim-onizlemesi.glb'
    step = OUT/'V3-yerlesim-onizlemesi-URETIM-DEGIL.step'
    if not export_gltf(assembly, str(glb), binary=True, linear_deflection=.12, angular_deflection=.25):
        raise ValueError('GLB export failed')
    if not export_step(assembly, str(step)):
        raise ValueError('STEP export failed')
    bb = assembly.bounding_box()
    report = {'original_source_recovered': False, 'manufacturing_model': False,
              'reference_shape_validity_checked': True, 'parts': len(PARTS),
              'scene_size_mm': [bb.size.X, bb.size.Y, bb.size.Z],
              'limitations': ['Support, corner radii, grille and fan blade geometry illustrative',
                              'No full-source assembly, DFM, thermal or physical validation'],
              'glb_bytes': glb.stat().st_size, 'step_bytes': step.stat().st_size}
    (OUT/'preview-status.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    template = (ROOT/'src/viewer_template.html').read_text(encoding='utf-8')
    template = template.replace('__SCENE_DATA__', json.dumps(scene, ensure_ascii=False).replace('</', '<\\/'))
    template = template.replace('__GLB_DATA__', base64.b64encode(glb.read_bytes()).decode())
    (OUT/'V3-3B-onizleme.html').write_text(template, encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
