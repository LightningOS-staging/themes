#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 LightningOS
# SPDX-License-Identifier: Apache-2.0
"""Writes the signal and Wi-Fi drawables from glyphs.py.

gen.py themes            the store themes under themes/
gen.py rom <extras dir>  the overlays built into the ROM
gen.py default <res dir> the Pulse drawables that replace the stock ones
"""
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import glyphs as g

ROOT = pathlib.Path(__file__).resolve().parents[2]
BUILT_IN = ('Sweep', 'Beads', 'Ground', 'Bolt')
# drawn Wi-Fi steps 0..3 and the 0..5 bar counts, as levels of a glyph
WIFI_LEVELS = (0, 1, 3, 4)
BARS = {4: (0, 1, 2, 3, 4), 5: (0, 1, 2, 2, 3, 4)}
HEADER = ('<?xml version="1.0" encoding="utf-8"?>\n<!--\n'
          '     SPDX-FileCopyrightText: 2026 LightningOS\n'
          '     SPDX-License-Identifier: Apache-2.0\n-->\n')


def num(value):
    return g.f(float(value))


def ellipse(cx, cy, rx, ry):
    return (f'M{num(cx - rx)} {num(cy)}a{num(rx)} {num(ry)} 0 1 0 {num(rx * 2)} 0'
            f'a{num(rx)} {num(ry)} 0 1 0 {num(-rx * 2)} 0Z')


def shape(e):
    a = lambda name: float(e.get(name, 0))
    if e.tag == 'path':
        return e.get('d')
    if e.tag == 'circle':
        return ellipse(a('cx'), a('cy'), a('r'), a('r'))
    if e.tag == 'ellipse':
        return ellipse(a('cx'), a('cy'), a('rx'), a('ry'))
    if e.tag == 'rect':
        x, y, w, h, r = a('x'), a('y'), a('width'), a('height'), a('rx')
        if not r:
            return f'M{num(x)} {num(y)}h{num(w)}v{num(h)}h{num(-w)}Z'
        arc = lambda dx, dy: f'a{num(r)} {num(r)} 0 0 1 {num(dx)} {num(dy)}'
        return (f'M{num(x + r)} {num(y)}h{num(w - 2 * r)}{arc(r, r)}v{num(h - 2 * r)}'
                f'{arc(-r, r)}h{num(2 * r - w)}{arc(-r, -r)}v{num(2 * r - h)}{arc(r, -r)}Z')
    raise ValueError(e.tag)


def convert(e, clips, alpha, color, indent):
    pad = '    ' * indent
    if e.tag == 'clipPath':
        return ''
    if e.tag != 'g' and e.get('transform'):
        inner = ET.Element(e.tag, {k: v for k, v in e.attrib.items() if k != 'transform'})
        e = ET.Element('g', transform=e.get('transform'))
        e.append(inner)
    if e.tag == 'g':
        alpha *= float(e.get('opacity', 1))
        attrs, clip = '', None
        if e.get('transform'):
            angle, x, y = re.fullmatch(r'rotate\((\S+) (\S+) (\S+)\)', e.get('transform')).groups()
            attrs = f' android:rotation="{angle}" android:pivotX="{x}" android:pivotY="{y}"'
        if e.get('clip-path'):
            clip = clips[e.get('clip-path')[5:-1]]
        body = ''.join(convert(c, clips, alpha, color, indent + 1) for c in e)
        if not attrs and not clip:
            return ''.join(convert(c, clips, alpha, color, indent) for c in e)
        if clip:
            body = f'{pad}    <clip-path android:pathData="{clip}" />\n' + body
        return f'{pad}<group{attrs}>\n{body}{pad}</group>\n'
    attrs = [('pathData', shape(e))]
    stroke = e.get('stroke')
    if e.get('fill') != 'none':
        attrs.append(('fillColor', color))
        if alpha < 1:
            attrs.append(('fillAlpha', num(alpha)))
    if stroke and float(e.get('stroke-width')) > 0:
        attrs += [('strokeColor', color), ('strokeWidth', e.get('stroke-width')),
                  ('strokeLineCap', e.get('stroke-linecap', 'butt')),
                  ('strokeLineJoin', e.get('stroke-linejoin', 'miter'))]
        if alpha < 1:
            attrs.append(('strokeAlpha', num(alpha)))
    elif len(attrs) == 1:
        return ''
    inner = ''.join(f'\n{pad}    android:{k}="{v}"' for k, v in attrs)
    return f'{pad}<path{inner} />\n'


def vector(body, badge=None, color='#FFFFFFFF'):
    root = ET.fromstring(f'<svg>{body}</svg>')
    clips = {c.get('id'): ''.join(shape(s) for s in c) for c in root.iter('clipPath')}
    out = ''.join(convert(c, clips, 1.0, color, 1) for c in root)
    if badge:
        x, y = badge
        r = 3.4
        hole = (f'M0 0H18V14H0ZM{num(x - r)} {num(y)}a{r} {r} 0 1 0 {num(2 * r)} 0'
                f'a{r} {r} 0 1 0 {num(-2 * r)} 0Z')
        # the outline runs clockwise, so the circle has to run the other way
        cross = (f'M{num(x - 1.7)} {num(y - 1.7)}l3.4 3.4M{num(x + 1.7)} {num(y - 1.7)}l-3.4 3.4')
        out = (f'    <group>\n        <clip-path android:pathData="{hole}" />\n{out}    </group>\n'
               f'    <path\n        android:pathData="{cross}"\n'
               f'        android:strokeColor="{color}"\n        android:strokeWidth="1.4"\n'
               '        android:strokeLineCap="round" />\n')
    return (HEADER + '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="17dp"\n    android:height="13.22dp"\n'
            '    android:viewportWidth="18"\n    android:viewportHeight="14">\n'
            f'{out}</vector>\n')


def write_signal(folder, fn, color='#FFFFFFFF'):
    folder.mkdir(parents=True, exist_ok=True)
    for bars, levels in BARS.items():
        for level, step in enumerate(levels):
            stem = f'ic_mobile_{level}_{bars}_bar'
            (folder / f'{stem}.xml').write_text(vector(fn(step), color=color))
            (folder / f'{stem}_error.xml').write_text(vector(fn(step), (3, 3.6), color))


def write_wifi(folder, fn, color='#FFFFFFFF'):
    folder.mkdir(parents=True, exist_ok=True)
    for level, step in enumerate(WIFI_LEVELS):
        (folder / f'ic_wifi_{level}.xml').write_text(vector(fn(step), color=color))
        (folder / f'ic_wifi_{level}_error.xml').write_text(vector(fn(step), (14.6, 10.4), color))


def slug(name):
    return re.sub(r'[^a-z0-9]', '', name.lower())


def catalog():
    """(signal themes, Wi-Fi themes, status themes) offered by the store."""
    signal = {slug(n): (n, d, fn) for n, d, fn in g.SIG}
    wifi = {slug(n): (n, d, fn) for n, d, fn in g.WIF}
    status = {}
    for n, d, s, w in g.PAIRS:
        if n == 'Pulse' or n in BUILT_IN:
            continue
        reused = next((x for x in g.SIG if x[2] is s), None)
        if reused:
            pair = [slug(reused[0]), slug(next(x for x in g.WIF if x[2] is w)[0])]
        else:
            signal[slug(n)] = (n, d, s)
            wifi[slug(n)] = (n, d, w)
            pair = [slug(n), slug(n)]
        status[slug(n)] = (n, d, ['signal' + pair[0], 'wifi' + pair[1]])
    return signal, wifi, status


def picture(glyphs):
    """A 360x360 card with the glyphs side by side."""
    size = 11 if len(glyphs) == 1 else 7.5
    parts = []
    for i, body in enumerate(glyphs):
        x = 180 - len(glyphs) * size * 9 + i * size * 18 + (i - (len(glyphs) - 1) / 2) * 12
        parts.append(f'<g transform="translate({x} {180 - size * 7}) scale({size})">{body}</g>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="360" height="360">'
            '<rect width="360" height="360" fill="#cbe6ff"/>'
            f'<g fill="#004a75" color="#004a75">{"".join(parts)}</g></svg>')


def save_picture(path, glyphs):
    from PIL import Image
    png = path.with_suffix('.png')
    subprocess.run(['rsvg-convert', '-o', png], input=picture(glyphs).encode(), check=True)
    Image.open(png).convert('RGB').save(path, quality=90)
    png.unlink()


def themes():
    signal, wifi, status = catalog()
    for path in (ROOT / 'themes').iterdir():
        meta = json.loads((path / 'theme.json').read_text())
        if meta['type'] in ('signal', 'wifi', 'status'):
            shutil.rmtree(path)

    def theme(kind, key, name, summary, glyphs, **extra):
        folder = ROOT / 'themes' / (kind + key)
        folder.mkdir()
        meta = dict(type=kind, name=name, summary=summary, version=1, **extra)
        (folder / 'theme.json').write_text(json.dumps(meta, indent=4) + '\n')
        save_picture(folder / 'preview.jpg', glyphs)
        return folder / 'systemui' / 'res' / 'drawable'

    for key, (name, summary, fn) in signal.items():
        write_signal(theme('signal', key, name, summary, [fn(3)]), fn)
    for key, (name, summary, fn) in wifi.items():
        write_wifi(theme('wifi', key, name, summary, [fn(4)]), fn)
    for key, (name, summary, items) in status.items():
        theme('status', key, name, summary,
              [wifi[items[1][4:]][2](4), signal[items[0][6:]][2](3)], items=items)
    print(f'{len(signal)} signal, {len(wifi)} Wi-Fi, {len(status)} status themes')


BP = '''//
// SPDX-FileCopyrightText: 2026 LightningOS
// SPDX-License-Identifier: Apache-2.0
//

runtime_resource_overlay {{
    name: "{module}",
    product_specific: true,
    sdk_version: "current",
    theme: "{module}",
}}
'''
MANIFEST = HEADER + '''<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.lightning.theme.{kind}.{key}"
    android:versionCode="1"
    android:versionName="1.0">

    <overlay android:targetPackage="com.android.systemui" android:category="android.theme.customization.{kind}_icon" android:priority="1"/>

    <application android:label="{name}" android:hasCode="false"/>
</manifest>
'''


def rom(extras):
    pairs = {n: (s, w) for n, _, s, w in g.PAIRS}
    for name in BUILT_IN:
        for kind, write, fn in zip(('signal', 'wifi'), (write_signal, write_wifi), pairs[name]):
            module = f'Lightning{kind.title()}{name}Overlay'
            folder = extras / 'themes' / 'icons' / kind / module
            write(folder / 'res' / 'drawable', fn)
            (folder / 'Android.bp').write_text(BP.format(module=module))
            (folder / 'AndroidManifest.xml').write_text(
                MANIFEST.format(kind=kind, key=slug(name), name=name))


def default(res):
    write_signal(res / 'drawable', g.PULSE_S, '#FF000000')
    write_wifi(res / 'drawable', g.PULSE_W, '#FF000000')


if __name__ == '__main__':
    if sys.argv[1] == 'themes':
        themes()
    else:
        {'rom': rom, 'default': default}[sys.argv[1]](pathlib.Path(sys.argv[2]))
