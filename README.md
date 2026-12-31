# SRIJITA Tech Cube — 3D Motion Graphic & Interactive Models

A custom 3D design & motion-graphics showcase built with **Sculta** (parametric text-to-3D engine) and Python, featuring warm **creme**, brushed gold, obsidian, and deep indigo accents.

**Live Showcase:** https://srijitahalder25-tech.github.io/ai-tech-cube/

![SRIJITA Tech Cube Assembling](ai_tech_cube.gif)

## What's Included
- **`index.html`** — Live interactive showcase webpage with the HD MP4 video and rotatable 3D models (`<model-viewer>`).
- **`ai_tech_cube.mp4`** — 6-second 1280×720 HD (30 FPS) 3D motion graphic of the 37-part **SRIJITA** Tech Cube assembling.
- **`ai_tech_cube.gif`** — Compact looping GIF preview.
- **`ai_tech_cube.glb` / `ai_tech_cube.stl`** — Watertight 3D files of the assembled cube (ready for Blender, web viewers, or 3D printing).
- **`ai_tech_cube.sculta` & `build_ai_cube_motion.py`** — The Sculta-Pipe 3D recipe and Python animation generator.
- **`coffee_mug.glb` / `coffee_mug.stl` / `coffee_mug.sculta`** — Bonus first 3D build: a ceramic coffee mug on a walnut coaster.

## Re-render the Animation Locally
Requires [Sculta](https://sculta.org) (`sculta` on `PATH`) and Python (`pip install pillow imageio imageio-ffmpeg`):

```bash
python build_ai_cube_motion.py --render-video
```
