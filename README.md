# sagara_gz — Tahap 1: arena MUVEC27 Round 1 di Gazebo Harmonic

Memindahkan arena Round 1 dari Stonefish (`muvec27_round1.scn`) ke Gazebo,
untuk dipakai bersama ArduSub SITL di distro `ubuntu2404` (ROS 2 Jazzy).

## Isi
- `models/muvec27_round1_arena/` : kolam 10,5 x 26 m (kedalaman 1,8 m), 4 dinding
  (transparan), kisi lantai 1 m, penanda Start dan End, Gerbang 1 dan 2, 5 pelampung, flare.
- `worlds/muvec27_round1.sdf`    : world siap pakai (sistem Gazebo + arena + `model://bluerov2` di titik Start).
- `scripts/generate_round1.py`   : generator; ubah data di dalamnya lalu jalankan ulang untuk membuat SDF baru.
- `scripts/start_gz_round1.sh`, `scripts/check_round1.sh`.

## Konversi koordinat (penting)
Stonefish: NED (z ke bawah). Gazebo: z ke atas, permukaan air z = 0.
`x_g = x_s`, `y_g = -y_s`, `z_g = -z_s` (rotasi 180 derajat pada sumbu x),
sehingga arah +x (menuju Gerbang 1) tetap sama. Lantai di z = -1,8.
ROV mulai di (0, 0, -0,8) menghadap +x.

## Pasang
```bash
cd ~/ros2_ws/src
unzip /mnt/c/Users/Lenovo/Downloads/sagara_gz_tahap1.zip
chmod +x sagara_gz/scripts/*.sh
```

## Uji
```bash
~/ros2_ws/src/sagara_gz/scripts/check_round1.sh   # sintaks SDF
~/ros2_ws/src/sagara_gz/scripts/start_gz_round1.sh # buka Gazebo
```
Terminal lain: `~/start_sitl.sh` seperti biasa.

Yang perlu dicek:
1. Arena tampil, ROV ada di kotak Start, tidak tenggelam atau melayang cepat.
2. Gerbang 1 ada di depan ROV (arah +x), Gerbang 2 jauh di belakang ke arah -y.
3. Tulisan START dan END terbaca (kalau terbalik atau miring, putar yaw marker di `generate_round1.py`).
4. Tidak ada error `Unable to find uri` di terminal.

## Buoyancy
World ini memakai buoyancy bertingkat yang sama dengan `bluerov2_underwater.world`:
kerapatan 1000 di bawah z = 0 (air) dan 1 di atasnya (udara).

## Batasan tahap 1
- Permukaan air hanya dimodelkan lewat buoyancy (tidak ada bidang air yang terlihat).
- Tidak ada pewarnaan atau kabut bawah air; hanya latar dan cahaya ambien kebiruan.
- Hanya Round 1. Arena Final menyusul di tahap 5.

---

# Tahap 3 (bagian awal): kamera depan dan bawah + HUD

Tujuan: tampilan seperti HUD Stonefish (kamera depan kiri, kamera bawah kanan, telemetri).

## Pasang
```bash
cd ~/ros2_ws/src
unzip -o /mnt/e/Kuliah/SAGARA/simulasi/sagara_gz_tahap1.zip
chmod +x sagara_gz/scripts/*.sh sagara_gz/scripts/*.py

# 1x saja: salin model BlueROV2 Anda + sisipkan 2 kamera (model asli tidak diubah)
python3 ~/ros2_ws/src/sagara_gz/scripts/add_cameras.py
```
Skrip mencetak daftar link dan sensor yang ada di model Anda. Kalau link utama bukan
`base_link`, ulangi dengan `--link <nama>`. Default kamera 480x270 @ 10 Hz (ringan);
naikkan dengan `--width 640 --height 360 --rate 15` kalau komputer kuat.
Posisi kamera diatur dengan `--front` dan `--bottom` (x y z roll pitch yaw di link).

## Jalankan (4 terminal, distro ubuntu2404)
1. `~/ros2_ws/src/sagara_gz/scripts/start_gz_round1_cam.sh`   (Gazebo)
2. `~/start_sitl.sh`                                           (ArduSub SITL)
3. `~/ros2_ws/src/sagara_gz/scripts/start_bridge.sh`          (kamera + pose ke ROS 2)
4. `~/ros2_ws/src/sagara_gz/scripts/start_hud.sh`             (HUD)

## Uji cepat tanpa ROS (setelah langkah 1)
Di jendela Gazebo: menu titik tiga di kanan atas, pilih **Image Display**, lalu pilih topik
`/rov/front_cam/image_color`. Cek juga daftar topik: `gz topic -l | grep cam`.

## Kalau bermasalah
- HUD kosong, kamera "menunggu gambar": cek `ros2 topic list | grep cam` dan `ros2 topic hz /rov/front_cam/image_color`.
- Teks "Pose bluerov2: belum diterima": HUD mencatat nama frame yang terlihat di terminal; kirim daftarnya.
- Error `No module named cv2` atau `cv_bridge`: `sudo apt install python3-opencv ros-jazzy-cv-bridge`.
- Simulasi lambat (RTF turun): turunkan resolusi dan rate dengan add_cameras.py.

## Catatan
- Posisi dan heading di HUD adalah ground truth dari Gazebo, bukan estimasi ArduSub.
- Hold-mode, lampu, dan gripper menyusul di tahap 4.
