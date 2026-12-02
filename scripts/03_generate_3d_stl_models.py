#!/usr/bin/env python3
"""
Generate 3 Watertight 3D-Printable STL Models for WANGSHU-ARC Lunar Research Station:
  1. models_3d/wangshu_habitat_dome.stl         (1:200 Catenary Ribbed Lunar Habitat Dome)
  2. models_3d/mortise_tenon_lunar_brick.stl    (1:2 Chinese Mortise-and-Tenon Interlocking Regolith Brick)
  3. models_3d/south_pole_terrain_relief.stl    (Real NASA LRO LOLA South Pole Relief Plaque)
Plus a crisp 300 DPI multi-angle 3D CAD preview figure: assets/charts/fig16_stl_3d_preview.png.
"""

import os
import math
import numpy as np
from PIL import Image
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import matplotlib.gridspec as gridspec

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "WenQuanYi Zen Hei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE = "/home/antigravity/COOLCHIAN/moonproject"
STL_DIR = os.path.join(BASE, "models_3d")
CHART_DIR = os.path.join(BASE, "assets", "charts")
OFFICIAL_DIR = os.path.join(BASE, "assets", "official")
os.makedirs(STL_DIR, exist_ok=True)
os.makedirs(CHART_DIR, exist_ok=True)

NAVY = "#0B132B"
GOLD = "#E09F3E"
CYAN = "#0096C7"
CORAL = "#D64933"
ASH = "#5C677D"


def build_habitat_dome_stl():
    """Build 1:200 scale ribbed catenary lunar habitat dome with hexagonal base & airlock tunnel (in mm)."""
    meshes = []

    # 1. Hexagonal Foundation Plinth (R=56mm, H=6mm)
    plinth = trimesh.creation.cylinder(radius=56.0, height=6.0, sections=6)
    plinth.apply_translation([0, 0, 3.0])
    meshes.append(plinth)

    # 2. Catenary-profile Dome Shell (Outer R=44mm at base, Height=52mm -> 1:200 of Ø17.6m x 10.4m)
    n_u = 48
    n_v = 24
    v_vals = np.linspace(0, 1, n_v)
    # Inverted catenary arch profile
    r_prof = 44.0 * np.cos(v_vals * np.pi / 2.0) ** 0.78
    z_prof = 6.0 + 48.0 * np.sin(v_vals * np.pi / 2.0) ** 0.92
    # Keep tiny apex radius to close cleanly
    r_prof[-1] = 0.01

    verts = []
    faces = []
    # Build solid dome exterior + bottom cap
    for j in range(n_v):
        for i in range(n_u):
            th = 2.0 * math.pi * i / n_u
            # Add subtle 12-fold masonry rib relief on exterior
            rib = 1.0 + 0.032 * (math.cos(12 * th) ** 2) * math.sin(v_vals[j] * math.pi)
            verts.append([r_prof[j] * rib * math.cos(th), r_prof[j] * rib * math.sin(th), z_prof[j]])
    # Center bottom vertex
    center_bot = len(verts)
    verts.append([0.0, 0.0, 6.0])
    center_top = len(verts)
    verts.append([0.0, 0.0, z_prof[-1]])

    for j in range(n_v - 1):
        for i in range(n_u):
            inext = (i + 1) % n_u
            a = j * n_u + i
            b = j * n_u + inext
            c = (j + 1) * n_u + inext
            d = (j + 1) * n_u + i
            faces.append([a, b, c])
            faces.append([a, c, d])
    # Cap top & bottom
    for i in range(n_u):
        inext = (i + 1) % n_u
        faces.append([center_bot, inext, i])
        top_row = (n_v - 1) * n_u
        faces.append([top_row + i, top_row + inext, center_top])

    dome = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=True)
    meshes.append(dome)

    # 3. Top Skylight / Solar Fiber Collector Ring
    ring = trimesh.creation.cylinder(radius=11.0, height=5.0, sections=24)
    ring.apply_translation([0, 0, 53.5])
    meshes.append(ring)

    # 4. Pressurized Airlock Vestibule Tunnel (+X direction)
    tunnel = trimesh.creation.cylinder(radius=14.0, height=34.0, sections=24)
    tunnel.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
    tunnel.apply_translation([42.0, 0, 20.0])
    meshes.append(tunnel)

    # Airlock bulkhead collar
    collar = trimesh.creation.box(extents=[8.0, 30.0, 28.0])
    collar.apply_translation([57.0, 0, 20.0])
    meshes.append(collar)

    # 5. Secondary docking port (-X direction)
    port2 = trimesh.creation.cylinder(radius=10.0, height=22.0, sections=24)
    port2.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [0, 1, 0]))
    port2.apply_translation([-42.0, 0, 18.0])
    meshes.append(port2)

    combined = trimesh.util.concatenate(meshes)
    out_path = os.path.join(STL_DIR, "wangshu_habitat_dome.stl")
    combined.export(out_path)
    print(f"Exported STL: {out_path} ({len(combined.faces)} faces)")
    return combined


def build_mortise_tenon_brick_stl():
    """Build 1:2 scale Chinese mortise-and-tenon (榫卯) interlocking lunar regolith brick (mm)."""
    # Main brick body: 120mm (X) x 60mm (Y) x 45mm (Z) representing 240x120x90mm sintered basalt brick
    # Build via clean union of prismatic blocks: main body + male dovetail tenon (+X) + top alignment bosses (+Z)
    # and notched female mortise geometry on (-X) using two side cheeks!
    parts = []
    # Core right & center body (x from -36 to +60, y from -30 to +30, z from 0 to 45)
    core = trimesh.creation.box(extents=[96.0, 60.0, 45.0])
    core.apply_translation([12.0, 0, 22.5])
    parts.append(core)

    # Female mortise cheeks on -X side (x from -60 to -36, leaving 24mm wide x 24mm deep mortise groove in center Y)
    cheek_l = trimesh.creation.box(extents=[24.0, 17.5, 45.0])
    cheek_l.apply_translation([-48.0, 21.25, 22.5])
    parts.append(cheek_l)

    cheek_r = trimesh.creation.box(extents=[24.0, 17.5, 45.0])
    cheek_r.apply_translation([-48.0, -21.25, 22.5])
    parts.append(cheek_r)

    # Male interlocking tenon protruding on +X (neck + flared dovetail head)
    neck = trimesh.creation.box(extents=[12.0, 20.0, 45.0])
    neck.apply_translation([66.0, 0, 22.5])
    parts.append(neck)

    head = trimesh.creation.box(extents=[12.0, 24.0, 45.0])
    head.apply_translation([76.0, 0, 22.5])
    parts.append(head)

    # Top vertical self-locking shear keys (2 octagonal bosses on +Z for interlayer shear resistance)
    for bx in [-14.0, 32.0]:
        boss = trimesh.creation.cylinder(radius=11.0, height=10.0, sections=8)
        boss.apply_translation([bx, 0, 50.0])
        parts.append(boss)

    # Side alignment ribs (subtle thermal expansion keyways)
    for sy in [-31.5, 31.5]:
        rib = trimesh.creation.box(extents=[52.0, 3.0, 14.0])
        rib.apply_translation([12.0, sy, 22.5])
        parts.append(rib)

    brick = trimesh.util.concatenate(parts)
    out_path = os.path.join(STL_DIR, "mortise_tenon_lunar_brick.stl")
    brick.export(out_path)
    print(f"Exported STL: {out_path} ({len(brick.faces)} faces)")
    return brick


def build_south_pole_terrain_stl():
    """Build watertight 3D-printable South Pole topographic plaque from real NASA LRO LOLA DEM."""
    dem = np.array(Image.open(os.path.join(OFFICIAL_DIR, "lola_global_ldem_4.tif")), dtype=np.float32)
    H, W = dem.shape

    # Extract 84S-90S polar grid at 85x85 resolution -> 120mm x 120mm printable terrain plaque
    N = 85
    R_moon_km = 1737.4
    max_r_km = R_moon_km * np.deg2rad(6.0)
    gx = np.linspace(-max_r_km, max_r_km, N)
    gy = np.linspace(-max_r_km, max_r_km, N)
    X, Y = np.meshgrid(gx, gy)
    R = np.sqrt(X**2 + Y**2)
    lat_deg = np.clip(-90.0 + np.rad2deg(R / R_moon_km), -89.99, -80.0)
    lon_deg = np.rad2deg(np.arctan2(X, Y))

    row_idx = np.clip(((90.0 - lat_deg) / 180.0 * (H - 1)).astype(int), 0, H - 1)
    col_idx = np.clip(((lon_deg + 180.0) / 360.0 * (W - 1)).astype(int), 0, W - 1)
    Z_km = dem[row_idx, col_idx]

    # Normalize Z to mm height (base 5mm + 0..16mm vertical relief)
    z_min, z_max = float(np.percentile(Z_km, 2)), float(np.percentile(Z_km, 98))
    Z_mm = 5.0 + 16.0 * np.clip((Z_km - z_min) / (z_max - z_min + 1e-6), 0, 1)

    xs = np.linspace(-60.0, 60.0, N)
    ys = np.linspace(-60.0, 60.0, N)
    Xm, Ym = np.meshgrid(xs, ys)

    # Top vertices (0..N*N-1) and bottom vertices (N*N..2*N*N-1)
    top_v = np.column_stack([Xm.ravel(), Ym.ravel(), Z_mm.ravel()])
    bot_v = np.column_stack([Xm.ravel(), Ym.ravel(), np.zeros(N * N)])
    verts = np.vstack([top_v, bot_v])
    off = N * N

    faces = []
    for r in range(N - 1):
        for c in range(N - 1):
            a = r * N + c
            b = a + 1
            d = (r + 1) * N + c
            e = d + 1
            # Top surface
            faces.append([a, b, e])
            faces.append([a, e, d])
            # Bottom surface (reversed winding)
            faces.append([off + a, off + e, off + b])
            faces.append([off + a, off + d, off + e])

    # Stitch 4 side walls
    for c in range(N - 1):
        # South wall r=0
        a, b = c, c + 1
        faces.append([a, off + b, b])
        faces.append([a, off + a, off + b])
        # North wall r=N-1
        a, b = (N - 1) * N + c, (N - 1) * N + c + 1
        faces.append([a, b, off + b])
        faces.append([a, off + b, off + a])
    for r in range(N - 1):
        # West wall c=0
        a, d = r * N, (r + 1) * N
        faces.append([a, d, off + d])
        faces.append([a, off + d, off + a])
        # East wall c=N-1
        a, d = r * N + (N - 1), (r + 1) * N + (N - 1)
        faces.append([a, off + d, d])
        faces.append([a, off + a, off + d])

    terrain_mesh = trimesh.Trimesh(vertices=verts, faces=np.array(faces), process=True)
    out_path = os.path.join(STL_DIR, "south_pole_terrain_relief.stl")
    terrain_mesh.export(out_path)
    print(f"Exported STL: {out_path} ({len(terrain_mesh.faces)} faces)")
    return terrain_mesh, Xm, Ym, Z_mm


def render_preview_figure(dome, brick, Xm, Ym, Z_mm):
    """Render clean 3-panel 3D CAD Showcase for Report, PPT, and A2 Poster."""
    fig = plt.figure(figsize=(15.5, 5.6), facecolor="white")
    gs = gridspec.GridSpec(1, 3, left=0.02, right=0.98, top=0.81, bottom=0.08, wspace=0.08)

    def plot_mesh(ax, mesh, face_col, edge_col, elev, azim, title, subtitle):
        tris = mesh.vertices[mesh.faces]
        # Subsample if huge
        if len(tris) > 2500:
            step = max(1, len(tris) // 2500)
            tris = tris[::step]
        poly = Poly3DCollection(tris, facecolor=face_col, edgecolor=edge_col, linewidths=0.22, alpha=0.95)
        ax.add_collection3d(poly)
        bounds = mesh.bounds
        mid = (bounds[0] + bounds[1]) / 2.0
        span = float(np.max(bounds[1] - bounds[0])) * 0.58
        ax.set_xlim(mid[0] - span, mid[0] + span)
        ax.set_ylim(mid[1] - span, mid[1] + span)
        ax.set_zlim(bounds[0][2], bounds[0][2] + span * 1.9)
        ax.view_init(elev=elev, azim=azim)
        ax.set_facecolor("#F8FAFC")
        ax.set_xlabel("X (mm)", fontsize=7.5, color=ASH)
        ax.set_ylabel("Y (mm)", fontsize=7.5, color=ASH)
        ax.set_zlabel("Z (mm)", fontsize=7.5, color=ASH)
        ax.tick_params(labelsize=6.5)
        ax.set_title(f"{title}\n{subtitle}", fontsize=10, fontweight="bold", color=NAVY, pad=6)

    ax1 = fig.add_subplot(gs[0], projection="3d")
    plot_mesh(ax1, dome, "#CBD5E1", "#334155", 26, -42,
              "(a) 玄穹月壤复式栖息穹顶 (1:200 STL)", "wangshu_habitat_dome.stl | 肋拱悬链壳+双对接气闸")

    ax2 = fig.add_subplot(gs[1], projection="3d")
    plot_mesh(ax2, brick, "#E2B979", "#78350F", 28, -38,
              "(b) 中式榫卯自锁月壤砖 (1:2 STL)", "mortise_tenon_lunar_brick.stl | 燕尾榫+顶抗剪键")

    ax3 = fig.add_subplot(gs[2], projection="3d")
    surf = ax3.plot_surface(Xm, Ym, Z_mm, cmap=plt.cm.terrain, edgecolor="none", antialiased=True, rstride=1, cstride=1)
    ax3.view_init(elev=38, azim=-50)
    ax3.set_facecolor("#F8FAFC")
    ax3.set_xlabel("X (mm)", fontsize=7.5, color=ASH)
    ax3.set_ylabel("Y (mm)", fontsize=7.5, color=ASH)
    ax3.set_zlabel("高程浮雕 Z (mm)", fontsize=7.5, color=ASH)
    ax3.tick_params(labelsize=6.5)
    ax3.set_title("(c) 月球南极 (84°S–90°S) LOLA 实测地形浮雕\nsouth_pole_terrain_relief.stl | 可直接切片3D打印",
                  fontsize=10, fontweight="bold", color=NAVY, pad=6)

    fig.suptitle("图 10-2  “望舒·玄穹”配套可 3D 打印实体展示模型库 (工程级水密 STL 网格)",
                 fontsize=14, fontweight="bold", color=NAVY, y=0.96)
    fig.text(0.5, 0.895, "配套交付三套可直接导入 Cura / Bambu Studio 切片打印的标准 STL 模型，助力答辩实物立体展示",
             ha="center", fontsize=9.4, color=ASH)

    out = os.path.join(CHART_DIR, "fig16_stl_3d_preview.png")
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Generated:", out)


if __name__ == "__main__":
    dome = build_habitat_dome_stl()
    brick = build_mortise_tenon_brick_stl()
    terrain, Xm, Ym, Z_mm = build_south_pole_terrain_stl()
    render_preview_figure(dome, brick, Xm, Ym, Z_mm)
    print("3D STL MODELS & PREVIEW COMPLETED!")
