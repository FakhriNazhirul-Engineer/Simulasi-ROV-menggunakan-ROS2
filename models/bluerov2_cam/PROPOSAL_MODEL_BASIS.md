# Basis Model Simulasi ROV untuk Proposal

Model Gazebo ini memakai geometri visual CAD ROV Sagara. Parameter berikut
memisahkan data yang sudah tersedia dari asumsi yang masih perlu dikonfirmasi
pada unit fabrikasi.

| Parameter | Nilai di simulasi | Dasar / status |
| --- | --- | --- |
| Geometri visual | `rov_visual.stl` | Mesh CAD Sagara, skala meter |
| Dimensi envelope | 0.431 × 0.411 × 0.225 m | Diukur dari batas mesh CAD |
| Posisi 6 thruster | Lihat `thrusters_flu.json` | Hasil ekstraksi posisi dari CAD Sagara |
| Jenis thruster | 6 × T200 | Asumsi konfigurasi fabrikasi |
| Sensor posisi horizontal | 4 × ultrasonic underwater L08 | Rencana hardware pengguna; pose, varian jarak, dan fusi posisi belum dimodelkan |
| Sensor kedalaman | MS5837-30BA | Rencana hardware pengguna; respons sensor belum dimodelkan di Gazebo |
| IMU / gyro | IMU bawaan Pixhawk | Di Gazebo masih memakai sensor IMU simulasi; mounting/noise Pixhawk belum dicocokkan |
| Tegangan acuan | 16 V nominal | Asumsi baterai; konfirmasi terhadap desain daya |
| Thrust maksimum tiap unit | +51.5 N maju / −40.2 N mundur | Spesifikasi T200 pada 16 V; belum diuji pada rakitan |
| Diameter propeller | 0.076 m | Spesifikasi T200 |
| Massa total model | sekitar 7.0 kg | Estimasi pengguna untuk unit lengkap; timbang unit fabrikasi |
| Massa `base_link` | 6.72 kg | Sisa dari target 7.0 kg setelah massa link thruster, gripper, dan kamera dihitung |
| Pusat massa | (−0.003, 0, 0.011) m | Nilai sementara dari baseline model sebelumnya |
| Pusat volume apung | (0, 0, 0.06) m | Asumsi sementara |
| Volume apung simulasi | sekitar 7.0 L | Baseline netral pada massa 7 kg dan densitas dunia 1000 kg/m³; ukur displacement aktual |
| Drag dan added mass | Nilai di `model.sdf` | Belum dikalibrasi melalui uji tarik / uji gerak |

## Interpretasi untuk proposal

Simulasi merepresentasikan bentuk CAD dan tata letak thruster ROV Sagara,
dengan batas thrust T200 pada tegangan nominal 16 V. Massa, distribusi massa,
daya apung, serta koefisien hidrodinamika masih berupa parameter desain awal.
Rencana empat sensor L08 dapat dipakai sebagai masukan estimasi posisi relatif
terhadap dinding kolam, tetapi data range harus difusikan menjadi estimasi
posisi horizontal sebelum dipakai oleh mode POSHOLD ArduSub.
Karena itu, hasil simulasi layak dipakai untuk visualisasi rancangan dan
evaluasi perilaku kontrol awal; angka performa gerak perlu disebut sebagai
estimasi sampai parameter tersebut diverifikasi lewat pengukuran unit jadi.

## Validasi yang diperlukan setelah fabrikasi

1. Timbang ROV lengkap dan ukur posisi pusat massa.
2. Ukur gaya apung / displacement dan trim pada air tawar.
3. Ukur thrust maju dan mundur tiap thruster pada tegangan baterai operasi.
4. Cocokkan respons kecepatan dan yaw dengan uji gerak di kolam.

Referensi spesifikasi thruster: [Blue Robotics T200](https://bluerobotics.com/store/thrusters/t100-t200-thrusters/t200-thruster-r2-rp/).
