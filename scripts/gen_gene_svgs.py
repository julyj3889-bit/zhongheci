# -*- coding: utf-8 -*-
import os, math

OUT = r"C:\Users\Administrator\WorkBuddy\陶艺\public\assets\img\genes"
os.makedirs(OUT, exist_ok=True)

INK = "#4a4a4a"
CX, CY = 120.0, 120.0

def svg(inner):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" role="img" aria-label="reconstruction">'
            '<rect x="4" y="4" width="232" height="232" rx="12" fill="#fbfaf6" stroke="#c9b78a" stroke-width="2"/>'
            + inner + '</svg>')

def circle(r, sw):
    return '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="%g"/>' % (CX, CY, r, INK, sw)

def frame():
    return circle(106, 2.6) + circle(98, 1.1)

def ring_path(r, n, bulge, sw=1.6):
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n - math.pi/2
        pts.append((CX + r*math.cos(a), CY + r*math.sin(a)))
    d = 'M %.1f %.1f ' % pts[0]
    for i in range(n):
        p1 = pts[(i+1) % n]
        am = 2*math.pi*(i+0.5)/n - math.pi/2
        c = (CX + (r+bulge)*math.cos(am), CY + (r+bulge)*math.sin(am))
        d += 'Q %.1f %.1f %.1f %.1f ' % (c[0], c[1], p1[0], p1[1])
    return '<path d="%sZ" fill="none" stroke="%s" stroke-width="%g"/>' % (d, INK, sw)

def leaf_ring(r, n, rx, ry, sw=1.4):
    s = ''
    for i in range(n):
        a = 360.0*i/n
        x = CX + r*math.cos(math.radians(a))
        y = CY + r*math.sin(math.radians(a))
        s += ('<ellipse cx="%.1f" cy="%.1f" rx="%g" ry="%g" transform="rotate(%.1f %.1f %.1f)" fill="none" stroke="%s" stroke-width="%g"/>'
              % (x, y, rx, ry, a+90, x, y, INK, sw))
    return s

def dot_ring(r, n, rad=1.7):
    s = ''
    for i in range(n):
        a = 2*math.pi*i/n
        s += '<circle cx="%.1f" cy="%.1f" r="%g" fill="%s"/>' % (CX+r*math.cos(a), CY+r*math.sin(a), rad, INK)
    return s

def petal_at(cx, cy, ang, dist, rx, ry, sw=1.5):
    a = math.radians(ang)
    x = cx + dist*math.cos(a)
    y = cy + dist*math.sin(a)
    return ('<ellipse cx="%.1f" cy="%.1f" rx="%g" ry="%g" transform="rotate(%.1f %.1f %.1f)" fill="none" stroke="%s" stroke-width="%g"/>'
            % (x, y, rx, ry, ang, x, y, INK, sw))

def bloom(layers, cx=CX, cy=CY, core=9):
    s = ['<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="1.6"/>' % (cx, cy, core, INK)]
    for idx, (n, dist, rx, ry) in enumerate(layers):
        off = 180.0/n if idx % 2 else 0
        for i in range(n):
            s.append(petal_at(cx, cy, off + i*360.0/n, dist, rx, ry))
    return ''.join(s)

def lotus_bloom(cx, cy, scale=1.0):
    s = ['<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="1.5"/>' % (cx, cy, 5*scale, INK)]
    for a in [-90, -55, -20, 20, 55, 90, 180]:
        s.append(petal_at(cx, cy, a, 20*scale, 5.5*scale, 13*scale))
    return ''.join(s)

def clipped(inner):
    return ('<defs><clipPath id="c"><circle cx="%g" cy="%g" r="97"/></clipPath></defs>'
            '<g clip-path="url(#c)">%s</g>' % (CX, CY, inner))

def fish():
    return ('<ellipse cx="118" cy="122" rx="38" ry="18" fill="none" stroke="%s" stroke-width="2"/>' % INK
        + '<path d="M156 122 l 24 -14 l 0 28 Z" fill="none" stroke="%s" stroke-width="1.8"/>' % INK
        + '<path d="M84 122 q -8 -12 -22 -10 q 6 10 4 20 q 12 2 18 0" fill="none" stroke="%s" stroke-width="1.8"/>' % INK
        + '<circle cx="98" cy="117" r="2.6" fill="%s"/>' % INK
        + '<path d="M112 105 q 14 -10 28 -3" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + '<path d="M112 139 q 14 10 28 3" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + ''.join('<path d="M%g 114 q 6 8 0 16" fill="none" stroke="%s" stroke-width="1.1"/>' % (x, INK) for x in range(122, 152, 9)))

def makara():
    return ('<path d="M64 130 C 84 96, 134 94, 156 120 C 170 136, 158 152, 176 155 C 192 158, 200 142, 210 150" fill="none" stroke="%s" stroke-width="2.1"/>' % INK
        + '<path d="M64 130 q -18 -9 -25 4 q 13 3 17 13" fill="none" stroke="%s" stroke-width="1.9"/>' % INK
        + '<path d="M98 106 l 9 -17 l 10 15 Z" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
        + '<circle cx="82" cy="118" r="2.6" fill="%s"/>' % INK
        + '<path d="M156 120 q 14 9 28 3" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + ''.join('<path d="M%g 112 q 5 9 0 18" fill="none" stroke="%s" stroke-width="1.1"/>' % (x, INK) for x in range(118, 148, 9)))

def child():
    return ('<circle cx="120" cy="92" r="16" fill="none" stroke="%s" stroke-width="2"/>' % INK
        + '<path d="M104 110 q 16 20 32 0 q 5 22 -3 36 l -26 0 q -8 -14 -3 -36 Z" fill="none" stroke="%s" stroke-width="1.8"/>' % INK
        + '<path d="M104 118 q -15 5 -18 20" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
        + '<path d="M136 118 q 15 5 18 20" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
        + '<path d="M112 146 l -3 18 M128 146 l 3 18" fill="none" stroke="%s" stroke-width="1.6"/>' % INK)

def bird(sc=1.35):
    cx, cy = 120.0, 118.0
    return ('<ellipse cx="%g" cy="%g" rx="%g" ry="%g" fill="none" stroke="%s" stroke-width="2"/>' % (cx, cy, 26*sc, 15*sc, INK)
        + '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="1.7"/>' % (cx-28*sc, cy-9*sc, 8*sc, INK)
        + '<path d="M%g %g l -15 -3 l 0 9 Z" fill="none" stroke="%s" stroke-width="1.5"/>' % (cx-35*sc, cy-9*sc, INK)
        + '<path d="M%g %g q 22 -20 48 -7" fill="none" stroke="%s" stroke-width="1.6"/>' % (cx, cy-5*sc, INK)
        + '<path d="M%g %g l 20 14 M%g %g l 22 7" fill="none" stroke="%s" stroke-width="1.5"/>' % (cx+24*sc, cy+5*sc, cx+24*sc, cy+5*sc, INK)
        + '<circle cx="%g" cy="%g" r="2.2" fill="%s"/>' % (cx-29*sc, cy-10*sc, INK))

def egret_scene():
    return ('<path d="M52 152 q 34 -12 68 0" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + '<path d="M84 152 C 78 120, 74 102, 86 86" fill="none" stroke="%s" stroke-width="1.7"/>' % INK
        + lotus_bloom(88, 82, 0.9)
        + '<ellipse cx="108" cy="136" rx="20" ry="9" transform="rotate(-12 108 136)" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + '<path d="M148 152 C 144 122, 148 100, 157 86" fill="none" stroke="%s" stroke-width="1.9"/>' % INK
        + '<ellipse cx="159" cy="80" rx="12" ry="9" fill="none" stroke="%s" stroke-width="1.7"/>' % INK
        + '<path d="M150 74 l -14 -14 M150 74 l -16 -10" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + '<circle cx="156" cy="77" r="2" fill="%s"/>' % INK
        + '<line x1="154" y1="89" x2="148" y2="150" stroke="%s" stroke-width="1.7"/>' % INK
        + '<line x1="163" y1="89" x2="169" y2="150" stroke="%s" stroke-width="1.7"/>' % INK)

def branch_child():
    return ('<path d="M46 78 C 96 90, 148 84, 196 92" fill="none" stroke="%s" stroke-width="2.3"/>' % INK
        + '<path d="M70 82 q 8 14 2 24 M168 88 q -6 14 2 22" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + '<circle cx="120" cy="102" r="15" fill="none" stroke="%s" stroke-width="2"/>' % INK
        + '<path d="M106 118 q 14 18 28 0 q 5 20 -3 32 l -22 0 q -8 -12 -3 -32 Z" fill="none" stroke="%s" stroke-width="1.8"/>' % INK
        + '<path d="M106 124 q -16 -8 -20 -26" fill="none" stroke="%s" stroke-width="1.7"/>' % INK
        + '<path d="M134 124 q 16 -8 20 -26" fill="none" stroke="%s" stroke-width="1.7"/>' % INK)

def bundle_lotus():
    return ('<path d="M120 152 C 110 122, 108 92, 120 58" fill="none" stroke="%s" stroke-width="1.9"/>' % INK
        + '<path d="M120 152 C 100 124, 92 98, 96 62" fill="none" stroke="%s" stroke-width="1.9"/>' % INK
        + '<path d="M120 152 C 140 124, 148 98, 144 62" fill="none" stroke="%s" stroke-width="1.9"/>' % INK
        + lotus_bloom(120, 56, 0.95) + lotus_bloom(96, 60, 0.8) + lotus_bloom(144, 60, 0.8)
        + '<ellipse cx="98" cy="118" rx="15" ry="7" transform="rotate(-32 98 118)" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + '<ellipse cx="142" cy="118" rx="15" ry="7" transform="rotate(32 142 118)" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
        + '<path d="M104 148 q 16 8 32 0" fill="none" stroke="%s" stroke-width="2.2"/>' % INK)

def seal(two_cols):
    s = ('<rect x="58" y="52" width="124" height="136" rx="10" fill="none" stroke="%s" stroke-width="2.6"/>' % INK
        + '<rect x="66" y="60" width="108" height="120" rx="6" fill="none" stroke="%s" stroke-width="1.2"/>' % INK)
    for x in range(70, 172, 20):
        s += '<circle cx="%g" cy="%g" r="1.4" fill="%s"/>' % (x, 56, INK)
    if two_cols:
        s += '<line x1="92" y1="78" x2="92" y2="162" stroke="%s" stroke-width="2.2"/>' % INK
        s += '<line x1="148" y1="78" x2="148" y2="162" stroke="%s" stroke-width="2.2"/>' % INK
        s += '<path d="M92 78 q 10 42 0 84 M104 78 q -10 42 0 84" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
        s += '<path d="M148 78 q 12 42 0 84 M160 78 q -12 42 0 84" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
        s += '<line x1="120" y1="96" x2="120" y2="144" stroke="%s" stroke-width="1.4"/>' % INK
    else:
        s += '<line x1="86" y1="78" x2="86" y2="162" stroke="%s" stroke-width="2.2"/>' % INK
        s += '<line x1="154" y1="78" x2="154" y2="162" stroke="%s" stroke-width="2.2"/>' % INK
        s += '<path d="M86 78 q 8 42 0 84 M98 78 q -8 42 0 84" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
        s += '<circle cx="120" cy="104" r="12" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
        s += '<path d="M112 140 h 16 M120 132 v 22" stroke="%s" stroke-width="1.6" fill="none"/>' % INK
        s += '<path d="M154 78 q 10 42 0 84 M166 78 q -10 42 0 84" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
    return s

def field_grid():
    s = ''
    for i in range(15):
        x = 20 + i*14
        s += '<line x1="%g" y1="16" x2="%g" y2="224" stroke="%s" stroke-width="1.1"/>' % (x, x, INK)
        s += '<line x1="16" y1="%g" x2="224" y2="%g" stroke="%s" stroke-width="1.1"/>' % (x, x, INK)
    return s

def field_dots():
    s = ''
    for r in range(14):
        for c in range(14):
            s += '<circle cx="%g" cy="%g" r="3.1" fill="none" stroke="%s" stroke-width="1.15"/>' % (18 + c*15.5, 18 + r*15.5, INK)
    return s

def field_diamond():
    s = ''
    step = 26
    for yy in range(11):
        for xx in range(11):
            x = 8 + xx*step
            y = 8 + yy*step
            s += '<path d="M%g %g L%g %g L%g %g L%g %g Z" fill="none" stroke="%s" stroke-width="1.1"/>' % (x, y-13, x+13, y, x, y+13, x-13, y, INK)
    return s

def wave_rings():
    return ring_path(84, 16, -9, 1.5) + ring_path(66, 13, -8, 1.4) + ring_path(49, 10, -7, 1.3)

def comb_rings():
    s = ''
    for ring_r, n in [(92, 24), (75, 20), (58, 16)]:
        for i in range(n):
            a = math.radians(360.0*i/n)
            s += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1"/>' % (
                CX+(ring_r-6)*math.cos(a), CY+(ring_r-6)*math.sin(a),
                CX+(ring_r+6)*math.cos(a), CY+(ring_r+6)*math.sin(a), INK)
    return s

def scroll_ring():
    return ring_path(86, 12, 9, 1.7) + ring_path(74, 12, 5, 1.2)

motifs = {}
motifs['chanzhi-ju'] = frame() + scroll_ring() + bloom([(18, 30, 4.5, 15), (18, 18, 4, 10)])
motifs['chanzhi-mudan'] = frame() + scroll_ring() + bloom([(12, 28, 11, 16), (8, 17, 7, 10)]) + '<circle cx="120" cy="120" r="4.5" fill="none" stroke="%s" stroke-width="1.4"/>' % INK
motifs['chanzhi-furong'] = frame() + scroll_ring() + bloom([(5, 30, 15, 19)]) + ''.join('<line x1="120" y1="120" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.3"/>' % (120+24*math.cos(math.radians(a)), 120+24*math.sin(math.radians(a)), INK) for a in [90, 162, 234, 306, 18])
motifs['chanzhi-lian'] = frame() + scroll_ring() + lotus_bloom(120, 122, 1.5)
motifs['zhezhi-huahui'] = (frame() + ring_path(88, 10, 6, 1.3)
    + '<path d="M76 170 C 96 142, 108 112, 121 86" fill="none" stroke="%s" stroke-width="2.2"/>' % INK
    + petal_at(99, 134, -42, 0, 13, 6.5)
    + bloom([(8, 15, 6.5, 10)], cx=121, cy=80, core=5))
motifs['chanzhi-juan-ye'] = frame() + leaf_ring(84, 12, 12, 6) + leaf_ring(62, 9, 10, 5.2) + '<circle cx="120" cy="120" r="8" fill="none" stroke="%s" stroke-width="1.6"/>' % INK
motifs['shu-lian'] = frame() + ring_path(90, 14, 6, 1.3) + bundle_lotus()
motifs['xiwen-chendi'] = frame() + clipped(field_grid())
motifs['zhenzhu-chendi'] = frame() + clipped(field_dots())
motifs['lingxing-chendi'] = frame() + clipped(field_diamond())
motifs['biwen-botao'] = frame() + comb_rings() + ring_path(84, 18, -8, 1.4) + ring_path(66, 14, -7, 1.3) + ring_path(48, 10, -6, 1.2) + '<circle cx="120" cy="120" r="12" fill="none" stroke="%s" stroke-width="1.5"/>' % INK
motifs['haishui-youyu'] = frame() + wave_rings() + fish()
motifs['haishui-mojue'] = frame() + wave_rings() + makara()
motifs['haishui-xiying'] = frame() + wave_rings() + child()
motifs['panzhi-yingxi'] = frame() + ring_path(90, 12, 6, 1.3) + branch_child()
motifs['feiqin'] = frame() + ring_path(86, 12, 8, 1.5) + bird()
motifs['lianchi-lusi'] = frame() + ring_path(90, 14, 6, 1.3) + egret_scene()
motifs['feiniao-huahui'] = frame() + scroll_ring() + bird(1.0) + lotus_bloom(84, 150, 0.75)
motifs['jiaxi-erkannian'] = seal(True)
motifs['xuanhe-sinian'] = seal(False)

order = ['chanzhi-ju', 'chanzhi-mudan', 'chanzhi-furong', 'chanzhi-lian', 'zhezhi-huahui',
         'chanzhi-juan-ye', 'shu-lian', 'xiwen-chendi', 'zhenzhu-chendi', 'lingxing-chendi',
         'biwen-botao', 'haishui-youyu', 'haishui-mojue', 'haishui-xiying', 'panzhi-yingxi',
         'feiqin', 'lianchi-lusi', 'feiniao-huahui', 'jiaxi-erkannian', 'xuanhe-sinian']

for name in order:
    with open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8') as f:
        f.write(svg(motifs[name]))
print('rewrote', len(order), 'svgs (medallion style)')
