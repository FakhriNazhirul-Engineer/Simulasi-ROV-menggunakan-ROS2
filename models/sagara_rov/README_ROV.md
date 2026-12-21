# Aset ROV Sagara (dari ROV_1.STL)

## Konversi
- Sumber: `ROV_1.STL` (binary, 68,7 MB, 1.374.630 segitiga, 267 bodi, satuan mm, sistem SolidWorks).
- Hasil: `meshes/rov_visual.stl` (96.224 segitiga, 4,8 MB, satuan meter).
- Sistem SolidWorks (x depan, y atas, z kanan) diubah ke Gazebo FLU (x depan, y kiri, z atas):
  `x_g = x_sw`, `y_g = -z_sw`, `z_g = y_sw` (rotasi 90 derajat terhadap sumbu x, tanpa cermin).
- Titik asal = pusat tabung hull, (181,3; 150,3; 206,9) mm di sistem SolidWorks.
- ASUMSI: sisi dengan gripper adalah DEPAN. Kalau ternyata belakang, putar model 180 derajat (yaw pi).

## Dimensi (m, FLU)
x: -0,180 .. 0,251 | y: -0,207 .. 0,204 | z: -0,149 .. 0,076 (panjang 0,43 x lebar 0,41 x tinggi 0,23).

## Thruster (dari geometri CAD; lihat thrusters_flu.json)
Empat horizontal membentuk pola X (sumbu sekitar 40-50 derajat dari sumbu depan, kira-kira tangensial
sehingga ada kendali yaw), dua vertikal di tengah (x = 0, y = +/-0,134).
Tanda arah dorong positif belum bisa dibaca dari STL; ditentukan saat dihubungkan ke urutan motor ArduSub.

## Belum ada
Warna (STL tidak menyimpan warna), massa, inersia, koefisien hidrodinamika.
