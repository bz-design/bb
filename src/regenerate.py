"""Restore V3 geometry from user-supplied native sources. Units: millimetres.

Only --check-inputs runs without CAD dependencies. Missing native geometry is
never replaced by a synthetic head or a successful-looking placeholder STL.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import shutil
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / 'data/originals'
OUT = ROOT / 'models'
NS = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
CORE = NS['m']
PROD = '{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(path):
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise ValueError(f'Kaynak bulunamadı: {path}')
    SOURCES.mkdir(parents=True, exist_ok=True)
    target = SOURCES / path.name
    if target.exists() and digest(target) != digest(path):
        target = SOURCES / f'{path.stem}-{digest(path)[:8]}{path.suffix}'
    if path != target.resolve():
        shutil.copy2(path, target)
    return target


def discover(args):
    files = list(SOURCES.rglob('*')) if SOURCES.exists() else []
    def find(kind):
        explicit = getattr(args, kind)
        if explicit:
            return stage(explicit)
        for p in sorted(files):
            name = p.name.lower().replace('+', ' ').replace('_', ' ')
            if kind == 'main' and p.suffix.lower() == '.3mf' and 'fume' in name and 'lts' in name:
                return p
            if kind == 'base' and p.suffix.lower() == '.3mf' and '12v' in name and 'base' in name:
                return p
            if kind == 'feet' and p.suffix.lower() == '.stl' and 'tpu' in name and 'feet' in name:
                return p
        return None
    found = {key: find(key) for key in ['main', 'base', 'feet']}
    return found


def read_3mf(path):
    """Read native Bambu component meshes and their print transforms."""
    with zipfile.ZipFile(path) as archive:
        trees = {}
        def tree(name):
            name = name.lstrip('/')
            if name not in trees:
                trees[name] = ET.fromstring(archive.read(name))
            return trees[name]
        def transform(v, text):
            if not text:
                return v.copy()
            a = np.asarray([float(x) for x in text.split()]).reshape(4, 3)
            return v @ a[:3] + a[3]
        def geometry(name, ident):
            obj = next(o for o in tree(name).findall('m:resources/m:object', NS) if o.get('id') == ident)
            mesh = obj.find('m:mesh', NS)
            if mesh is not None:
                v = np.asarray([[float(p.get(k)) for k in 'xyz'] for p in mesh.find('m:vertices', NS)])
                f = np.asarray([[int(p.get(k)) for k in ['v1', 'v2', 'v3']] for p in mesh.find('m:triangles', NS)])
                return v, f
            vv, ff, offset = [], [], 0
            for part in obj.find('m:components', NS):
                v, f = geometry(part.get(PROD + 'path', name), part.get('objectid'))
                vv.append(transform(v, part.get('transform')))
                ff.append(f + offset)
                offset += len(v)
            return np.concatenate(vv), np.concatenate(ff)
        root = tree('3D/3dmodel.model')
        if root.get('unit', 'millimeter') != 'millimeter':
            raise ValueError('Bu üretim kodu mm birimindeki kaynak modeli bekliyor.')
        names = {}
        if 'Metadata/model_settings.config' in archive.namelist():
            settings = ET.fromstring(archive.read('Metadata/model_settings.config'))
            for obj in settings.findall('object'):
                names[obj.get('id')] = next((a.get('value') for a in obj.findall('metadata') if a.get('key') == 'name'), obj.get('id'))
        parts = []
        for item in root.findall('m:build/m:item', NS):
            ident = item.get('objectid')
            v, f = geometry('3D/3dmodel.model', ident)
            parts.append({'id': ident, 'name': names.get(ident, ident), 'v': v, 'f': f,
                          'print_v': transform(v, item.get('transform'))})
        return parts


def select(parts, words, fallback_id):
    for part in parts:
        name = re.sub(r'[^a-z0-9]+', ' ', part['name'].lower())
        if all(word in name for word in words):
            return part
    match = next((part for part in parts if part['id'] == fallback_id), None)
    if match is None:
        raise ValueError(f'Beklenen kaynak parça yok: {words}')
    return match


def mesh(v, f):
    body = m.Manifold(m.Mesh64(np.ascontiguousarray(v, dtype=np.float64), np.ascontiguousarray(f, dtype=np.uint64)))
    if body.status() != m.Error.NoError:
        raise ValueError(f'Kaynak ağ içe aktarılamadı: {body.status()}')
    return body


def arrays(body):
    a = body.to_mesh64()
    return np.asarray(a.vert_properties)[:, :3].copy(), np.asarray(a.tri_verts).copy()


def box(size, center):
    return m.Manifold.cube(size, center=True).translate(center)


def cyl(d, height, center, axis='z'):
    a = m.Manifold.cylinder(height, d / 2, circular_segments=72, center=True)
    return (a.rotate((90, 0, 0)) if axis == 'y' else a).translate(center)


def rounded_rect(w, h, r):
    return m.CrossSection.square((w-2*r, h-2*r), center=True).offset(r, circular_segments=96)


def topology(v, f):
    unique, idx = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    ff = idx[f]
    edges = np.sort(np.concatenate([ff[:, [0, 1]], ff[:, [1, 2]], ff[:, [2, 0]]]), axis=1)
    _, counts = np.unique(edges, axis=0, return_counts=True)
    tri = v[f]
    area = np.linalg.norm(np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]), axis=1)
    return {'size_mm': np.ptp(v, axis=0).round(5).tolist(), 'triangles': len(f),
            'boundary_edges': int((counts == 1).sum()), 'nonmanifold_edges': int((counts > 2).sum()),
            'degenerate_triangles': int((area < 1e-8).sum())}


def write_stl(path, v, f):
    tri = v[f].astype('<f4')
    normals = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
    norms = np.linalg.norm(normals, axis=1)
    normals /= np.where(norms > 0, norms, 1)[:, None]
    dt = np.dtype([('normal', '<f4', (3,)), ('vertices', '<f4', (3, 3)), ('attr', '<u2')])
    a = np.zeros(len(f), dtype=dt)
    a['normal'], a['vertices'] = normals, tri
    path.write_bytes(b'V3 internal adhesive LED remix; units mm'.ljust(80, b' ') + struct.pack('<I', len(f)) + a.tobytes())


def read_stl(path):
    raw = path.read_bytes()
    count = struct.unpack_from('<I', raw, 80)[0] if len(raw) >= 84 else 0
    if len(raw) == 84 + count*50:
        dt = np.dtype([('normal', '<f4', (3,)), ('vertices', '<f4', (3, 3)), ('attr', '<u2')])
        tri = np.frombuffer(raw, dt, count=count, offset=84)['vertices'].astype(float)
    else:
        numbers = re.findall(rb'\bvertex\s+([-+\d.eE]+)\s+([-+\d.eE]+)\s+([-+\d.eE]+)', raw)
        tri = np.asarray(numbers, dtype=float).reshape(-1, 3, 3)
    v, idx = np.unique(tri.reshape(-1, 3), axis=0, return_inverse=True)
    return v, idx.reshape(-1, 3)


def export_body(name, body, rotate=(0, 0, 0)):
    body = body.simplify(.0001)
    if len(body.decompose()) != 1:
        raise ValueError(f'{name}: birbirinden ayrık baskı gövdeleri var.')
    v, f = arrays(body.rotate(rotate))
    v -= v.min(0)
    vv, idx = np.unique(np.round(v, 5), axis=0, return_inverse=True)
    v, f = arrays(mesh(vv, idx[f]).simplify(.0001))
    return export_direct(name, v, f)


def export_direct(name, v, f):
    v = v-v.min(0)
    path = OUT/'STL'/name
    write_stl(path, v, f)
    vv, ff = read_stl(path)
    result = topology(vv, ff)
    if any(result[k] for k in ['boundary_edges', 'nonmanifold_edges', 'degenerate_triangles']):
        raise ValueError(f'{name}: STL ağ doğrulaması başarısız: {result}')
    return result


def build_base(base_part, bottom_part, p):
    original = mesh(base_part['v'], base_part['f'])
    if not np.allclose(np.ptp(base_part['v'], axis=0), [86, 58, 22], atol=.01):
        raise ValueError('Kaynak 12 V tabanın ölçüsü beklenen 86 × 58 × 22 mm değil.')
    extra = p['base_extension_mm']
    shell = (original.trim_by_plane((0, 0, -1), -6) +
             original.slice(6).extrude(extra).translate((0, 0, 6)) +
             original.trim_by_plane((0, 0, 1), 6).translate((0, 0, extra)))
    shift = 13.4 + extra
    shell = shell.rotate((180, 0, 0)).translate((0, 0, shift))
    shell += box((14, 1.6, 14), (0, -28.2, shift-.3))
    shell -= cyl(p['dc_panel_hole_mm'], 7, (0, -28.2, p['dc_panel_center_z_mm']), 'y')
    wx, hz = p['switch_opening_x_z_mm']
    shell -= box((wx, 8, hz), (0, 28, p['switch_center_z_mm']))
    for x in [-36.1, 36.1]:
        shell += cyl(7.2, 43.4, (x, 0, 24.3))
        shell += box((3.6, 5, 41.2), (41 if x > 0 else -41, 0, 25.4))
        shell -= cyl(2.6, 43.6, (x, 0, 24.3))
    for x in [-43, 43]:
        for y in [-6, -3, 0, 3, 6]:
            shell -= box((7, 1.8, 9), (x, y, 13.5))
    v = bottom_part['v'][:, [1, 0, 2]] * np.array([-1, -1, -1])
    v[:, 2] += 7.4 + extra
    cover = mesh(v, bottom_part['f']).trim_by_plane((0, 0, 1), 11+extra)
    cover = cover.rotate((180, 0, 0)).translate((0, 0, shift))
    ring = (rounded_rect(82, 54, 18.2)-rounded_rect(79.2, 51.2, 16.8)).extrude(2.1).translate((0, 0, 2.3))
    for x in [-36.1, 36.1]:
        ring -= cyl(8.6, 5, (x, 0, 3.5))
    cover += ring
    large = box((58, 36, 1.2), (0, -8, 5))
    large += box((58, 36, 2), (0, -8, 6.6))-box((54.8, 32.8, 3), (0, -8, 6.8))
    for x in [-23.8, 23.8]:
        for y in [-20, 4]:
            cover += cyl(5.4, 2.3, (x, y, 3.45))
    for x in [-13, 13]:
        for y in [-25, 9]:
            large -= box((4.2, 1.5, 5), (x, y, 6))
    cover += large
    small = box((21, 15, 1.2), (0, 19, 5))
    small += box((21, 15, 2.2), (0, 19, 6.7))-box((17.8, 11.8, 3), (0, 19, 6.9))
    for x in [-5, 5]:
        cover += cyl(5.4, 2.3, (x, 19, 3.45))
    for x in [-8, 8]:
        for y in [14, 24]:
            small -= box((4.2, 4.2, 3), (x, y, 7.1))
    for y in [12.3, 25.7]:
        small -= box((3.4, 1.2, 5), (0, y, 6))
    cover += small
    for x in [-32, 32]:
        for y in [-16, 16]:
            cover += box((6, 5, 4.4), (x, y, 4.4))-box((3, 5.4, 1.5), (x, y, 4.7))
    envs = {key: box(p[key+'_reserved_xyz_mm'], p[key+'_reserved_center_xyz_mm']) for key in ['switch', 'jack']}
    envs['power_board'] = box(p['power_board_reserved_xyz_mm'], p['power_board_center_xyz_mm'])
    envs['mini360'] = box(p['mini360_size_mm'], p['mini360_center_xyz_mm'])
    overlaps = {}
    def check(label, a, b):
        value = float((a ^ b).volume())
        overlaps[label] = value
        if abs(value) >= .002:
            raise ValueError(f'Nominal çakışma: {label}: {value} mm³')
    check('base_cover', shell, cover)
    for name, body in envs.items():
        check(name+'_base', body, shell);check(name+'_cover', body, cover)
    for i, (name, body) in enumerate(envs.items()):
        for other, another in list(envs.items())[i+1:]:
            check(name+'_'+other, body, another)
    return shell, cover, overlaps


def filter_template(tray, p):
    def inner(z):
        candidates = []
        for poly in tray.slice(float(z)).to_polygons():
            a = np.asarray(poly)
            area = .5*np.sum(a[:, 0]*np.roll(a[:, 1], -1)-a[:, 1]*np.roll(a[:, 0], -1))
            if area < -1000:
                candidates.append((-area, a[::-1].copy()))
        if not candidates:
            raise ValueError('Filtre çekmecesinde beklenen iç kontur bulunamadı.')
        return m.CrossSection([max(candidates, key=lambda pair: pair[0])[1]])
    outline = inner(4.2)
    for z in np.linspace(4.2, 9.2, 26):
        outline = outline ^ inner(z)
    outline = outline.offset(-p['filter_clearance_each_side_mm'], circular_segments=72)
    media = outline.extrude(p['filter_thickness_mm']).translate((0, 0, 4.2))
    if abs((media ^ tray).volume()) >= .002:
        raise ValueError('Filtre kalınlık zarfı kaynak çekmeceyle çakışıyor.')
    template = outline.extrude(1.2)
    bb = template.bounding_box()
    return template-cyl(12, 4, ((bb[0]+bb[3])/2, (bb[1]+bb[4])/2, .6))


def layout(filename, items):
    ET.register_namespace('', CORE)
    model = ET.Element(f'{{{CORE}}}model', {'unit': 'millimeter'})
    ET.SubElement(model, f'{{{CORE}}}metadata', {'name': 'Description'}).text = 'V3 geometry only; original hood; LEDs glued inside. No print profile or G-code.'
    resources = ET.SubElement(model, f'{{{CORE}}}resources'); build = ET.SubElement(model, f'{{{CORE}}}build')
    bounds = []
    for ident, (name, x, y) in enumerate(items, 1):
        v, f = read_stl(OUT/'STL'/name)
        obj = ET.SubElement(resources, f'{{{CORE}}}object', {'id': str(ident), 'name': name, 'type': 'model'})
        geometry = ET.SubElement(obj, f'{{{CORE}}}mesh')
        vertices = ET.SubElement(geometry, f'{{{CORE}}}vertices'); faces = ET.SubElement(geometry, f'{{{CORE}}}triangles')
        for point in v:
            ET.SubElement(vertices, f'{{{CORE}}}vertex', {k: format(float(a), '.9g') for k, a in zip('xyz', point)})
        for face in f:
            ET.SubElement(faces, f'{{{CORE}}}triangle', {f'v{i+1}': str(int(a)) for i, a in enumerate(face)})
        ET.SubElement(build, f'{{{CORE}}}item', {'objectid': str(ident), 'transform': f'1 0 0 0 1 0 0 0 1 {x} {y} 0'})
        lo = np.asarray([x, y]);hi = lo+np.ptp(v, axis=0)[:2]
        if max(hi) >= 256: raise ValueError('Yerleşim 256 mm tablaya sığmıyor.')
        bounds.append((lo, hi))
    for i, (lo, hi) in enumerate(bounds):
        for blo, bhi in bounds[i+1:]:
            if not (np.any(hi < blo) or np.any(bhi < lo)): raise ValueError('Tabla yerleşiminde parçalar çakışıyor.')
    types = b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
    rels = b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
    with zipfile.ZipFile(OUT/filename, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', types);z.writestr('_rels/.rels', rels)
        z.writestr('3D/3dmodel.model', ET.tostring(model, encoding='utf-8', xml_declaration=True))
    with zipfile.ZipFile(OUT/filename) as z:
        if z.testzip() is not None: raise ValueError('3MF arşiv doğrulaması başarısız.')


def build(found):
    global np, m
    try:
        import numpy as np
        import manifold3d as m
    except ImportError as error:
        raise ValueError('Önce python -m pip install -r requirements.txt çalıştırılmalı.') from error
    p = json.loads((ROOT/'config/parameters.json').read_text())
    parts = read_3mf(found['main']); base_parts = read_3mf(found['base'])
    head = select(parts, ['head', 'main'], '4'); front = select(parts, ['head', 'front'], '8')
    tray = select(parts, ['filter', 'tray'], '2'); leg = select(parts, ['leg'], '12')
    bottom = select(parts, ['base', 'bottom'], '10')
    shell, cover, overlaps = build_base(base_parts[0], bottom, p)
    OUT.mkdir(exist_ok=True);(OUT/'STL').mkdir(exist_ok=True)
    report = {'parts': {}, 'base_nominal_overlaps_mm3': overlaps, 'parameters': p,
              'physical_tests_performed': False,
              'limitations': ['Reconstructed source code; old lost ZIP not available for byte comparison',
                              'Purchased component dimensions remain assumptions',
                              'Rear filter zone is an exclusion envelope, not a verified complete assembly']}
    report['parts']['01-base-dual-rocker-v3.stl'] = export_body('01-base-dual-rocker-v3.stl', shell, (180, 0, 0))
    report['parts']['02-bottom-electronics-v3.stl'] = export_body('02-bottom-electronics-v3.stl', cover)
    fv = front['print_v']-front['print_v'].min(0)
    if not np.allclose(np.ptp(fv, axis=0), [95, 95, 23], atol=.01):
        raise ValueError('Ön çerçevenin ölçüsü beklenen 95 × 95 × 23 mm değil.')
    report['parts']['03-head-front-original-v3.stl'] = export_direct('03-head-front-original-v3.stl', fv, front['f'])
    front_body = mesh(fv-np.array([47.5, 47.5, 0]), front['f'])
    led_checks = {}
    h = p['led_total_height_assumed_mm'];y = p['led_back_y_mm']+h/2
    for x in p['led_centers_x_mm']:
        env = box((24, h, 11), (x, y, p['led_center_depth_mm']))
        for name, other in [('hood', front_body), ('rear_filter_zone', box((95, 95, 50), (0, 0, -15.2))),
                            ('fan_aperture', box((81.8, 81.8, 80), (0, 0, 10)))]:
            value = float((env ^ other).volume());led_checks[f'{x}_{name}'] = value
            if abs(value) >= .002: raise ValueError(f'İç LED yerleşimi çakışıyor: {x}, {name}')
    report['LED_nominal_overlaps_mm3'] = led_checks
    tv = tray['print_v']-tray['print_v'].min(0);tray_body = mesh(tv, tray['f'])
    report['parts']['04-filter-cutting-template.stl'] = export_body('04-filter-cutting-template.stl', filter_template(tray_body, p))
    coupon = box((123, 32, 1.6), (0, 0, .8))
    for x, w, d in [(-42, 29, 22), (0, 29.2, 22.2), (42, 29.4, 22.4)]: coupon -= box((w, d, 5), (x, 0, .8))
    report['parts']['05-switch-fit-coupon.stl'] = export_body('05-switch-fit-coupon.stl', coupon)
    hv = head['print_v']-head['print_v'].min(0)
    report['parts']['06-head-main-cleaned.stl'] = export_body('06-head-main-cleaned.stl', mesh(hv, head['f']))
    report['parts']['07-filter-tray-source.stl'] = export_direct('07-filter-tray-source.stl', tv, tray['f'])
    report['parts']['08-leg-source.stl'] = export_direct('08-leg-source.stl', leg['print_v'], leg['f'])
    if found['feet']:
        v, f = read_stl(found['feet'])
        report['parts']['09-feet-TPU-source.stl'] = export_direct('09-feet-TPU-source.stl', v, f)
    layout('01-Head-geometry-layout.3mf', [('06-head-main-cleaned.stl', 8, 8), ('03-head-front-original-v3.stl', 116, 8), ('07-filter-tray-source.stl', 8, 122), ('08-leg-source.stl', 116, 128)])
    layout('02-Base-and-gauges-geometry-layout.3mf', [('01-base-dual-rocker-v3.stl', 8, 8), ('02-bottom-electronics-v3.stl', 108, 8), ('04-filter-cutting-template.stl', 8, 85), ('05-switch-fit-coupon.stl', 8, 182)])
    report['sources'] = {k: {'file': str(v.relative_to(ROOT)), 'sha256': digest(v)} for k, v in found.items() if v}
    (OUT/'validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    (OUT/'README.md').write_text('# V3 model çıktıları\n\nİki LED üst dudağın içine yapıştırılır. Dış LED taşıyıcısı yok.\n\n3MF dosyaları yalnız geometri yerleşimidir; dilimleyici profili veya G-code değildir.\nFiziksel montaj, elektrik, ısınma ve filtrasyon denenmedi.\nTam ölçüler ve varsayımlar: ../config/parameters.json ve ../docs/V3-kararlari.md.\n', encoding='utf-8')
    with zipfile.ZipFile(OUT/'LTS-Duman-Emici-V3-Ic-LED-Yeniden-Uretim.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(OUT.rglob('*')):
            if path.is_file() and path.suffix != '.zip': archive.write(path, path.relative_to(OUT))
    status = {'state': 'generated_from_native_sources', 'original_v3_archive_restored': False,
              'cad_models_available': True, 'geometry_verified_in_current_workspace': True,
              'physical_tests_performed': False, 'parts': len(report['parts'])}
    (ROOT/'PROJECT_STATUS.json').write_text(json.dumps(status, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    readme = ROOT/'README.md';text = readme.read_text(encoding='utf-8')
    text = re.sub(r'<!-- MODEL_STATUS -->.*?<!-- /MODEL_STATUS -->',
                  f'<!-- MODEL_STATUS -->\n**Durum: kaynaklardan yeniden üretildi.** {len(report["parts"])} STL ve iki 3MF `models/` içinde.\nSayısal doğrulamalar `models/validation.json` dosyasında; fiziksel test yapılmadı.\nEski kayıp ZIP geri yüklenmedi; yeni kaynaklardan üretim yapıldı.\n<!-- /MODEL_STATUS -->', text, flags=re.S)
    readme.write_text(text, encoding='utf-8')
    print(json.dumps(status, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-inputs', action='store_true')
    parser.add_argument('--build', action='store_true')
    for key in ['main', 'base', 'feet']: parser.add_argument('--'+key)
    args = parser.parse_args()
    try:
        found = discover(args)
        missing = [key for key in ['main', 'base'] if not found[key]]
        status = {'ready': not missing, 'missing_required': missing,
                  'optional_feet_available': bool(found['feet']),
                  'sources': {k: str(v.relative_to(ROOT)) for k, v in found.items() if v}}
        print(json.dumps(status, ensure_ascii=False, indent=2))
        if missing:
            print('Ana LTS Fume Extractor.3mf ve 12v Base.3mf kaynakları gerekli; CAD çıktısı üretilmedi.', file=sys.stderr)
            return 2
        if args.build: build(found)
        return 0
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
        print(f'Üretim durdu: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
