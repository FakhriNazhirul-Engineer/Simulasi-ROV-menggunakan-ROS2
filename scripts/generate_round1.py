#!/usr/bin/env python3
"""
Generator arena MUVEC27 Round 1 untuk Gazebo Harmonic (SDF).

Sumber: muvec27_round1.scn (Stonefish, sumbu NED: z ke bawah, kedalaman positif).
Konversi ke Gazebo (z ke atas, permukaan air z=0):
    x_g =  x_s
    y_g = -y_s
    z_g = -z_s
Itu rotasi 180 derajat terhadap sumbu x, jadi arah "maju" (+x) tetap sama:
ROV yang menghadap +x di Stonefish tetap menghadap Gerbang 1 di Gazebo.
Orientasi: roll tetap, pitch dan yaw berubah tanda.

Jalankan:  python3 generate_round1.py
Output  :  ../models/muvec27_round1_arena/model.sdf (+ model.config)
           ../worlds/muvec27_round1.sdf
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL = "muvec27_round1_arena"
MODEL_DIR = os.path.join(ROOT, "models", MODEL)
TEX = f"model://{MODEL}/materials/textures"

COL = {
    "pvc_white":   (0.95, 0.95, 0.95),
    "gate_orange": (1.00, 0.35, 0.05),
    "flare_red":   (0.95, 0.10, 0.10),
    "pool_wall":   (0.65, 0.82, 0.90),
    "pool_floor":  (0.69, 0.84, 0.93),
    "grid":        (0.50, 0.70, 0.82),
}

# ---------------------------------------------------------------------------
# Data arena, dalam koordinat Stonefish (NED) persis seperti di .scn.
# (nama, bentuk, ukuran, posisi_s, rpy_s, warna/texture)
# ---------------------------------------------------------------------------
OBJECTS = [
    ("WallSouth", "box", (0.2, 26.0, 2.0), (-2.5, 9.0, 0.9), (0, 0, 0), "pool_wall"),
    ("WallNorth", "box", (0.2, 26.0, 2.0), (8.0, 9.0, 0.9), (0, 0, 0), "pool_wall"),
    ("WallWest",  "box", (10.5, 0.2, 2.0), (2.75, -4.0, 0.9), (0, 0, 0), "pool_wall"),
    ("WallEast",  "box", (10.5, 0.2, 2.0), (2.75, 22.0, 0.9), (0, 0, 0), "pool_wall"),

    ("StartMarker", "box", (1.0, 1.0, 0.01), (0.0, 0.0, 1.795), (0, 0, 0), "tex:start_box.png"),
    ("EndMarker",   "box", (1.0, 1.0, 0.01), (0.4, 4.6, 1.795), (0, 0, 0), "tex:end_box.png"),

    ("G1_PostLeft",  "cylinder", (0.04, 1.5),  (5.2, -1.1, 1.05), (0, 0, 0), "pvc_white"),
    ("G1_PostRight", "cylinder", (0.04, 1.5),  (5.2, 1.4, 1.05),  (0, 0, 0), "pvc_white"),
    ("G1_Crossbar",  "cylinder", (0.04, 2.58), (5.2, 0.15, 0.30), (1.5708, 0, 0), "gate_orange"),

    ("G2_PostBottom", "cylinder", (0.04, 1.5),  (1.6, 10.7, 1.05), (0, 0, 0), "pvc_white"),
    ("G2_PostTop",    "cylinder", (0.04, 1.5),  (4.0, 10.7, 1.05), (0, 0, 0), "pvc_white"),
    ("G2_Crossbar",   "cylinder", (0.04, 2.48), (2.8, 10.7, 0.30), (0, 1.5708, 0), "gate_orange"),

    ("Buoy1", "sphere", (0.12,), (2.9, 11.7, 0.15), (0, 0, 0), "gate_orange"),
    ("Buoy2", "sphere", (0.12,), (2.9, 12.7, 0.15), (0, 0, 0), "gate_orange"),
    ("Buoy3", "sphere", (0.12,), (2.9, 13.7, 0.15), (0, 0, 0), "gate_orange"),
    ("Buoy4", "sphere", (0.12,), (2.9, 14.7, 0.15), (0, 0, 0), "gate_orange"),
    ("Buoy5", "sphere", (0.12,), (2.9, 15.7, 0.15), (0, 0, 0), "gate_orange"),

    ("Flare", "cylinder", (0.06, 1.4), (3.5, 16.3, 1.1), (0, 0, 0), "flare_red"),
]

# Lantai kolam: bidang tak hingga di z_s = 1.8 pada Stonefish. Di sini dibuat
# kotak tipis seluas bagian dalam dinding.
FLOOR_DEPTH = 1.8
FLOOR_X = (-2.5, 8.0)
FLOOR_Y_S = (-4.0, 22.0)
FLOOR_THICK = 0.10

# Posisi awal ROV di .scn: (0, 0, kedalaman 0.8), rpy 0.
ROV_START_S = (0.0, 0.0, 0.8)


def to_g_pos(p):
    return (p[0], -p[1], -p[2])


def to_g_rpy(r):
    return (r[0], -r[1], -r[2])


def f(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if v != 0 else "0"


def pose(p, r=(0, 0, 0)):
    return " ".join(f(v) for v in (*p, *r))


def geometry(shape, size):
    if shape == "box":
        return f"<box><size>{size[0]} {size[1]} {size[2]}</size></box>"
    if shape == "cylinder":
        return f"<cylinder><radius>{size[0]}</radius><length>{size[1]}</length></cylinder>"
    if shape == "sphere":
        return f"<sphere><radius>{size[0]}</radius></sphere>"
    raise ValueError(shape)


def material(spec):
    if spec.startswith("tex:"):
        tex = spec[4:]
        return (
            "<material>"
            "<ambient>1 1 1 1</ambient><diffuse>1 1 1 1</diffuse>"
            f"<pbr><metal><albedo_map>{TEX}/{tex}</albedo_map>"
            "<metalness>0.0</metalness><roughness>0.8</roughness></metal></pbr>"
            "</material>"
        )
    r, g, b = COL[spec]
    return (
        f"<material><ambient>{r} {g} {b} 1</ambient><diffuse>{r} {g} {b} 1</diffuse>"
        "<specular>0.1 0.1 0.1 1</specular></material>"
    )


def link(name, shape, size, pos_g, rpy_g, spec, collide=True, transparency=0.0):
    t = f"<transparency>{transparency}</transparency>" if transparency else ""
    col = (
        f"<collision name=\"collision\"><geometry>{geometry(shape, size)}</geometry></collision>"
        if collide else ""
    )
    return (
        f"    <link name=\"{name}\">\n"
        f"      <pose>{pose(pos_g, rpy_g)}</pose>\n"
        f"      {col}\n"
        f"      <visual name=\"visual\">{t}<geometry>{geometry(shape, size)}</geometry>{material(spec)}</visual>\n"
        f"    </link>\n"
    )


def build_model():
    out = []
    out.append('<?xml version="1.0"?>\n<sdf version="1.9">\n')
    out.append(f'  <model name="{MODEL}">\n    <static>true</static>\n')

    # Lantai
    fx0, fx1 = FLOOR_X
    fy0, fy1 = (-FLOOR_Y_S[1], -FLOOR_Y_S[0])  # y dibalik
    size = (fx1 - fx0, fy1 - fy0, FLOOR_THICK)
    centre = ((fx0 + fx1) / 2, (fy0 + fy1) / 2, -FLOOR_DEPTH - FLOOR_THICK / 2)
    out.append(link("PoolFloor", "box", size, centre, (0, 0, 0), "pool_floor"))

    # Garis kisi 1 m di atas lantai (visual saja) supaya skala dan gerak
    # terlihat di kamera bawah.
    z_grid = -FLOOR_DEPTH + 0.002
    lines = []
    import math
    for x in range(math.ceil(fx0), math.floor(fx1) + 1):
        lines.append(("GridX%d" % (x - math.ceil(fx0)), "box", (0.02, size[1], 0.004),
                      (x, centre[1], z_grid)))
    for y in range(math.ceil(fy0), math.floor(fy1) + 1):
        lines.append(("GridY%d" % (y - math.ceil(fy0)), "box", (size[0], 0.02, 0.004),
                      (centre[0], y, z_grid)))
    out.append('    <link name="PoolGrid">\n      <pose>0 0 0 0 0 0</pose>\n')
    for name, shape, sz, pos in lines:
        r, g, b = COL["grid"]
        out.append(
            f'      <visual name="{name}"><pose>{pose(pos)}</pose>'
            f"<geometry>{geometry(shape, sz)}</geometry>"
            f"<material><ambient>{r} {g} {b} 1</ambient><diffuse>{r} {g} {b} 1</diffuse></material></visual>\n"
        )
    out.append("    </link>\n")

    # Objek arena
    for name, shape, size, pos_s, rpy_s, spec in OBJECTS:
        transp = 0.55 if name.startswith("Wall") else 0.0
        out.append(link(name, shape, size, to_g_pos(pos_s), to_g_rpy(rpy_s), spec,
                        transparency=transp))

    out.append("  </model>\n</sdf>\n")
    return "".join(out)


def build_world(rov_uri="model://bluerov2", world_name="muvec27_round1"):
    sx, sy, sz = to_g_pos(ROV_START_S)
    return f"""<?xml version="1.0"?>
<sdf version="1.9">
  <world name="{world_name}">

    <physics name="1ms" type="ignored">
      <max_step_size>0.001</max_step_size>
      <real_time_factor>1.0</real_time_factor>
    </physics>

    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-user-commands-system" name="gz::sim::systems::UserCommands"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors">
      <render_engine>ogre2</render_engine>
    </plugin>
    <plugin filename="gz-sim-imu-system" name="gz::sim::systems::Imu"/>
    <plugin filename="gz-sim-contact-system" name="gz::sim::systems::Contact"/>
    <!-- Sama dengan bluerov2_underwater.world: air (1000) di bawah z=0, udara (1) di atasnya -->
    <plugin filename="gz-sim-buoyancy-system" name="gz::sim::systems::Buoyancy">
      <graded_buoyancy>
        <default_density>1000</default_density>
        <density_change>
          <above_depth>0</above_depth>
          <density>1</density>
        </density_change>
      </graded_buoyancy>
    </plugin>

    <gravity>0 0 -9.8</gravity>

    <scene>
      <ambient>0.45 0.55 0.65 1</ambient>
      <background>0.10 0.30 0.45 1</background>
      <shadows>false</shadows>
    </scene>

    <light type="directional" name="sun">
      <cast_shadows>false</cast_shadows>
      <pose>0 0 10 0 0 0</pose>
      <diffuse>0.85 0.90 0.95 1</diffuse>
      <specular>0.2 0.2 0.2 1</specular>
      <direction>-0.4 0.3 -0.85</direction>
    </light>

    <include>
      <uri>model://{MODEL}</uri>
      <name>{MODEL}</name>
    </include>

    <!-- ROV: mulai di (0, 0), kedalaman 0.8 m, menghadap Gerbang 1 (+x) -->
    <include>
      <uri>{rov_uri}</uri>
      <name>bluerov2</name>
      <pose>{f(sx)} {f(sy)} {f(sz)} 0 0 0</pose>
    </include>

  </world>
</sdf>
"""


CONFIG = f"""<?xml version="1.0"?>
<model>
  <name>{MODEL}</name>
  <version>1.0</version>
  <sdf version="1.9">model.sdf</sdf>
  <description>Arena MUVEC27 Round 1 (kolam, Gerbang 1 dan 2, pelampung, flare, penanda Start dan End).</description>
</model>
"""

if __name__ == "__main__":
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "worlds"), exist_ok=True)
    with open(os.path.join(MODEL_DIR, "model.sdf"), "w") as fh:
        fh.write(build_model())
    with open(os.path.join(MODEL_DIR, "model.config"), "w") as fh:
        fh.write(CONFIG)
    with open(os.path.join(ROOT, "worlds", "muvec27_round1.sdf"), "w") as fh:
        fh.write(build_world())
    # World kedua: ROV hasil add_cameras.py (model://bluerov2_cam). Nama world SAMA
    # supaya topik /world/muvec27_round1/... tidak berubah.
    with open(os.path.join(ROOT, "worlds", "muvec27_round1_cam.sdf"), "w") as fh:
        fh.write(build_world("model://bluerov2_cam"))
    print("OK: model.sdf, model.config, muvec27_round1.sdf, muvec27_round1_cam.sdf dibuat")
