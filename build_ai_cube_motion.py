"""
AI / Tech Cube Assembling — 3D Motion Graphic Generator for Sculta
Generates parameterized Sculta scenes, renders 2x-supersampled HD frames
in parallel, and encodes crisp 1280x720 MP4 + looping GIF motion graphics.
"""

import argparse
import concurrent.futures
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

WORKSPACE = Path(r"c:\antigravity projects\blender 1")


# ---------------------------------------------------------------------------
# Easing helpers for snappy motion-graphics choreography
# ---------------------------------------------------------------------------
def clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))


def seg(t: float, t0: float, t1: float) -> float:
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp01((t - t0) / (t1 - t0))


def ease_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 1.0 - (1.0 - x) ** 3


def ease_in_out_cubic(x: float) -> float:
    x = clamp01(x)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def ease_out_back(x: float, overshoot: float = 1.45) -> float:
    x = clamp01(x)
    c3 = overshoot + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + overshoot * ((x - 1.0) ** 2)


# ---------------------------------------------------------------------------
# Build Sculta-Pipe scene for normalized time t in [0.0, 1.0]
# ---------------------------------------------------------------------------
def build_sculta_script(t: float) -> str:
    # Subtle levitation throughout the animation
    float_z = 2.4 * math.sin(t * math.pi * 4.0) * ease_in_out_cubic(seg(t, 0.04, 0.22))

    # Beat 1 (0.00 - 0.18): Neural Core ignites & scales up
    core_p = ease_out_back(seg(t, 0.00, 0.18), overshoot=1.35)
    # Subtle rhythmic power pulse once assembled
    pulse = 1.0 + 0.045 * math.sin(t * math.pi * 10.0) * ease_in_out_cubic(seg(t, 0.65, 0.85))
    core_r = max(2.2, 16.0 * core_p * pulse)

    # Continuous counter-rotating gyro rings around the neural core
    ring_scale = max(0.12, ease_out_cubic(seg(t, 0.02, 0.20)))
    r1_rx = 28.0 + t * 540.0
    r1_ry = 18.0 + t * 360.0
    r1_rz = t * 180.0
    r2_rx = -35.0 - t * 420.0
    r2_ry = 62.0 + t * 480.0
    r2_rz = -t * 270.0

    # Beat 1b (0.10 - 0.26): 6 Optical Bus Connectors extend outward from core
    bus_p = ease_out_back(seg(t, 0.10, 0.26), overshoot=1.15)
    bus_r = 10.0 + 16.2 * bus_p

    # Beat 2 (0.16 - 0.54): 8 Beveled Corner Armor Modules swoop in (staggered)
    # Cube spans [-39, +39], 10 mm tech channel [-5, +5], each corner is 34x34x34 centered at +-22
    octants = [
        (+1, -1, -1, 180,   0, 0),
        (-1, +1, -1, 180, 180, 1),
        (+1, +1, -1, 180,  90, 2),
        (-1, -1, -1, 180, 270, 3),
        (+1, -1, +1,   0, 270, 4),
        (-1, +1, +1,   0,  90, 5),
        (+1, +1, +1,   0,   0, 6),
        (-1, -1, +1,   0, 180, 7),
    ]

    # Beat 2b (0.38 - 0.58): Glowing Cyan Energy Rails illuminate inside the 10 mm seams
    rail_p = ease_out_cubic(seg(t, 0.38, 0.58))

    # Beat 3 (0.46 - 0.72): 6 Face Aperture Tech Plates lock onto the 6 cube faces
    faces = [
        ("face_xp", ( 1,  0,  0), (  0,  90, 0), 0, False),
        ("face_xn", (-1,  0,  0), (  0, -90, 0), 1, False),
        ("face_yp", ( 0,  1,  0), (-90,   0, 0), 2, False),
        ("face_zn", ( 0,  0, -1), (180,   0, 0), 3, False),
        ("face_zp", ( 0,  0,  1), (  0,   0, 0), 4, False),
        ("face_yn", ( 0, -1,  0), ( 90,   0, 0), 5, True),
    ]

    # Beat 3b (0.62 - 0.78): 3D "SRIJITA" Emblem glides in cleanly and seats into front nameplate
    ai_raw = seg(t, 0.62, 0.78)
    ai_p = ease_out_back(ai_raw, overshoot=1.05)
    ai_y = -(39.8 + 84.0 * (1.0 - ai_p))
    ai_spin = 180.0 * (1.0 - ease_out_cubic(seg(t, 0.62, 0.76)))

    # Floating Tech Halo beneath the cube (clean breathing room inside 16:9 frame)
    halo_p = ease_out_cubic(seg(t, 0.04, 0.28))
    halo_z = -54.0 - 22.0 * (1.0 - halo_p)
    halo_rot = t * 120.0

    lines = [
        '# SRIJITA Tech Cube Assembling — Generated Sculta-Pipe Frame',
        'units("mm")',
        '',
        '# 1. Luminous Creme Neural Core + Dual Spinning Gyro Rings',
        f'core = icosphere({core_r:.3f}, subdiv=2)',
        f'  | move(0, 0, {float_z:.3f})',
        '  | mat("neural_core", color=(0.95, 0.88, 0.72), metallic=0.12, roughness=0.22, emissive=(0.45, 0.39, 0.28))',
        '  | flat()',
        '',
        f'ring_outer = torus({23.2 * ring_scale:.3f}, {2.0 * ring_scale:.3f}, segs=48, rings=16)',
        f'  | rot({r1_rx:.2f}, {r1_ry:.2f}, {r1_rz:.2f})',
        f'  | move(0, 0, {float_z:.3f})',
        '  | mat("gold_gyro", color=(0.88, 0.70, 0.32), metallic=0.82, roughness=0.22)',
        '  | smooth(40)',
        '',
        f'ring_inner = torus({19.4 * ring_scale:.3f}, {1.5 * ring_scale:.3f}, segs=48, rings=14)',
        f'  | rot({r2_rx:.2f}, {r2_ry:.2f}, {r2_rz:.2f})',
        f'  | move(0, 0, {float_z:.3f})',
        '  | mat("creme_gyro", color=(0.97, 0.91, 0.78), metallic=0.28, roughness=0.22)',
        '  | smooth(40)',
        '',
        '# 2. Six Optical Interconnect Bus Pins',
        '_bus_proto = cyl(3.3, 18.0, segs=24)',
        '  | add(cyl(5.2, 2.8, segs=24, at=(0, 0, 7.2)))',
        '  | mat("titanium", color=(0.78, 0.82, 0.88), metallic=0.82, roughness=0.22)',
        '  | smooth(35)',
    ]

    bus_axes = [
        ("bus_xp", ( 1,  0,  0), (  0,  90, 0)),
        ("bus_xn", (-1,  0,  0), (  0, -90, 0)),
        ("bus_yp", ( 0,  1,  0), (-90,   0, 0)),
        ("bus_yn", ( 0, -1,  0), ( 90,   0, 0)),
        ("bus_zp", ( 0,  0,  1), (  0,   0, 0)),
        ("bus_zn", ( 0,  0, -1), (180,   0, 0)),
    ]
    for bname, (ax, ay, az), (rx, ry, rz) in bus_axes:
        bx = ax * bus_r
        by = ay * bus_r
        bz = az * bus_r + float_z
        lines.append(
            f'{bname} = _bus_proto | rot({rx}, {ry}, {rz}) | move({bx:.3f}, {by:.3f}, {bz:.3f})'
        )

    # 2b. Luminous Creme Energy Seam Frame (3 orthogonal hollow square light rings seated inside the 10 mm channels)
    if rail_p > 0.01:
        rail_sz = 69.0 * (0.35 + 0.65 * rail_p)
        hole_sz = max(4.0, rail_sz - 6.0)
        lines += [
            '',
            '# 2b. Luminous Creme Energy Seam Frame pulsing inside the 10 mm channels',
            f'_seam_ring = box({rail_sz:.3f}, {rail_sz:.3f}, 2.4)',
            f'  | cut(box({hole_sz:.3f}, {hole_sz:.3f}, 6.0))',
            '  | mat("energy_rail", color=(0.96, 0.89, 0.74), metallic=0.15, roughness=0.22, emissive=(0.42, 0.36, 0.25))',
            '  | flat()',
            f'seam_xy = _seam_ring | move(0, 0, {float_z:.3f})',
            f'seam_xz = _seam_ring | rot(90, 0, 0) | move(0, 0, {float_z:.3f})',
            f'seam_yz = _seam_ring | rot(0, 90, 0) | move(0, 0, {float_z:.3f})',
        ]

    # 3. Eight Beveled Obsidian Corner Armor Modules
    lines += [
        '',
        '# 3. Eight Precision-Beveled Corner Armor Modules (with inner spherical core chamber)',
        '_corner_proto = box(34.0, 34.0, 34.0)',
        '  | bevel(all, 2.8, segs=2)',
        '  | cut(sphere(26.8, segs=28, at=(-22.0, -22.0, -22.0)))',
        '  | mat("obsidian_armor", color=(0.13, 0.16, 0.23), metallic=0.38, roughness=0.30)',
        '  | smooth(32)',
        '',
        '_corner_pip = box(5.0, 5.0, 5.0)',
        '  | bevel(all, 0.8, segs=1)',
        '  | move(15.0, 15.0, 15.0)',
        '  | mat("gold_pip", color=(0.95, 0.73, 0.20), metallic=0.85, roughness=0.22)',
        '  | smooth(30)',
    ]

    for idx, (sx, sy, sz, rx_b, rz_b, stg) in enumerate(octants):
        t0 = 0.15 + stg * 0.032
        t1 = t0 + 0.22
        raw = seg(t, t0, t1)
        if raw <= 0.001:
            continue
        p = ease_out_back(raw, overshoot=0.65)
        spin_p = ease_out_cubic(raw)
        offset = 94.0 * (1.0 - p)
        cx = sx * (22.0 + offset)
        cy = sy * (22.0 + offset)
        cz = sz * (22.0 + offset) + float_z
        twist = 90.0 * (1.0 - spin_p) * (1 if idx % 2 == 0 else -1)

        if rx_b == 180:
            rot_chain = f'| rot(180, 0, 0) | rot(0, 0, {rz_b + twist:.2f})'
        else:
            rot_chain = f'| rot(0, 0, {rz_b + twist:.2f})'
        lines.append(
            f'corner_{idx} = _corner_proto {rot_chain} | move({cx:.3f}, {cy:.3f}, {cz:.3f})'
        )
        lines.append(
            f'pip_{idx} = _corner_pip {rot_chain} | move({cx:.3f}, {cy:.3f}, {cz:.3f})'
        )

    # 4. Six Deep Slate-Indigo Aperture Face Plates & Wide Front Nameplate
    lines += [
        '',
        '# 4. Six Face Plates locking into the cube seams (wide front bezel for SRIJITA)',
        '_plate_open = box(35.0, 35.0, 4.0)',
        '  | bevel(all, 1.1, segs=2)',
        '  | cut(cyl(12.6, 10.0, segs=36))',
        '  | mat("tech_indigo", color=(0.16, 0.24, 0.44), metallic=0.45, roughness=0.26)',
        '  | smooth(32)',
        '',
        '_plate_front = box(72.0, 24.0, 4.6)',
        '  | bevel(all, 1.2, segs=2)',
        '  | cut(box(65.5, 16.5, 2.6, at=(0, 0, 1.5)))',
        '  | mat("tech_indigo", color=(0.16, 0.24, 0.44), metallic=0.45, roughness=0.26)',
        '  | smooth(32)',
    ]

    for fname, (ax, ay, az), (rx, ry, rz), stg, is_front in faces:
        t0 = 0.45 + stg * 0.028
        t1 = t0 + 0.18
        raw = seg(t, t0, t1)
        if raw <= 0.001:
            continue
        p = ease_out_back(raw, overshoot=0.90)
        dist = 39.4 + 84.0 * (1.0 - p)
        fx = ax * dist
        fy = ay * dist
        fz = az * dist + float_z
        proto = "_plate_front" if is_front else "_plate_open"
        lines.append(
            f'{fname} = {proto} | rot({rx}, {ry}, {rz}) | move({fx:.3f}, {fy:.3f}, {fz:.3f})'
        )

    # 5. 3D "SRIJITA" Hero Badge spinning cleanly around its own normal and locking into the front -Y pocket
    if ai_raw > 0.001:
        lines += [
            '',
            '# 5. Extruded 3D "SRIJITA" Emblem locking onto the front hero nameplate',
            'name_badge = text3d("SRIJITA", height=10.2, depth=3.6)',
            f'  | rot(0, 0, {ai_spin:.2f})',
            '  | rot(90, 0, 0)',
            f'  | move(0, {ai_y:.3f}, {float_z:.3f})',
            '  | mat("creme_emblem", color=(0.98, 0.92, 0.79), metallic=0.14, roughness=0.20, emissive=(0.48, 0.42, 0.30))',
            '  | flat()',
        ]

    # 6. Floating Structural Base Halo with 4 Creme Status Ticks
    lines += [
        '',
        '# 6. Floating Base Halo Ring + 4 Creme Ticks',
        'base_halo = pipe(56.0, 51.5, 2.2, segs=64)',
        f'  | move(0, 0, {halo_z:.3f})',
        '  | mat("halo_slate", color=(0.24, 0.28, 0.36), metallic=0.65, roughness=0.30)',
        '  | smooth(35)',
        '',
        'base_ticks = box(10.0, 2.6, 2.6, at=(53.8, 0, 0))',
        '  | radial(4, axis=z)',
        f'  | rot(0, 0, {halo_rot:.2f})',
        f'  | move(0, 0, {halo_z + 0.3:.3f})',
        '  | mat("tick_creme", color=(0.95, 0.88, 0.73), metallic=0.20, roughness=0.22)',
        '  | flat()',
    ]

    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Choreographed Camera Trajectory (smooth orbital sweep + generous framing)
# ---------------------------------------------------------------------------
def build_camera(t: float, width: int = 1280, height: int = 720) -> dict:
    sweep = ease_in_out_cubic(seg(t, 0.0, 0.86))
    drift = 14.0 * seg(t, 0.82, 1.0)
    az_deg = -238.0 + 174.0 * sweep + drift
    az = math.radians(az_deg)

    # Elevation glides from 32 deg down to a heroic 19 deg 3/4 view
    el_deg = 32.0 - 13.0 * ease_in_out_cubic(seg(t, 0.0, 0.85))
    el = math.radians(el_deg)

    # Generous framing so cube + base halo always have balanced studio margins
    pull_out = math.sin(seg(t, 0.12, 0.68) * math.pi) * 52.0
    hero_zoom = -22.0 * ease_in_out_cubic(seg(t, 0.64, 1.0))
    dist = 272.0 + pull_out + hero_zoom

    target = [0.0, 0.0, -9.5]
    eye = [
        target[0] + dist * math.cos(el) * math.cos(az),
        target[1] + dist * math.cos(el) * math.sin(az),
        target[2] + dist * math.sin(el),
    ]
    return {
        "eye": [round(v, 3) for v in eye],
        "target": target,
        "up": [0.0, 0.0, 1.0],
        "width": width,
        "height": height,
        "fov_y_degrees": 36.0,
    }


def render_single_frame(
    idx: int, t: float, out_png: Path, tmp_dir: Path, width: int, height: int, ssaa: float = 1.5
):
    from PIL import Image

    sculta_path = tmp_dir / f"frame_{idx:04d}.sculta"
    cam_path = tmp_dir / f"cam_{idx:04d}.json"
    raw_png = tmp_dir / f"raw_{idx:04d}.png" if ssaa > 1.0 else out_png

    rw = min(2048, int(round(width * ssaa)))
    rh = min(2048, int(round(height * ssaa)))
    sculta_path.write_text(build_sculta_script(t), encoding="utf-8")
    cam_path.write_text(
        json.dumps(build_camera(t, rw, rh)), encoding="utf-8"
    )
    cmd = [
        "sculta", "render", "--scene", "--strict",
        "--camera", str(cam_path),
        "--out", str(raw_png),
        str(sculta_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Frame {idx} (t={t:.3f}) failed:\n{res.stdout}\n{res.stderr}")

    if ssaa > 1.0:
        img = Image.open(raw_png).convert("RGB")
        img = img.resize((width, height), Image.Resampling.LANCZOS)
        img.save(out_png)
        raw_png.unlink(missing_ok=True)
    return idx


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-keyframes", action="store_true")
    parser.add_argument("--render-video", action="store_true")
    parser.add_argument("--frames", type=int, default=180)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--ssaa", type=float, default=1.5)
    args = parser.parse_args()

    # Always write the final assembled 3D recipe to the workspace
    final_sculta = WORKSPACE / "ai_tech_cube.sculta"
    final_sculta.write_text(build_sculta_script(0.92), encoding="utf-8")

    # Export standalone 3D assets (.glb + .stl) from the assembled cube
    export_res = subprocess.run(
        [
            "sculta", "eval", "--scene", "--strict",
            "--out", f"{WORKSPACE / 'ai_tech_cube.glb'},{WORKSPACE / 'ai_tech_cube.stl'}",
            str(final_sculta),
        ],
        capture_output=True,
        text=True,
    )
    if export_res.returncode != 0:
        print("Export failed:", export_res.stdout, export_res.stderr, file=sys.stderr)
        sys.exit(1)
    print(export_res.stdout.strip().splitlines()[0])

    if args.preview_keyframes:
        kf_dir = Path(r"C:\Users\sriji\.gemini\antigravity\brain\f7667807-c266-4731-8089-9f0697efffaa\scratch\ai_cube_kf_v2")
        kf_dir.mkdir(parents=True, exist_ok=True)
        keyframes = [
            (0, 0.14, "kf_0_core.png"),
            (1, 0.36, "kf_1_corners.png"),
            (2, 0.68, "kf_2_plates.png"),
            (3, 0.92, "kf_3_hero.png"),
        ]
        t0 = time.perf_counter()
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            futs = [
                ex.submit(render_single_frame, i, tt, kf_dir / name, kf_dir, args.width, args.height, args.ssaa)
                for i, tt, name in keyframes
            ]
            for f in concurrent.futures.as_completed(futs):
                f.result()
        print(f"Rendered 4 SSAA keyframes in {time.perf_counter() - t0:.2f}s -> {kf_dir}")

    if args.render_video:
        import imageio.v2 as imageio
        from PIL import Image

        with tempfile.TemporaryDirectory(prefix="sculta_ai_cube_") as td:
            tmp_dir = Path(td)
            frames_dir = tmp_dir / "png"
            frames_dir.mkdir()

            t0 = time.perf_counter()
            n_frames = args.frames
            workers = min(16, os.cpu_count() or 8)
            frame_paths = [frames_dir / f"f_{i:04d}.png" for i in range(n_frames)]

            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
                futs = [
                    ex.submit(
                        render_single_frame,
                        i,
                        i / (n_frames - 1),
                        frame_paths[i],
                        tmp_dir,
                        args.width,
                        args.height,
                        args.ssaa,
                    )
                    for i in range(n_frames)
                ]
                for f in concurrent.futures.as_completed(futs):
                    f.result()
            t_render = time.perf_counter() - t0
            print(f"Rendered {n_frames} 2x-SSAA HD frames in {t_render:.2f}s ({n_frames / t_render:.1f} fps render speed)")

            # Encode MP4 (H.264, yuv420p for universal Windows/web playback)
            mp4_path = WORKSPACE / "ai_tech_cube.mp4"
            t1 = time.perf_counter()
            writer = imageio.get_writer(
                str(mp4_path),
                fps=args.fps,
                codec="libx264",
                quality=8,
                pixelformat="yuv420p",
                macro_block_size=16,
            )
            gif_frames = []
            for i, fp in enumerate(frame_paths):
                img = Image.open(fp).convert("RGB")
                writer.append_data(imageio.imread(fp))
                # Every 2nd frame @ 15fps for a smooth compact looping GIF (640x360)
                if i % 2 == 0:
                    gif_frames.append(img.resize((640, 360), Image.Resampling.LANCZOS))
            writer.close()

            # Save hero thumbnail PNG to workspace
            Image.open(frame_paths[int(n_frames * 0.92)]).save(WORKSPACE / "ai_tech_cube_hero.png")

            # Save compact looping GIF
            gif_path = WORKSPACE / "ai_tech_cube.gif"
            gif_frames[0].save(
                gif_path,
                save_all=True,
                append_images=gif_frames[1:],
                duration=int(1000 / (args.fps / 2)),
                loop=0,
                optimize=True,
            )
            print(
                f"Encoded MP4 ({mp4_path.stat().st_size / 1024:.0f} KB) and GIF "
                f"({gif_path.stat().st_size / 1024:.0f} KB) in {time.perf_counter() - t1:.2f}s"
            )


if __name__ == "__main__":
    main()
