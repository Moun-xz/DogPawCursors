# -*- coding: utf-8 -*-
"""
汪汪指针 DogPaw Cursors —— Windows 鼠标指针包生成器
与 design_preview.html 使用同一套几何数据（32×32 网格），8× 超采样渲染。

用法:
    python generate_cursors.py                # 生成三套配色到 output/
    python generate_cursors.py --scheme A     # 只生成 A · 黄金拉布拉多
    python generate_cursors.py --out 输出目录  # 指定输出根目录

产出: 15 枚指针(.cur×13 内含 32/48 双尺寸 + .ani×2 动画) + INSTALL.inf + 应用指针.ps1 + 使用说明
"""
import argparse
import math
import os
import struct

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- 配色方案
SCHEMES = {
    "A": dict(name_cn="黄金拉布拉多", folder="DogPawCursors_A", scheme_name="汪汪指针 · 黄金拉布拉多",
              fur=(0xEB, 0xD5, 0xA3), pad=(0x7C, 0x4B, 0x27), padh=(0xA8, 0x77, 0x48),
              out=(0x3A, 0x24, 0x12), acc=(0xD9, 0xA4, 0x41), bone=(0xFF, 0xF6, 0xE4)),
    "B": dict(name_cn="巧克力拉布拉多", folder="DogPawCursors_B", scheme_name="汪汪指针 · 巧克力拉布拉多",
              fur=(0x6B, 0x45, 0x26), pad=(0x45, 0x27, 0x12), padh=(0x7A, 0x54, 0x33),
              out=(0x24, 0x15, 0x07), acc=(0xC9, 0x96, 0x3F), bone=(0xFF, 0xF6, 0xE4)),
    "C": dict(name_cn="黑色拉布拉多", folder="DogPawCursors_C", scheme_name="汪汪指针 · 黑色拉布拉多",
              fur=(0x3F, 0x3D, 0x42), pad=(0x58, 0x53, 0x5D), padh=(0x7E, 0x78, 0x83),
              out=(0x0F, 0x0E, 0x12), acc=(0xC9, 0x96, 0x3F), bone=(0xFF, 0xF6, 0xE4)),
}
RED = (0xE5, 0x43, 0x3D)
S = 8          # 超采样倍率（渲染画布 = 32*S）
GRID = 32.0    # 设计网格
TARGET_SIZES = (32, 48)   # 嵌入 .cur 的尺寸；--sizes 32 可只出小尺寸

# ---------------------------------------------------------------- 几何工具
def ell_pts(cx, cy, rx, ry, rot=0.0, n=72):
    a = math.radians(rot)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    return pts

def arc_pts(cx, cy, r, a0, a1, n=36):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def rrect_pts(x, y, w, h, r, n=10):
    pts = []
    segs = [arc_pts(x + w - r, y + r, r, -90, 0, n), arc_pts(x + w - r, y + h - r, r, 0, 90, n),
            arc_pts(x + r, y + h - r, r, 90, 180, n), arc_pts(x + r, y + r, r, 180, 270, n)]
    for s in segs:
        pts.extend(s)
    return pts

def sample_path(cmds, steps=26):
    """cmds: [('M',x,y) | ('L',x,y) | ('C',x1,y1,x2,y2,x,y)] -> 顶点列表"""
    pts, cur = [], None
    for c in cmds:
        if c[0] == "M":
            cur = (c[1], c[2]); pts.append(cur)
        elif c[0] == "L":
            cur = (c[1], c[2]); pts.append(cur)
        elif c[0] == "C":
            x0, y0 = cur
            for i in range(1, steps + 1):
                t = i / steps
                mt = 1 - t
                x = mt**3 * x0 + 3 * mt*mt * t * c[1] + 3 * mt * t*t * c[3] + t**3 * c[5]
                y = mt**3 * y0 + 3 * mt*mt * t * c[2] + 3 * mt * t*t * c[4] + t**3 * c[6]
                pts.append((x, y))
            cur = (c[5], c[6])
    return pts

def rot_about(pts, deg, cx, cy):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]

def trans(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]

def scale_pts(pts, s):
    return [(x * s, y * s) for x, y in pts]

# ---------------------------------------------------------------- 绘制操作
def poly_op(pts, fill, outline=None, width=2.0):
    def d(img):
        dr = ImageDraw.Draw(img)
        p = [(x * S, y * S) for x, y in pts]
        if fill is not None:
            dr.polygon(p, fill=fill)
        if outline is not None:
            dr.line(p + [p[0]], fill=outline, width=max(2, round(width * S)), joint="curve")
    return d

def line_op(p1, p2, color, width):
    def d(img):
        dr = ImageDraw.Draw(img)
        dr.line([(p1[0] * S, p1[1] * S), (p2[0] * S, p2[1] * S)], fill=color,
                width=max(2, round(width * S)))
        for px, py in (p1, p2):  # 圆头端点
            dr.ellipse([(px - width / 2) * S, (py - width / 2) * S,
                        (px + width / 2) * S, (py + width / 2) * S], fill=color)
    return d

def text_op(x, y, s, size, fill, stroke_fill, stroke_w, font="arialbd"):
    def d(img):
        for cand in (f"C:/Windows/Fonts/{font}.ttf", f"C:/Windows/Fonts/{font}.ttf".replace("arialbd", "arial")):
            try:
                f = ImageFont.truetype(cand, round(size * S)); break
            except OSError:
                f = None
        if f is None:
            f = ImageFont.load_default()
        dr = ImageDraw.Draw(img)
        dr.text((x * S, y * S), s, font=f, fill=fill, anchor="mm",
                stroke_width=max(1, round(stroke_w * S / 2)), stroke_fill=stroke_fill)
    return d

def overlay_op(ops):
    """在独立图层上绘制（用于半透明叠加），再合成回底图"""
    def d(img):
        tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
        for o in ops:
            o(tmp)
        img.alpha_composite(tmp)
    return d

def render(ops, size):
    img = Image.new("RGBA", (round(GRID * S), round(GRID * S)), (0, 0, 0, 0))
    for op in ops:
        op(img)
    return img.resize((size, size), Image.LANCZOS)

# ---------------------------------------------------------------- 造型零件（与预览稿一致）
PAW_OUTLINE = [("M", 16.4, 15.2), ("C", 20.8, 14.4, 25.0, 17.0, 25.8, 20.6),
               ("C", 26.5, 24.2, 24.7, 27.6, 21.9, 28.9), ("C", 20.2, 29.7, 18.4, 29.2, 16.4, 27.9),
               ("C", 14.4, 29.2, 12.6, 29.7, 10.9, 28.9), ("C", 8.1, 27.6, 6.3, 24.2, 7.0, 20.6),
               ("C", 7.8, 17.0, 12.0, 14.4, 16.4, 15.2)]
PAW_PAD = [("M", 16.4, 17.1), ("C", 19.7, 16.5, 22.9, 18.5, 23.6, 21.3),
           ("C", 24.2, 24.0, 22.8, 26.6, 20.7, 27.6), ("C", 19.4, 28.2, 17.9, 27.9, 16.4, 27.0),
           ("C", 14.9, 27.9, 13.4, 28.2, 12.1, 27.6), ("C", 10.0, 26.6, 8.6, 24.0, 9.2, 21.3),
           ("C", 9.9, 18.5, 13.1, 16.5, 16.4, 17.1)]

def paw_body_shapes(C):
    """正立爪印的全部形状：(点集, 填充, 描边, 描边宽)"""
    return [
        (ell_pts(8.0, 13.8, 3.2, 4.3, -22), C["fur"], C["out"], 2.0),
        (ell_pts(13.4, 9.8, 3.6, 4.7, -7), C["fur"], C["out"], 2.0),
        (ell_pts(19.4, 9.8, 3.6, 4.7, 7), C["fur"], C["out"], 2.0),
        (ell_pts(24.8, 13.8, 3.2, 4.3, 22), C["fur"], C["out"], 2.0),
        (sample_path(PAW_OUTLINE), C["fur"], C["out"], 2.0),
        (ell_pts(8.0, 13.8, 1.7, 2.5, -22), C["pad"], None, 0),
        (ell_pts(13.4, 9.8, 1.9, 2.8, -7), C["pad"], None, 0),
        (ell_pts(19.4, 9.8, 1.9, 2.8, 7), C["pad"], None, 0),
        (ell_pts(24.8, 13.8, 1.7, 2.5, 22), C["pad"], None, 0),
        (sample_path(PAW_PAD), C["pad"], None, 0),
        (ell_pts(20.2, 20.1, 1.5, 0.85, 24), C["padh"], None, 0),
    ]

def paw_ops_tf(C, tail, pre_ops):
    """爪印操作；pre_ops: 依序应用于所有点集的变换函数（对应 SVG transform 自右向左）"""
    out = []
    if tail:
        t = sample_path([("M", 20.6, 21.0), ("L", 27.8, 27.9), ("L", 25.0, 28.9),
                         ("L", 18.9, 22.5), ("L", 20.6, 21.0)])
        out.append(poly_op(t, C["fur"], C["out"], 2.0))
    for pts, fill, ol, w in paw_body_shapes(C):
        for fn in pre_ops:
            pts = fn(pts)
        out.append(poly_op(pts, fill, ol, w))
    return out

def ring_ops(cx, cy, r, C):
    return [poly_op(ell_pts(cx, cy, r, r), C["bone"], C["out"], 2.0),
            poly_op(arc_pts(cx, cy, r, -90, 25), None, C["acc"], 2.2)]

def bone_ops(cx, cy, length, rot, C):
    l, r = length / 2, length * 0.16
    k = l - r * 0.9
    parts = [(rrect_pts(-k, -r * 0.62, 2 * k, r * 1.24, r * 0.6), C["fur"], C["out"], 2.0),
             (ell_pts(-k, -r * 0.55, r, r), C["fur"], C["out"], 2.0),
             (ell_pts(-k, r * 0.55, r, r), C["fur"], C["out"], 2.0),
             (ell_pts(k, -r * 0.55, r, r), C["fur"], C["out"], 2.0),
             (ell_pts(k, r * 0.55, r, r), C["fur"], C["out"], 2.0)]
    ops = []
    for pts, fill, ol, w in parts:
        ops.append(poly_op(trans(rot_about(pts, rot, 0, 0), cx, cy), fill, ol, w))
    return ops

# ---------------------------------------------------------------- 15 枚指针
def build_arrow(C):
    ops = paw_ops_tf(C, tail=True, pre_ops=[lambda p: trans(rot_about(p, -36, 16.4, 17), -3, -5.1)])
    return ops, (4, 4)

def build_help(C):
    ops = paw_ops_tf(C, tail=False, pre_ops=[lambda p: trans(rot_about(p, -36, 16.4, 17), -3, -5.1)])
    ops.append(text_op(26, 23.5, "?", 15, C["out"], C["bone"], 2.5))
    return ops, (4, 4)

def build_work(C, frame=0):
    ops = paw_ops_tf(C, tail=False, pre_ops=[
        lambda p: trans(rot_about(trans(scale_pts(p, 0.88), 2.2, 2.6), -36, 16.4, 17), -3, -5.1)])
    a0 = -90 + frame * 45
    ops += [poly_op(ell_pts(25.2, 25.2, 3.9, 3.9), C["bone"], C["out"], 2.0),
            poly_op(arc_pts(25.2, 25.2, 3.9, a0, a0 + 115), None, C["acc"], 2.2)]
    return ops, (5, 5)

def build_busy(C, frame=0):
    return bone_ops(16, 16, 20, -20 + frame * 45, C), (16, 16)

def build_cross(C):
    ops = [line_op((16, 1.6), (16, 30.4), C["out"], 1.7),
           line_op((1.6, 16), (30.4, 16), C["out"], 1.7),
           poly_op(ell_pts(16, 16, 2.6, 2.2), C["pad"], C["out"], 1.2)]
    return ops, (16, 16)

IBEAM = [("M", 11.6, 4.2), ("L", 20.4, 4.2), ("L", 20.4, 6.8), ("L", 17.5, 6.8), ("L", 17.5, 25.2),
         ("L", 20.4, 25.2), ("L", 20.4, 27.8), ("L", 11.6, 27.8), ("L", 11.6, 25.2), ("L", 14.5, 25.2),
         ("L", 14.5, 6.8), ("L", 11.6, 6.8), ("L", 11.6, 4.2)]

def build_text(C):
    ops = [poly_op(sample_path(IBEAM), C["bone"], C["out"], 1.6),
           poly_op(ell_pts(16, 16, 1.3, 1.3), C["pad"], None, 0)]
    return ops, (16, 16)

def build_pen(C):
    cap = arc_pts(25.9, 6.1, 2.687, -135, 45)
    ops = [
        poly_op([(21.6, 6.6), (24.0, 4.2)] + cap + [(25.4, 10.4), (21.6, 6.6)], C["acc"], C["out"], 2.0),
        poly_op([(8.4, 19.8), (21.6, 6.6), (25.4, 10.4), (12.2, 23.6), (8.4, 19.8)], C["fur"], C["out"], 2.0),
        poly_op([(4.6, 27.4), (8.4, 19.8), (12.2, 23.6), (4.6, 27.4)], C["pad"], C["out"], 2.0),
        line_op((4.6, 27.4), (7.6, 22.9), C["out"], 0.9),
    ]
    stamp = [ell_pts(15.0, 12.2, 1.25, 1.25), ell_pts(17.0, 11.7, 1.25, 1.25),
             ell_pts(19.0, 12.2, 1.25, 1.25), ell_pts(17.0, 15.4, 2.7, 2.2)]
    for pts in stamp:
        ops.append(poly_op(rot_about(pts, -45, 17, 14), C["pad"], None, 0))
    return ops, (5, 27)

def build_no(C):
    paw = paw_ops_tf(C, tail=False, pre_ops=[lambda p: trans(scale_pts(p, 0.82), 2.9, 2.6)])
    ops = list(paw)
    ops.append(overlay_op([
        poly_op(ell_pts(16, 16, 10.2, 10.2), C["fur"] + (115,), None, 0),
        poly_op(ell_pts(16, 16, 10.2, 10.2), None, C["bone"] + (230,), 5.0),
    ]))
    ops.append(poly_op(ell_pts(16, 16, 10.2, 10.2), None, RED, 3.2))
    ops.append(line_op((8.8, 8.8), (23.2, 23.2), RED, 3.2))
    return ops, (16, 16)

VARROW = [("M", 16, 2.2), ("L", 21.2, 9.4), ("L", 17.6, 9.4), ("L", 17.6, 22.6), ("L", 21.2, 22.6),
          ("L", 16, 29.8), ("L", 10.8, 22.6), ("L", 14.4, 22.6), ("L", 14.4, 9.4), ("L", 10.8, 9.4),
          ("L", 16, 2.2)]

def resize_hub_ops(C):
    return [poly_op(ell_pts(16, 15.6, 3.1, 2.6), C["pad"], C["out"], 1.6),
            poly_op(ell_pts(13.3, 12.4, 1.15, 1.15), C["pad"], None, 0),
            poly_op(ell_pts(18.7, 12.4, 1.15, 1.15), C["pad"], None, 0)]

def build_vresize(C):
    ops = [poly_op(sample_path(VARROW), C["fur"], C["out"], 2.0)] + resize_hub_ops(C)
    return ops, (16, 16)

def build_rot_resize(C, deg):
    ops = [poly_op(rot_about(sample_path(VARROW), deg, 16, 16), C["fur"], C["out"], 2.0)]
    return ops + resize_hub_ops(C), (16, 16)

def build_move(C):
    tri = [[(16, 1.6), (20.8, 8.2), (11.2, 8.2)], [(16, 30.4), (20.8, 23.8), (11.2, 23.8)],
           [(1.6, 16), (8.2, 11.2), (8.2, 20.8)], [(30.4, 16), (23.8, 11.2), (23.8, 20.8)]]
    ops = [poly_op(rrect_pts(14.7, 5.4, 2.6, 21.2, 0.1), C["fur"], C["out"], 2.0),
           poly_op(rrect_pts(5.4, 14.7, 21.2, 2.6, 0.1), C["fur"], C["out"], 2.0)]
    ops += [poly_op(t + [t[0]], C["fur"], C["out"], 2.0) for t in tri]
    ops += [poly_op(ell_pts(16, 16.6, 3.7, 3.1), C["pad"], C["out"], 1.7),
            poly_op(ell_pts(13.0, 13.4, 1.25, 1.25), C["pad"], None, 0),
            poly_op(ell_pts(19.0, 13.4, 1.25, 1.25), C["pad"], None, 0)]
    return ops, (16, 16)

MITTEN = [("M", 10.6, 4.2), ("C", 8.4, 4.6, 7.2, 5.8, 7.2, 7.8), ("L", 7.2, 17.4),
          ("C", 7.2, 20.9, 9.4, 23.1, 12.8, 23.1), ("L", 19.2, 23.1),
          ("C", 22.6, 23.1, 24.8, 20.9, 24.8, 17.4), ("L", 24.8, 7.8),
          ("C", 24.8, 6.0, 23.8, 4.6, 22.2, 4.2), ("C", 21.4, 2.0, 19.2, 2.0, 18.4, 4.2),
          ("C", 17.6, 1.9, 15.4, 1.9, 14.6, 4.2), ("C", 13.8, 2.0, 11.6, 2.0, 10.8, 4.2),
          ("C", 10.75, 4.2, 10.68, 4.2, 10.6, 4.2)]
PALM = [("M", 16, 11.9), ("C", 18.4, 11.6, 20.5, 13.0, 20.9, 15.1), ("C", 21.3, 17.1, 20.2, 18.9, 18.5, 19.5),
        ("C", 17.6, 19.8, 16.8, 19.6, 16, 19.1), ("C", 15.2, 19.6, 14.4, 19.8, 13.5, 19.5),
        ("C", 11.8, 18.9, 10.7, 17.1, 11.1, 15.1), ("C", 11.5, 13.0, 13.6, 11.6, 16, 11.9)]
CUFF = [("M", 7.2, 23.1), ("L", 24.8, 23.1), ("L", 24.8, 26.0), ("C", 24.8, 27.2, 23.8, 28.1, 22.6, 28.0),
        ("L", 9.4, 28.0), ("C", 8.2, 28.1, 7.2, 27.2, 7.2, 26.0), ("L", 7.2, 23.1)]

def build_point(C, badge=False):
    parts = [
        (sample_path(MITTEN), C["fur"], C["out"], 2.0),
        (ell_pts(10.8, 9.4, 1.55, 1.95, -9), C["pad"], None, 0),
        (ell_pts(16, 8.2, 1.55, 1.95, 0), C["pad"], None, 0),
        (ell_pts(21.2, 9.4, 1.55, 1.95, 9), C["pad"], None, 0),
        (sample_path(PALM), C["pad"], None, 0),
        (ell_pts(18.6, 15.4, 1.2, 0.7, 20), C["padh"], None, 0),
        (sample_path(CUFF), C["fur"], C["out"], 1.8),
    ]
    ops = []
    for pts, fill, ol, w in parts:
        ops.append(poly_op(rot_about(pts, -28, 16, 15), fill, ol, w))
    if badge:
        b = [("M", 21.8, 18.6), ("L", 29.8, 26.6), ("L", 26.5, 27.1), ("L", 28.4, 30.8),
             ("L", 26.1, 31.9), ("L", 24.3, 28.3), ("L", 21.8, 30.8), ("L", 21.8, 18.6)]
        ops.append(poly_op(sample_path(b), C["bone"], C["out"], 1.5))
    return ops, (5, 6)

# ---------------------------------------------------------------- CUR / ANI 二进制
def encode_bitmap(img):
    """32 位 BGRA 自下而上 + 全零 AND 掩码，BMPInfoHeader 形式"""
    w, h = img.size
    px = img.load()
    body = bytearray()
    for y in range(h - 1, -1, -1):
        for x in range(w):
            r, g, b, a = px[x, y]
            body += struct.pack("<BBBB", b, g, r, a)
    mask_row = ((w + 31) // 32) * 4
    body += b"\x00" * (mask_row * h)
    header = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(body), 0, 0, 0, 0)
    return header + bytes(body)

def write_cur(fobj, images, hotspots):
    """images: [PIL.Image(32), PIL.Image(48)], hotspots: [(hx,hy) 对应 32 网格坐标]"""
    entries, blobs, offset = [], [], 6 + 16 * len(images)
    for img, (hx, hy) in zip(images, hotspots):
        w, h = img.size
        k = w / GRID
        data = encode_bitmap(img)
        entries.append(struct.pack("<BBBBHHII", w % 256, h % 256, 0, 0, min(w-1, round(hx * k)), min(h-1, round(hy * k)),
                                   len(data), offset))
        blobs.append(data)
        offset += len(data)
    fobj.write(struct.pack("<HHH", 0, 2, len(images)))
    for e in entries:
        fobj.write(e)
    for b in blobs:
        fobj.write(b)

def write_ani(path, cur_bytes_list, rate=6):
    """rate: 每帧 jiffy 数（1/60 秒），6 = 100ms = 10fps"""
    n = len(cur_bytes_list)
    icons = b""
    for c in cur_bytes_list:
        icons += b"icon" + struct.pack("<I", len(c)) + c
        if len(c) % 2:
            icons += b"\x00"
    # anih 实测为 9 个 DWORD（36 字节）：[cbSize, nSteps, cFrames, cSteps, cx, cy, cBitCount, cPlanes, fl]
    anih = struct.pack("<9I", 36, n, n, 0, 0, 32, 32, 32, 1)
    rate_chunk = b"rate" + struct.pack("<I", 4 * n) + struct.pack(f"<{n}I", *([rate] * n))
    body = (b"anih" + struct.pack("<I", 36) + anih +
            rate_chunk +
            b"LIST" + struct.pack("<I", 4 + len(icons)) + b"fram" + icons)
    with open(path, "wb") as f:
        f.write(b"RIFF" + struct.pack("<I", 4 + len(body)) + b"ACON" + body)

# ---------------------------------------------------------------- 生成入口
CURSORS = [  # (文件名, builder, 是否动画)
    ("arrow.cur", build_arrow, False),
    ("help.cur", build_help, False),
    ("work.ani", build_work, True),
    ("busy.ani", build_busy, True),
    ("cross.cur", build_cross, False),
    ("text.cur", build_text, False),
    ("pen.cur", build_pen, False),
    ("no.cur", build_no, False),
    ("vResize.cur", build_vresize, False),
    ("hResize.cur", lambda C: build_rot_resize(C, 90), False),
    ("d1Resize.cur", lambda C: build_rot_resize(C, -45), False),
    ("d2Resize.cur", lambda C: build_rot_resize(C, 45), False),
    ("move.cur", build_move, False),
    ("up.cur", lambda C: build_point(C, badge=False), False),
    ("link.cur", lambda C: build_point(C, badge=True), False),
]
REG_MAP = [("Arrow", "arrow.cur"), ("Help", "help.cur"), ("AppStarting", "work.ani"),
           ("Wait", "busy.ani"), ("Crosshair", "cross.cur"), ("IBeam", "text.cur"),
           ("NWPen", "pen.cur"), ("No", "no.cur"), ("SizeNS", "vResize.cur"),
           ("SizeWE", "hResize.cur"), ("SizeNWSE", "d1Resize.cur"), ("SizeNESW", "d2Resize.cur"),
           ("SizeAll", "move.cur"), ("UpArrow", "up.cur"), ("Hand", "link.cur")]

def make_cur_bytes(builder, C, frame=0):
    """渲染 -> 打包为 .cur 字节串（按 TARGET_SIZES 嵌入多尺寸），同时返回最小尺寸图用于预览"""
    import io
    ops, (hx, hy) = builder(C, frame) if builder in (build_work, build_busy) else builder(C)
    imgs = [render(ops, s) for s in TARGET_SIZES]
    buf = io.BytesIO()
    write_cur(buf, imgs, [(hx, hy)] * len(imgs))  # write_cur 内部按尺寸缩放热点
    return buf.getvalue(), imgs[0]

INF_TEMPLATE = """[Version]
signature="$CHICAGO$"

[DefaultInstall]
CopyFiles = Scheme.Copy
UpdateInis = Scheme.Ini

[DestinationDirs]
Scheme.Copy = 10,"%(destdir)s"

[Scheme.Copy]
%(files)s

[Scheme.Ini]
control.ini,cursors,,""
%(inis)s
"""

def write_inf(path, dest_rel):
    files = "\n".join(f for _, f in REG_MAP)
    inis = "\n".join(f'control.ini,cursors,{k}="%10%\\{dest_rel}\\{f}"' for k, f in REG_MAP)
    with open(path, "w", encoding="ascii") as f:
        f.write(INF_TEMPLATE % dict(destdir=dest_rel, files=files, inis=inis))

PS1_TEMPLATE = """$ErrorActionPreference = "Stop"
$dst = Join-Path $env:LOCALAPPDATA "DogPawCursors\\%(folder)s"
New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item (Join-Path $PSScriptRoot "*.cur") $dst -Force
Copy-Item (Join-Path $PSScriptRoot "*.ani") $dst -Force
$map = @{ %(map)s }
foreach ($k in $map.Keys) { Set-ItemProperty "HKCU:\\Control Panel\\Cursors" $k (Join-Path $dst $map[$k]) }
reg.exe add "HKCU\\Control Panel\\Cursors" /ve /t REG_SZ /d "%(scheme)s" /f | Out-Null
Add-Type -Name U -Namespace W -MemberDefinition '[DllImport("user32.dll")] public static extern bool SystemParametersInfo(int a, int b, IntPtr c, int d); [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr LoadCursorFromFile(string p); [DllImport("user32.dll")] public static extern bool SetSystemCursor(IntPtr h, int id);'
if (-not [W.U]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x03)) {
    [W.U]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0x00) | Out-Null
}
$ocr = @{ "arrow.cur" = 32512; "text.cur" = 32513; "busy.ani" = 32514; "cross.cur" = 32515; "up.cur" = 32516; "d1Resize.cur" = 32642; "d2Resize.cur" = 32643; "hResize.cur" = 32644; "vResize.cur" = 32645; "move.cur" = 32646; "no.cur" = 32648; "link.cur" = 32649; "work.ani" = 32650; "help.cur" = 42658 }
foreach ($k in $ocr.Keys) {
    $h = [W.U]::LoadCursorFromFile((Join-Path $dst $k))
    if ($h -ne [IntPtr]::Zero) { [W.U]::SetSystemCursor($h, $ocr[$k]) | Out-Null }
}
Write-Host "已应用指针方案:%(scheme)s （如个别程序未刷新，注销后重新登录即可）"
"""

def write_ps1(path, key):
    C = SCHEMES[key]
    mapping = "; ".join(f'"{k}" = "{f}"' for k, f in REG_MAP)
    with open(path, "w", encoding="utf-8-sig") as f:
        f.write(PS1_TEMPLATE % dict(folder=C["folder"], scheme=C["scheme_name"], map=mapping))

README_TEMPLATE = """# 汪汪指针 DogPaw Cursors · %(name)s

以拉布拉多犬爪印为原型的 Windows 鼠标指针主题，共 15 枚。

## 安装方法（三选一）

**方法一 · 一键应用（推荐）**
右键 `应用指针.ps1` →「使用 PowerShell 运行」。脚本会把指针复制到用户目录并立即生效。
若提示执行策略限制：以管理员打开 PowerShell 后执行
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`，再运行一次。

**方法二 · 右键安装**
右键 `INSTALL.inf` →「安装」，然后到 控制面板 → 鼠标 → 指针 中确认方案已选中并点「确定」。

**方法三 · 手动设置**
控制面板 → 鼠标 → 指针 → 逐个「浏览」替换为本目录文件 → 另存方案为「%(scheme)s」。

## 指针对照表

| 系统项 | 文件 | 造型 |
|---|---|---|
| 正常选择 Arrow | arrow.cur | 爪子倾斜 36° 当箭头，左上趾尖为热点 |
| 帮助选择 Help | help.cur | 主爪 + 问号 |
| 后台运行 AppStarting | work.ani | 爪子 + 金色进度环（旋转动画）|
| 忙碌 Wait | busy.ani | 大骨头原地旋转（8 帧动画）|
| 精度选择 Crosshair | cross.cur | 细十字 + 中心爪垫 |
| 文本选择 IBeam | text.cur | 工字梁 + 中心爪垫点 |
| 手写 NWPen | pen.cur | 斜握铅笔 + 爪印章 |
| 不可用 No | no.cur | 爪子 + 红色禁止圈 |
| 垂直调整 SizeNS | vResize.cur | 上下箭头 + 爪垫轴心 |
| 水平调整 SizeWE | hResize.cur | 左右箭头 + 爪垫轴心 |
| 对角调整 SizeNWSE | d1Resize.cur | ↖↘ 箭头 + 爪垫轴心 |
| 对角调整 SizeNESW | d2Resize.cur | ↗↙ 箭头 + 爪垫轴心 |
| 移动 SizeAll | move.cur | 四向箭头 + 爪垫居中 |
| 备选选择 UpArrow | up.cur | 伸爪手型（馒头爪 + 肉豆）|
| 链接选择 Hand | link.cur | 伸爪 + 右下角小箭头 |

## 还原系统默认
控制面板 → 鼠标 → 指针 →「方案」选「Windows 标准(系统方案)」→ 确定。

## 重新生成 / 修改配色
修改 `generate_cursors.py` 顶部 `SCHEMES` 中的颜色常量后运行：
`python generate_cursors.py --scheme %(key)s`
"""

def generate(key, out_root):
    C = SCHEMES[key]
    out = os.path.join(out_root, C["folder"])
    os.makedirs(out, exist_ok=True)
    contact = Image.new("RGBA", (15 * 40 + 20, 100), (250, 246, 238, 255))
    for i, (fname, builder, is_ani) in enumerate(CURSORS):
        if is_ani:
            frames, first = [], None
            for fr in range(8):
                bio, img32 = make_cur_bytes(builder, C, fr)
                frames.append(bio)
                if fr == 0:
                    first = img32
            write_ani(os.path.join(out, fname), frames)
            contact.paste(first, (20 + i * 40, 30), first)
        else:
            bio, img32 = make_cur_bytes(builder, C)
            with open(os.path.join(out, fname), "wb") as f:
                f.write(bio)
            contact.paste(img32, (20 + i * 40, 30), img32)
    write_inf(os.path.join(out, "INSTALL.inf"), C["folder"])
    write_ps1(os.path.join(out, "应用指针.ps1"), key)
    with open(os.path.join(out, "使用说明.md"), "w", encoding="utf-8") as f:
        f.write(README_TEMPLATE % dict(name=C["name_cn"], scheme=C["scheme_name"], key=key))
    contact_path = os.path.join(out, "_成品预览.png")
    contact.save(contact_path)
    print(f"[{key}] {C['name_cn']} -> {out}")

def main():
    global TARGET_SIZES
    ap = argparse.ArgumentParser()
    ap.add_argument("--scheme", default="all", choices=["A", "B", "C", "all"])
    ap.add_argument("--sizes", default="32,48", help="嵌入 .cur 的尺寸，逗号分隔，如 32 或 32,48")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "output"))
    args = ap.parse_args()
    try:
        TARGET_SIZES = tuple(dict.fromkeys(int(s) for s in args.sizes.split(",")))
    except ValueError:
        ap.error("--sizes 需要逗号分隔的整数，例如 32,48")
    if any(not 16 <= size <= 256 for size in TARGET_SIZES):
        ap.error("--sizes 尺寸范围为 16 至 256 像素")
    keys = ["A", "B", "C"] if args.scheme == "all" else [args.scheme]
    for k in keys:
        generate(k, args.out)

if __name__ == "__main__":
    main()
