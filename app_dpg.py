import os
import json
import time
import threading
import datetime
import numpy as np
import collections
import cv2

from detection import run_detection_advanced, annotate_frame, play_alert_sound

try:
    from dearpygui import dearpygui as dpg
except ImportError as e:
    raise RuntimeError('DearPyGui must be installed to run this UI. pip install dearpygui') from e


def _point_in_polygon(x, y, polygon):
    inside = False
    n = len(polygon)
    for i in range(n):
        x1, y1 = polygon[i]
        x2, y2 = polygon[(i + 1) % n]
        if ((y1 > y) != (y2 > y)) and (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1):
            inside = not inside
    return inside


class SecuraAppDPG:
    def __init__(self):
        self.config_file = 'config.json'
        self.config = self._load_config()

        self.cap = self._open_camera()
        self.frame_width = 640
        self.frame_height = 480

        # ── CV resources ──────────────────────────────────────
        self.hog = cv2.HOGDescriptor()
        self.hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
        self.cascades = {
            'face':  cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'),
            'upper': cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_upperbody.xml'),
            'lower': cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_lowerbody.xml'),
        }

        self.heatmap = np.zeros((self.frame_height, self.frame_width), dtype=np.float32)
        self.person_counts = collections.deque(maxlen=60)
        self.zone_mode = False
        self.current_zone = []
        self.zones = []
        self.zone_alerts = []
        
        # Recording
        self._recording = False
        self._video_writer = None
        self._recording_frame_count = 0

        self._setup_gui()
        self._start_processing_loop()
        dpg.start_dearpygui()

    def _load_config(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return {
            'sharp_angle_threshold': 35,
            'crowd_limits': {'safe': 3, 'caution': 5, 'warning': 10},
            'detection_model': 'yolo',
            'min_area': 1500,
        }

    def _open_camera(self):
        cap = None
        for idx in range(3):
            c = cv2.VideoCapture(idx)
            if c.isOpened():
                cap = c
                break
            c.release()
        if cap is None:
            raise RuntimeError('Cannot open camera.')
        return cap

    def _setup_gui(self):
        dpg.create_context()
        dpg.create_viewport(title='Secura Vision Pro (DearPyGui)', width=1400, height=840)

        with dpg.texture_registry(show=False):
            self.texture_id = dpg.add_dynamic_texture(
                self.frame_width, self.frame_height,
                np.ones((self.frame_height, self.frame_width, 4), dtype=np.float32).flatten().tolist(),
                tag='video_texture'
            )

        with dpg.window(label='Main Window', tag='main_window', no_close=True, no_collapse=True):
            dpg.add_text('Secura Vision Pro', color=(0, 255, 255))
            dpg.add_text('MODE:', tag='mode_label', color=(0, 255, 0))
            dpg.add_button(label='Start Zone Draw', callback=self._toggle_zone_mode)
            dpg.add_button(label='Finish Zone', callback=self._finish_zone)
            dpg.add_button(label='Clear Zones', callback=self._clear_zones)
            self._record_btn = dpg.add_button(label='● RECORD', callback=self._toggle_recording)

            dpg.add_separator()

            with dpg.group(horizontal=True):
                dpg.add_image(self.texture_id, tag='video_image')

                with dpg.child_window(width=330, height=520):
                    dpg.add_text('Analytics Panel', color=(0, 200, 255))
                    dpg.add_text('', tag='alert_label')
                    dpg.add_text('', tag='stats_label')
                    dpg.add_text('People count timeline (last 60s):')
                    with dpg.plot(label="Person Timeline", height=120, width=300, tag='person_plot'):
                        dpg.add_plot_axis(dpg.mvXAxis, label="Time")
                        dpg.add_plot_axis(dpg.mvYAxis, label="Count", tag='y_axis')
                        dpg.add_line_series([], [], parent='y_axis', tag='person_timeline')
                    dpg.add_text('', tag='zones_label')

            dpg.add_separator()
            dpg.add_text('Zones: click on the video to add points while zone draw is active.', color=(255, 255, 0))

        dpg.setup_dearpygui()
        dpg.show_viewport()

        with dpg.handler_registry():
            dpg.add_mouse_click_handler(callback=self._on_mouse_click)

    def _toggle_zone_mode(self, sender, app_data):
        self.zone_mode = not self.zone_mode
        state = 'ON' if self.zone_mode else 'OFF'
        dpg.set_value('mode_label', f'MODE: {self.config.get("detection_model", "yolo").upper()} | ZONE DRAW: {state}')
        if not self.zone_mode and self.current_zone:
            self._finish_zone(None, None)

    def _finish_zone(self, sender, app_data):
        if self.current_zone and len(self.current_zone) >= 3:
            self.zones.append(self.current_zone.copy())
        self.current_zone = []
        self._update_zones_text()

    def _clear_zones(self, sender, app_data):
        self.zones = []
        self.current_zone = []
        self._update_zones_text()

    def _toggle_recording(self, sender, app_data):
        if not self._recording:
            self._start_recording()
        else:
            self._stop_recording()

    def _start_recording(self):
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'recording_{timestamp}.avi'
        
        # Video codec and writer
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        fps = 30  # Target FPS
        frame_size = (self.frame_width, self.frame_height)
        
        try:
            self._video_writer = cv2.VideoWriter(filename, fourcc, fps, frame_size)
            self._recording = True
            self._recording_frame_count = 0
            dpg.set_item_label(self._record_btn, '● STOP RECORDING')
            print(f"Recording started: {filename}")
        except Exception as e:
            print(f"Error starting recording: {e}")
            self._recording = False

    def _stop_recording(self):
        if self._video_writer:
            self._video_writer.release()
            self._video_writer = None
            self._recording = False
            dpg.set_item_label(self._record_btn, '● RECORD')
            print(f"Recording stopped. Frames recorded: {self._recording_frame_count}")

    def _update_zones_text(self):
        zone_desc = '\n'.join([f'Zone {i+1}: {len(z)} pts' for i, z in enumerate(self.zones)])
        dpg.set_value('zones_label', f'Zones:\n{zone_desc}')

    def _on_mouse_click(self, sender, app_data):
        if not self.zone_mode or app_data != 0:
            return

        mouse = dpg.get_mouse_pos()
        minp = dpg.get_item_rect_min('video_image')
        maxp = dpg.get_item_rect_max('video_image')
        if mouse[0] < minp[0] or mouse[0] > maxp[0] or mouse[1] < minp[1] or mouse[1] > maxp[1]:
            return

        x_rel = mouse[0] - minp[0]
        y_rel = mouse[1] - minp[1]
        img_w = maxp[0] - minp[0]
        img_h = maxp[1] - minp[1]

        if img_w <= 0 or img_h <= 0:
            return

        x_frame = int(np.clip(x_rel / img_w * self.frame_width, 0, self.frame_width - 1))
        y_frame = int(np.clip(y_rel / img_h * self.frame_height, 0, self.frame_height - 1))

        self.current_zone.append((x_frame, y_frame))
        self._update_zones_text()

    def _start_processing_loop(self):
        threading.Thread(target=self._process_loop, daemon=True).start()

    def _process_loop(self):
        while dpg.is_dearpygui_running():
            ret, frame = self.cap.read()
            if not ret or frame is None or frame.size == 0:
                time.sleep(0.1)
                continue

            frame = cv2.resize(frame, (self.frame_width, self.frame_height))
            result = run_detection_advanced(frame, self.cascades, self.hog, self.config)

            # Heatmap accumulation
            self._accumulate_heatmap(result['confirmed_full_bodies'])
            heat_overlay = self._render_heatmap(frame)

            # Zones and alerts
            zone_entries = self._check_zones(result['confirmed_full_bodies'])
            zone_alert_text = ''
            if zone_entries:
                zone_alert_text = 'ZONE ALERT: ' + ', '.join([f'ID {z}' for z in zone_entries])
                self.zone_alerts.append(zone_alert_text)
                play_alert_sound()

            # Annotate frame and overlay heat plus zones
            annotated = annotate_frame(heat_overlay, result)
            annotated = self._draw_zones(annotated)

            # Update sparkline and stats
            self.person_counts.append(result['total_humans'])
            x_data = list(range(len(self.person_counts)))
            y_data = list(self.person_counts)
            dpg.set_value('person_timeline', [x_data, y_data])

            stats = f"Total: {result['total_humans']}  Bodies: {result['full_body_count']}  Zones: {len(self.zones)}"
            dpg.set_value('stats_label', stats)
            dpg.set_value('alert_label', zone_alert_text or 'No zone alert')

            self._update_texture(annotated)

            # ── Record frame ──
            if self._recording and self._video_writer:
                try:
                    self._video_writer.write(annotated)
                    self._recording_frame_count += 1
                except Exception as e:
                    print(f"Error writing frame: {e}")
                    self._stop_recording()

            time.sleep(0.03)

        if self._recording:
            self._stop_recording()
        self.cap.release()

    def _accumulate_heatmap(self, bodies):
        for (x, y, w, h) in bodies:
            cx = int(x + w / 2)
            cy = int(y + h / 2)
            if 0 <= cx < self.frame_width and 0 <= cy < self.frame_height:
                self.heatmap[cy, cx] += 1

        # Decay over time for rolling history
        self.heatmap *= 0.99

    def _render_heatmap(self, frame):
        norm = cv2.normalize(self.heatmap, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        heat = cv2.applyColorMap(norm, cv2.COLORMAP_JET)
        blended = cv2.addWeighted(frame, 0.7, heat, 0.3, 0)
        return blended

    def _draw_zones(self, frame):
        overlay = frame.copy()
        for zone in self.zones:
            pts = np.array(zone, np.int32).reshape((-1, 1, 2))
            cv2.polylines(overlay, [pts], isClosed=True, color=(0, 255, 255), thickness=2)
            # semi-transparent fill
            mask = np.zeros_like(overlay)
            cv2.fillPoly(mask, [pts], color=(0, 255, 255))
            overlay = cv2.addWeighted(overlay, 0.7, mask, 0.3, 0)
        if self.current_zone:
            pts = np.array(self.current_zone, np.int32).reshape((-1, 1, 2))
            cv2.polylines(overlay, [pts], isClosed=False, color=(255, 255, 0), thickness=2)
        return cv2.addWeighted(frame, 0.85, overlay, 0.15, 0)

    def _check_zones(self, bodies):
        enter_ids = []
        for idx, (x, y, w, h) in enumerate(bodies, start=1):
            cx = int(x + w / 2)
            cy = int(y + h / 2)
            for zone_id, zone in enumerate(self.zones, start=1):
                if _point_in_polygon(cx, cy, zone):
                    enter_ids.append(zone_id)
                    break
        return enter_ids

    def _update_texture(self, frame):
        rgba = cv2.cvtColor(frame, cv2.COLOR_BGR2RGBA).astype(np.float32) / 255.0
        dpg.set_value('video_texture', rgba.flatten().tolist())


def run():
    SecuraAppDPG()
