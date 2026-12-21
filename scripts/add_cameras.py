#!/usr/bin/env python3
"""
Salin model BlueROV2 Anda ke sagara_gz/models/bluerov2_cam dan tambahkan dua kamera
(depan dan bawah) seperti HUD Stonefish. Model asli TIDAK diubah.

Pemakaian:
    python3 add_cameras.py
    python3 add_cameras.py --width 640 --height 360 --rate 15
    python3 add_cameras.py --src /jalur/ke/models/bluerov2 --link base_link

Topik Gazebo (sama dengan nama topik Stonefish agar HUD mudah diadaptasi):
    /rov/front_cam/image_color
    /rov/bottom_cam/image_color
Sumbu kamera Gazebo: kamera menghadap +x. Bodi ROV: x ke depan, z ke atas.
Kamera bawah: pitch +90 derajat (hidung ke bawah).
"""
import argparse
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_SRC = os.path.expanduser("~/ros2_ws/src/bluerov2_ignition/models/bluerov2")
DST = os.path.join(ROOT, "models", "bluerov2_cam")


def sensor_xml(name, topic, pose, a):
    fov = math.radians(a.fov)
    return f"""
      <sensor name="{name}" type="camera">
        <pose>{pose}</pose>
        <always_on>1</always_on>
        <update_rate>{a.rate}</update_rate>
        <visualize>false</visualize>
        <topic>{topic}</topic>
        <camera>
          <horizontal_fov>{fov:.5f}</horizontal_fov>
          <image><width>{a.width}</width><height>{a.height}</height><format>R8G8B8</format></image>
          <clip><near>0.05</near><far>40</far></clip>
        </camera>
      </sensor>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=DEFAULT_SRC, help="folder model bluerov2 asli")
    ap.add_argument("--link", default="base_link", help="link tempat kamera dipasang")
    ap.add_argument("--width", type=int, default=480)
    ap.add_argument("--height", type=int, default=270)
    ap.add_argument("--rate", type=int, default=10, help="Hz")
    ap.add_argument("--fov", type=float, default=82.0, help="derajat (sama dengan Stonefish)")
    ap.add_argument("--front", default="0.16 0 0.02 0 0.55 0", help="pose kamera depan di link")
    ap.add_argument("--bottom", default="0.05 0 -0.08 0 1.5708 0", help="pose kamera bawah")
    a = ap.parse_args()

    sdf_in = os.path.join(a.src, "model.sdf")
    if not os.path.isfile(sdf_in):
        sys.exit(f"Tidak menemukan {sdf_in}. Pakai --src untuk menunjuk folder model bluerov2.")

    text = open(sdf_in, encoding="utf-8").read()
    links = re.findall(r'<link\s+name="([^"]+)"', text)
    print("Link yang ditemukan di model asli:", links)
    print("Sensor yang sudah ada:", re.findall(r'<sensor\s+name="([^"]+)"\s+type="([^"]+)"', text))
    if "sagara_front_cam" in text:
        sys.exit("model sumber sudah berisi kamera sagara_*; pakai model asli sebagai --src.")

    link = a.link if a.link in links else (links[0] if links else None)
    if link is None:
        sys.exit("Tidak ada <link> di model.sdf.")
    if link != a.link:
        print(f"Link '{a.link}' tidak ada, memakai '{link}'.")

    m = re.search(r'<link\s+name="%s"\s*>' % re.escape(link), text)
    if not m:
        sys.exit(f"Tag pembuka link '{link}' tidak cocok dengan pola; kirim model.sdf ke asisten.")

    block = (
        sensor_xml("sagara_front_cam", "rov/front_cam/image_color", a.front, a)
        + sensor_xml("sagara_bottom_cam", "rov/bottom_cam/image_color", a.bottom, a)
        + "\n"
    )
    new_text = text[: m.end()] + block + text[m.end():]

    if os.path.exists(DST):
        shutil.rmtree(DST)
    shutil.copytree(a.src, DST)
    with open(os.path.join(DST, "model.sdf"), "w", encoding="utf-8") as fh:
        fh.write(new_text)

    cfg = os.path.join(DST, "model.config")
    if os.path.isfile(cfg):
        c = open(cfg, encoding="utf-8").read()
        c = re.sub(r"<name>.*?</name>", "<name>bluerov2_cam</name>", c, count=1)
        open(cfg, "w", encoding="utf-8").write(c)

    print(f"OK: {DST}")
    print(f"Kamera dipasang di link '{link}' | {a.width}x{a.height} @ {a.rate} Hz | FOV {a.fov} derajat")


if __name__ == "__main__":
    main()
