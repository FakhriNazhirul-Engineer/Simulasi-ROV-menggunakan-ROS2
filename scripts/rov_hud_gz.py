#!/usr/bin/env python3
"""
MUVEC27 Operator HUD untuk Gazebo + ArduSub (adaptasi rov_hud.py dari versi Stonefish).

Sumber data:
  /rov/front_cam/image_color, /rov/bottom_cam/image_color : kamera (lewat ros_gz_bridge)
  /world/muvec27_round1/dynamic_pose/info (TFMessage)      : pose "bluerov2" di world Gazebo

Pose Gazebo (z ke atas) diubah ke NED seperti HUD aslinya:
  n = x,  e = -y,  d = -z,  heading_ned = -yaw_gazebo
(sama dengan konversi arena: x_g = x_s, y_g = -y_s, z_g = -z_s).
Nilai pose ini adalah posisi sebenarnya dari simulator (ground truth), bukan estimasi ArduSub.
Hold-mode, lampu, dan gripper belum ada di tahap ini (mode terbang lihat QGC).
"""
import math
import os
import time

import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from tf2_msgs.msg import TFMessage

ROV_FRAME = 'bluerov2'
ROV_HALF_HEIGHT = 0.13      # m, perkiraan setengah tinggi BlueROV2
POOL_DEPTH = 1.8            # m
FLARE_XY = (3.5, 16.3)      # NED, dari .scn
FLARE_Z = (0.35, 1.75)


def quat_to_yaw(x, y, z, w):
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def gz_to_ned(px, py, pz, yaw_gz):
    """Pose Gazebo (ENU, z atas) -> NED (n, e, d, heading derajat 0..360)."""
    heading = math.degrees(-yaw_gz) % 360.0
    return px, -py, -pz, heading


class RovHudGz(Node):
    def __init__(self):
        super().__init__('rov_hud_gz')
        self.bridge = CvBridge()
        self.front_img = None
        self.bottom_img = None
        self.ned = None                      # (n, e, d)
        self.heading = 0.0
        self.floor_contact = False
        self.flare_touched = False
        self.seen_frames = set()
        self.warned_no_pose = False
        self.t_start = time.time()
        self.qr_detector = cv2.QRCodeDetector()
        self.last_qr_text = ''
        self.last_qr_check = 0.0
        self.snap_dir = os.path.expanduser('~/ros2_ws/snapshots')
        os.makedirs(self.snap_dir, exist_ok=True)

        self.create_subscription(Image, '/rov/front_cam/image_color', self._on_front, qos_profile_sensor_data)
        self.create_subscription(Image, '/rov/bottom_cam/image_color', self._on_bottom, qos_profile_sensor_data)
        self.create_subscription(TFMessage, '/world/muvec27_round1/dynamic_pose/info', self._on_pose, 10)
        self.create_timer(0.05, self._render_hud)
        self.get_logger().info('HUD Gazebo mulai. Tekan S di jendela HUD untuk snapshot.')

    def _on_front(self, msg):
        self.front_img = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

    def _on_bottom(self, msg):
        self.bottom_img = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')

    def _on_pose(self, msg):
        for t in msg.transforms:
            self.seen_frames.add(t.child_frame_id)
            if t.child_frame_id != ROV_FRAME:
                continue
            tr, q = t.transform.translation, t.transform.rotation
            n, e, d, hdg = gz_to_ned(tr.x, tr.y, tr.z, quat_to_yaw(q.x, q.y, q.z, q.w))
            self.ned, self.heading = (n, e, d), hdg
            self.floor_contact = (d + ROV_HALF_HEIGHT) >= (POOL_DEPTH - 0.01)
            if math.hypot(n - FLARE_XY[0], e - FLARE_XY[1]) <= 0.32 and FLARE_Z[0] <= d <= FLARE_Z[1]:
                self.flare_touched = True

    def _reticle(self, img, label):
        out = img.copy()
        h, w = out.shape[:2]
        cx, cy = w // 2, h // 2
        cv2.line(out, (cx - 25, cy), (cx + 25, cy), (0, 255, 0), 1)
        cv2.line(out, (cx, cy - 25), (cx, cy + 25), (0, 255, 0), 1)
        cv2.circle(out, (cx, cy), 45, (0, 255, 0), 1)
        cv2.putText(out, label, (14, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
        return out

    def _pane(self, img, w, h, label):
        if img is None:
            blank = np.zeros((h, w, 3), dtype=np.uint8)
            cv2.putText(blank, f'{label}: menunggu gambar', (14, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (120, 120, 255), 2)
            return blank
        if img.shape[1] != w or img.shape[0] != h:
            img = cv2.resize(img, (w, h))
        return self._reticle(img, label)

    def _render_hud(self):
        pw, ph = 640, 360
        front = self._pane(self.front_img, pw, ph, 'FRONT CAM')
        bottom = self._pane(self.bottom_img, pw, ph, 'BOTTOM CAM')

        now = time.time()
        if now - self.last_qr_check >= 0.5:
            self.last_qr_check = now
            for src in (self.bottom_img, self.front_img):
                if src is not None:
                    val, _, _ = self.qr_detector.detectAndDecode(src)
                    if val:
                        self.last_qr_text = val
                        break

        bar = np.zeros((95, pw * 2, 3), dtype=np.uint8)
        if self.ned is None:
            line1 = f'Pose "{ROV_FRAME}": belum diterima (cek bridge dan nama frame)'
            pos_txt = 'Pos(NED): -'
            if now - self.t_start > 5 and not self.warned_no_pose:
                self.warned_no_pose = True
                self.get_logger().warn(f'Frame tidak ditemukan. Frame yang terlihat: {sorted(self.seen_frames)}')
        else:
            n, e, d = self.ned
            line1 = f'Depth: {d:.2f}m | Heading: {self.heading:.1f}deg | Mode: lihat QGC (ArduSub)'
            pos_txt = f'Pos(NED): ({n:.2f}, {e:.2f}, {d:.2f})'
        line2 = 'Gripper dan lampu: belum ada di tahap ini | Press [S] Snapshot'
        cv2.putText(bar, line1, (14, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (230, 230, 230), 1)
        cv2.putText(bar, line2, (14, 56), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (180, 220, 255), 1)

        alerts = [(pos_txt, (200, 200, 200))]
        if self.floor_contact:
            alerts.append(('FLOOR CONTACT!', (0, 0, 255)))
        if self.flare_touched:
            alerts.append(('FLARE TOUCHED (+10)!', (0, 255, 0)))
        if self.last_qr_text:
            alerts.append((f'QR: {self.last_qr_text}', (0, 255, 180)))
        x_off = 14
        for txt, col in alerts:
            cv2.putText(bar, txt, (x_off, 84), cv2.FONT_HERSHEY_SIMPLEX, 0.60, col, 2)
            x_off += len(txt) * 12 + 25

        cv2.imshow('MUVEC27 Operator HUD (Gazebo)', np.vstack([np.hstack([front, bottom]), bar]))
        if (cv2.waitKey(1) & 0xFF) == ord('s'):
            ts = int(time.time())
            for name, im in (('front', self.front_img), ('bottom', self.bottom_img)):
                if im is not None:
                    cv2.imwrite(f'{self.snap_dir}/{name}_{ts}.png', im)
            self.get_logger().info(f'Snapshot disimpan di {self.snap_dir} (ts={ts})')


def main(args=None):
    rclpy.init(args=args)
    node = RovHudGz()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
