#!/usr/bin/env python3
"""
Generator arena MUVEC27 Final untuk Gazebo Jetty/Harmonic (SDF).

Sumber: ~/ros2_ws/src/muvec27_sim/scenarios/muvec27_final.scn (Stonefish, NED).
Konversi koordinat sama persis dengan generate_round1.py:
    x_g =  x_s
    y_g = -y_s
    z_g = -z_s
    rpy_g = (r_s, -p_s, -y_s)

Jalankan:  python3 generate_final.py
Output  :  ../models/muvec27_final_arena/model.sdf (+ model.config)
           ../worlds/muvec27_final.sdf
           ../worlds/muvec27_final_cam.sdf
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODEL = "muvec27_final_arena"
MODEL_DIR = os.path.join(ROOT, "models", MODEL)
TEX = f"model://{MODEL}/materials/textures"

COL = {
    "pvc_white":  (0.95, 0.95, 0.95),
    "bucket_red": (0.90, 0.12, 0.12),
    "obj_green":  (0.10, 0.80, 0.25),
    "obj_red":    (0.90, 0.15, 0.15),
    "obj_yellow": (0.95, 0.80, 0.05),
    "pool_wall":  (0.65, 0.82, 0.90),
    "pool_floor": (0.69, 0.84, 0.93),
    "grid":       (0.50, 0.70, 0.82),
}

# Objek statis dalam koordinat Stonefish (NED) persis seperti di muvec27_final.scn.
# (nama, bentuk, ukuran, posisi_s, rpy_s, warna/texture)
OBJECTS = [
    # Dinding kolam 9 x 26 m
    ("WallSouth", "box", (0.2, 26.0, 2.0), (-2.0, 10.0, 0.9), (0, 0, 0), "pool_wall"),
    ("WallNorth", "box", (0.2, 26.0, 2.0), (7.0, 10.0, 0.9), (0, 0, 0), "pool_wall"),
    ("WallWest",  "box", (9.0, 0.2, 2.0),  (2.5, -3.0, 0.9), (0, 0, 0), "pool_wall"),
    ("WallEast",  "box", (9.0, 0.2, 2.0),  (2.5, 23.0, 0.9), (0, 0, 0), "pool_wall"),

    # Start Marker
    ("StartMarker", "box", (1.0, 1.0, 0.01), (1.0, 0.7, 1.795), (0, 0, 0), "tex:start_box.png"),

    # Mission 2.1: Serial Number Pole (X = 4.0, Y = 10.0)
    ("SerialPole",  "cylinder", (0.04, 1.5),        (4.0, 10.0, 1.05), (0, 0, 0), "pvc_white"),
    ("SerialBoard", "box",      (0.60, 0.03, 0.30), (4.0, 9.95, 0.90), (0, 0, 1.5708), "tex:serial_plate.png"),

    # Mission 2.2: 3 Objects Frame (X = 3.8, Y = 14.0)
    ("ObjectsFrame",     "box",      (1.10, 0.03, 0.55), (3.8, 14.0, 1.0),  (0, 0, 1.5708), "tex:objects_board.png"),
    ("ObjectCircleRed",  "cylinder", (0.10, 0.04),       (3.8, 13.96, 1.0), (0, 1.5708, 0), "obj_red"),
    ("ObjectGreenBlock", "box",      (0.04, 0.18, 0.18), (3.45, 13.96, 1.0), (0.7854, 0, 0), "obj_green"),
    ("ObjectYellowStar", "box",      (0.04, 0.18, 0.18), (4.15, 13.96, 1.0), (0.3927, 0, 0), "obj_yellow"),

    # Mission 2.4: Hollow Red Bucket (X = 1.75, Y = 19.0)
    ("BucketBottom", "box", (0.46, 0.46, 0.02), (1.75, 19.0, 1.79),  (0, 0, 0), "bucket_red"),
    ("BucketWallN",  "box", (0.02, 0.46, 0.34), (1.97, 19.0, 1.62),  (0, 0, 0), "bucket_red"),
    ("BucketWallS",  "box", (0.02, 0.46, 0.34), (1.53, 19.0, 1.62),  (0, 0, 0), "bucket_red"),
    ("BucketWallE",  "box", (0.42, 0.02, 0.34), (1.75, 19.22, 1.62), (0, 0, 0), "bucket_red"),
    ("BucketWallW",  "box", (0.42, 0.02, 0.34), (1.75, 18.78, 1.62), (0, 0, 0), "bucket_red"),

    # Mission 2.5: QR Code Plate on Pool Floor (X = 0.4, Y = 7.5)
    ("QRCodePlate", "box", (0.45, 0.45, 0.015), (0.4, 7.5, 1.792), (0, 0, 0), "tex:qr_plate.png"),
]

# Lantai kolam (depth = 1.8 m)
FLOOR_DEPTH = 1.8
FLOOR_X = (-2.0, 7.0)
FLOOR_Y_S = (-3.0, 23.0)
FLOOR_THICK = 0.10

# Mission 2.3: TargetBall dinamis ukuran bola golf (diameter 42 mm, berat 45.9 g, ionomer/urethane)
BALL_RADIUS = 0.021
BALL_MASS = 0.0459
BALL_POS_S = (1.75, 18.2, 1.779)

# Posisi awal ROV di .scn: (1.0, 0.7, 0.8), menghadap East (+Y_s / -Y_g)
ROV_START_S = (1.0, 0.7, 0.8)
ROV_RPY_S = (0.0, 0.0, 1.5708)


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
    fy0, fy1 = (-FLOOR_Y_S[1], -FLOOR_Y_S[0])
    size = (fx1 - fx0, fy1 - fy0, FLOOR_THICK)
    centre = ((fx0 + fx1) / 2, (fy0 + fy1) / 2, -FLOOR_DEPTH - FLOOR_THICK / 2)
    out.append(link("PoolFloor", "box", size, centre, (0, 0, 0), "pool_floor"))

    # Kisi lantai 1 m (visual saja)
    z_grid = -FLOOR_DEPTH + 0.002
    lines = []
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

    # Objek arena statis
    for name, shape, size, pos_s, rpy_s, spec in OBJECTS:
        transp = 0.55 if name.startswith("Wall") else 0.0
        out.append(link(name, shape, size, to_g_pos(pos_s), to_g_rpy(rpy_s), spec,
                        transparency=transp))

    out.append("  </model>\n</sdf>\n")
    return "".join(out)


def build_ball():
    mass = BALL_MASS
    inertia = 0.4 * mass * (BALL_RADIUS ** 2)
    bx, by, bz = to_g_pos(BALL_POS_S)
    return f"""    <!-- Mission 2.3: TargetBall ukuran bola golf (diameter {BALL_RADIUS*2000:.0f} mm, massa {mass*1000:.1f} g) -->
    <model name="target_ball">
      <pose>{f(bx)} {f(by)} {f(bz)} 0 0 0</pose>
      <link name="ball_link">
        <inertial>
          <mass>{mass:.4f}</mass>
          <inertia>
            <ixx>{inertia:.7f}</ixx><ixy>0</ixy><ixz>0</ixz>
            <iyy>{inertia:.7f}</iyy><iyz>0</iyz>
            <izz>{inertia:.7f}</izz>
          </inertia>
        </inertial>
        <collision name="collision">
          <geometry><sphere><radius>{BALL_RADIUS}</radius></sphere></geometry>
          <surface>
            <friction>
              <ode><mu>0.9</mu><mu2>0.9</mu2></ode>
            </friction>
            <contact>
              <ode><kp>1000000</kp><kd>100</kd></ode>
            </contact>
          </surface>
        </collision>
        <visual name="visual">
          <geometry><sphere><radius>{BALL_RADIUS}</radius></sphere></geometry>
          <material>
            <ambient>0.95 0.95 0.95 1</ambient>
            <diffuse>0.95 0.95 0.95 1</diffuse>
            <specular>0.2 0.2 0.2 1</specular>
          </material>
        </visual>
      </link>
    </model>"""


def build_world(rov_uri="model://bluerov2", world_name="muvec27_round1"):
    # Nama world dipertahankan "muvec27_round1" agar start_bridge.sh dan start_hud.sh
    # bisa langsung dipakai tanpa duplikasi script/topik.
    rp = pose(to_g_pos(ROV_START_S), to_g_rpy(ROV_RPY_S))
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
    <!-- Air seragam (1000 kg/m3) agar tidak terjadi ledakan numerik saat melewati z=0 -->
    <plugin filename="gz-sim-buoyancy-system" name="gz::sim::systems::Buoyancy">
      <uniform_fluid_density>1000</uniform_fluid_density>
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

{build_ball()}

    <!-- ROV: mulai di (1.0, -0.7, -0.8) menghadap lintasan Final (-y Gazebo / +Y Stonefish) -->
    <include>
      <uri>{rov_uri}</uri>
      <name>bluerov2</name>
      <pose>{rp}</pose>
    </include>

  </world>
</sdf>
"""


CONFIG = f"""<?xml version="1.0"?>
<model>
  <name>{MODEL}</name>
  <version>1.0</version>
  <sdf version="1.9">model.sdf</sdf>
  <description>Arena MUVEC27 Final (kolam, Start, Serial Board, 3 Objects Frame, ember merah, QR plate).</description>
</model>
"""

if __name__ == "__main__":
    os.makedirs(MODEL_DIR, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "worlds"), exist_ok=True)
    with open(os.path.join(MODEL_DIR, "model.sdf"), "w") as fh:
        fh.write(build_model())
    with open(os.path.join(MODEL_DIR, "model.config"), "w") as fh:
        fh.write(CONFIG)
    with open(os.path.join(ROOT, "worlds", "muvec27_final.sdf"), "w") as fh:
        fh.write(build_world())
    with open(os.path.join(ROOT, "worlds", "muvec27_final_cam.sdf"), "w") as fh:
        fh.write(build_world("model://bluerov2_cam"))
    print("OK: model.sdf, model.config, muvec27_final.sdf, muvec27_final_cam.sdf dibuat")
