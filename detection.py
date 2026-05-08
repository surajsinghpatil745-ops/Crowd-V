"""
detection.py — All CV detection logic for Secura Vision Pro.
No GUI code lives here; this module is imported by app.py.
"""

import cv2
import numpy as np
import platform

try:
    import winsound
except ImportError:
    winsound = None

# For advanced models
try:
    import torch
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

# For YOLO and tracking
try:
    from ultralytics import YOLO
    ULTRALYTICS_AVAILABLE = True
except ImportError:
    ULTRALYTICS_AVAILABLE = False

try:
    from sort import Sort
    SORT_AVAILABLE = True
except ImportError:
    SORT_AVAILABLE = False

# Global variables for models
yolo_model = None
tracker = None

def init_models():
    global yolo_model, tracker
    if ULTRALYTICS_AVAILABLE and yolo_model is None:
        yolo_model = YOLO('yolov8n.pt')  # Use yolov8n for speed, yolov8s for better accuracy
        if torch.cuda.is_available():
            yolo_model.to('cuda')
    if SORT_AVAILABLE and tracker is None:
        tracker = Sort()


# ---------------------------------------------------------------------------
# Audio
# ---------------------------------------------------------------------------

def play_alert_sound():
    """Play a system beep. Falls back to terminal bell on non-Windows."""
    if winsound and platform.system().lower().startswith('win'):
        winsound.Beep(1000, 300)
    else:
        print('\a', end='', flush=True)


# ---------------------------------------------------------------------------
# Geometry helpers
# ---------------------------------------------------------------------------

def rect_intersection(a, b):
    x1 = max(a[0], b[0])
    y1 = max(a[1], b[1])
    x2 = min(a[0] + a[2], b[0] + b[2])
    y2 = min(a[1] + a[3], b[1] + b[3])
    if x2 <= x1 or y2 <= y1:
        return 0
    return (x2 - x1) * (y2 - y1)


def rect_area(r):
    return r[2] * r[3]


def rect_iou(a, b):
    inter = rect_intersection(a, b)
    if inter == 0:
        return 0.0
    union = rect_area(a) + rect_area(b) - inter
    return inter / union if union > 0 else 0.0


# ---------------------------------------------------------------------------
# Sharp-object detection
# ---------------------------------------------------------------------------

def _angle_between(a, b, c):
    """Interior angle at vertex *b* formed by points a-b-c."""
    ba = (a[0] - b[0], a[1] - b[1])
    bc = (c[0] - b[0], c[1] - b[1])
    dot = ba[0] * bc[0] + ba[1] * bc[1]
    mag1 = np.hypot(ba[0], ba[1])
    mag2 = np.hypot(bc[0], bc[1])
    if mag1 == 0 or mag2 == 0:
        return 180.0
    cos_theta = max(-1.0, min(1.0, dot / (mag1 * mag2)))
    return np.degrees(np.arccos(cos_theta))


def _has_sharp_tip(pts, threshold):
    pts = [tuple(pt[0]) for pt in pts]
    n = len(pts)
    if n < 3:
        return False
    min_angle = 180.0
    for i in range(n):
        ang = _angle_between(pts[(i - 1) % n], pts[i], pts[(i + 1) % n])
        min_angle = min(min_angle, ang)
    return min_angle <= threshold


def detect_sharp_objects(frame, min_area=1500, sharp_angle_threshold=35):
    """
    Returns a list of (x, y, w, h) bounding boxes for detected sharp objects.
    """
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    edges = cv2.Canny(blur, 30, 100)

    kernel = np.ones((3, 3), np.uint8)
    edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=1)
    edges = cv2.morphologyEx(edges, cv2.MORPH_OPEN, kernel, iterations=1)

    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    sharp_boxes = []

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue

        peri = cv2.arcLength(cnt, True)
        approx = cv2.approxPolyDP(cnt, 0.02 * peri, True)

        hull = cv2.convexHull(cnt)
        hull_area = cv2.contourArea(hull)
        solidity = float(area) / hull_area if hull_area > 0 else 0
        if solidity < 0.8:
            continue

        x, y, w, h = cv2.boundingRect(cnt)
        aspect_ratio = float(w) / h if h > 0 else 0
        if aspect_ratio < 0.1 or aspect_ratio > 10:
            continue

        if (3 <= len(approx) <= 8
                and _has_sharp_tip(approx, sharp_angle_threshold)
                and w > 20 and h > 20
                and area / (w * h) > 0.1):
            sharp_boxes.append((x, y, w, h))

    return sharp_boxes


# ---------------------------------------------------------------------------
# People detection helpers
# ---------------------------------------------------------------------------

def is_human_full_body(x, y, w, h, weight):
    # Balanced HOG weight threshold (increased from 0.2 to 0.3 for accuracy)
    if weight < 0.3:
        return False
    # Minimum dimensions for realistic human
    if w < 50 or h < 120:
        return False
    # Balanced aspect ratio (1.6 to 3.8)
    ar = float(h) / float(w) if w > 0 else 0
    if ar < 1.6 or ar > 3.8:
        return False
    # Minimum area (increased to 7000 for better accuracy)
    if w * h < 7000:
        return False
    return True


def confirm_full_body(full_body_boxes, upper_boxes, lower_boxes, iou_threshold=0.15):
    """Confirm full bodies by checking for at least one body part.
    Uses stricter IoU threshold (0.15 instead of 0.05) to reduce false positives."""
    confirmed = []
    for fb in full_body_boxes:
        has_upper = any(rect_iou(fb, ub) > iou_threshold for ub in upper_boxes)
        has_lower = any(rect_iou(fb, lb) > iou_threshold for lb in lower_boxes)
        # Require at least one of upper or lower body to be detected
        if has_upper or has_lower:
            confirmed.append(fb)
    return confirmed


def _non_maximum_suppression(boxes, iou_threshold=0.3):
    """Remove overlapping bounding boxes using NMS to reduce duplicates."""
    if len(boxes) == 0:
        return []
    
    boxes = sorted(boxes, key=lambda b: b[2] * b[3], reverse=True)  # Sort by area
    selected = []
    
    for box in boxes:
        # Check if this box overlaps significantly with any selected box
        overlaps = False
        for sel_box in selected:
            if rect_iou(box, sel_box) > iou_threshold:
                overlaps = True
                break
        if not overlaps:
            selected.append(box)
    
    return selected


def count_connected_boxes(boxes, iou_threshold=0.05):
    """Union-Find grouping of overlapping bounding boxes."""
    n = len(boxes)
    if n == 0:
        return 0
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[ry] = rx

    for i in range(n):
        for j in range(i + 1, n):
            if rect_iou(boxes[i], boxes[j]) > iou_threshold:
                union(i, j)

    return len({find(i) for i in range(n)})


# ---------------------------------------------------------------------------
# Detection result dataclass (plain dict for simplicity)
# ---------------------------------------------------------------------------

def run_detection(frame, cascades, hog, sharp_angle_threshold=35):
    """
    Run all detections on *frame* using YOLOv8 if available, else fallback to HOG + Haar cascades.

    Parameters
    ----------
    frame : np.ndarray   BGR frame
    cascades : dict      keys: 'face', 'upper', 'lower' (not used if YOLO available)
    hog : cv2.HOGDescriptor (not used if YOLO available)
    sharp_angle_threshold : int (not used if YOLO available)

    Returns
    -------
    dict with keys:
        confirmed_full_bodies, faces, upper_bodies, lower_bodies,
        sharp_boxes, total_humans, full_body_count
    """
    init_models()

    if ULTRALYTICS_AVAILABLE and yolo_model is not None:
        # Use YOLOv8 for detection
        results = yolo_model(frame, conf=0.5)  # Confidence threshold

        detections = []
        sharp_boxes = []

        for result in results:
            for box in result.boxes:
                cls = int(box.cls.item())
                conf = box.conf.item()
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                class_name = result.names[cls]

                if class_name == 'person':
                    detections.append([x1, y1, x2, y2, conf])
                elif class_name in ['knife', 'scissors']:
                    sharp_boxes.append((int(x1), int(y1), int(x2 - x1), int(y2 - y1)))

        # Apply tracking if available
        tracked_people = []
        if SORT_AVAILABLE and tracker is not None:
            tracked_objects = tracker.update(np.array(detections))
            confirmed_full_bodies = [(int(x1), int(y1), int(x2 - x1), int(y2 - y1)) for x1, y1, x2, y2, _ in tracked_objects]
            total_humans = len(tracked_objects)
            for x1, y1, x2, y2, track_id in tracked_objects:
                tracked_people.append({'id': int(track_id), 'bbox': (int(x1), int(y1), int(x2 - x1), int(y2 - y1))})
        else:
            confirmed_full_bodies = [(int(x1), int(y1), int(x2 - x1), int(y2 - y1)) for x1, y1, x2, y2, _ in detections]
            total_humans = len(detections)
            for x1, y1, x2, y2, conf in detections:
                tracked_people.append({'id': None, 'bbox': (int(x1), int(y1), int(x2 - x1), int(y2 - y1)), 'conf': float(conf)})

        return {
            'confirmed_full_bodies': confirmed_full_bodies,
            'faces': [],
            'upper_bodies': [],
            'lower_bodies': [],
            'sharp_boxes': sharp_boxes,
            'total_humans': total_humans,
            'full_body_count': len(confirmed_full_bodies),
            'tracked_people': tracked_people,
        }
    else:
        # Fallback to original HOG + Haar cascades
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # HOG full-body with stricter parameters
        boxes, weights = hog.detectMultiScale(gray, winStride=(8, 8), padding=(32, 32), scale=1.05)
        full_body_candidates = [
            (x, y, w, h)
            for (x, y, w, h), wt in zip(boxes, weights)
            if is_human_full_body(x, y, w, h, wt)
        ]
        
        # Remove overlapping detections using Non-Maximum Suppression
        full_body_candidates = _non_maximum_suppression(full_body_candidates, iou_threshold=0.3)

        # Balanced cascade parameters for accuracy
        faces       = cascades['face'].detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3, minSize=(30, 30))
        upper_bodies = cascades['upper'].detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3, minSize=(40, 40))
        lower_bodies = cascades['lower'].detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3, minSize=(40, 40))
        
        # Apply NMS to remove duplicate detections from cascades
        upper_bodies = _non_maximum_suppression(list(upper_bodies), iou_threshold=0.3)
        lower_bodies = _non_maximum_suppression(list(lower_bodies), iou_threshold=0.3)
        faces = _non_maximum_suppression(list(faces), iou_threshold=0.3)

        # If full-body cascade exists, use it; else, fall back to empty list.
        full_bodies = []
        if 'full' in cascades:
            full_bodies = cascades['full'].detectMultiScale(gray, scaleFactor=1.1, minNeighbors=3, minSize=(60, 60))
            full_bodies = _non_maximum_suppression(list(full_bodies), iou_threshold=0.3)

        confirmed = confirm_full_body(full_body_candidates, upper_bodies, lower_bodies)

        sharp_boxes = detect_sharp_objects(frame, min_area=1500,
                                           sharp_angle_threshold=sharp_angle_threshold)

        all_boxes = list(confirmed) + list(faces) + list(upper_bodies) + list(lower_bodies) + list(full_bodies)
        grouped_count = count_connected_boxes(all_boxes)
        full_body_count = max(len(confirmed), len(full_bodies))
        # include faces and body parts in total for better coverage
        total_humans = max(full_body_count, grouped_count, len(faces), len(upper_bodies), len(lower_bodies))

        return {
            'confirmed_full_bodies': confirmed,
            'faces':        list(faces),
            'upper_bodies': list(upper_bodies),
            'lower_bodies': list(lower_bodies),
            'full_bodies':  list(full_bodies),
            'sharp_boxes':  sharp_boxes,
            'total_humans': total_humans,
            'full_body_count': full_body_count,
        }


def annotate_frame(frame, result):
    """Draw detection boxes onto *frame* in-place and return it."""
    for (x, y, w, h) in result['confirmed_full_bodies']:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    for (x, y, w, h) in result['faces']:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 100, 0), 2)

    for (x, y, w, h) in result['upper_bodies']:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 100, 255), 2)

    for (x, y, w, h) in result['lower_bodies']:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 220, 0), 2)

    for (x, y, w, h) in result.get('full_bodies', []):
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 255), 2)

    for (x, y, w, h) in result['sharp_boxes']:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
        cv2.putText(frame, 'Sharp Object', (x, max(y - 10, 14)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    return frame


# ---------------------------------------------------------------------------


def detect_with_ssd(frame, conf_threshold=0.5):
    """
    Detect objects using SSD MobileNet. Requires model files.
    Returns list of (class_id, confidence, box) for detected objects.
    """
    # Placeholder: in real implementation, load model and run inference
    # For now, return empty list
    return []


def detect_with_yolo(frame, conf_threshold=0.5):
    """
    Detect objects using YOLOv5. Requires torch and model.
    Returns list of (class_id, confidence, box) for detected objects.
    """
    if not YOLO_AVAILABLE:
        return []
    # Placeholder: load model and run
    return []


def run_detection_advanced(frame, cascades, hog, config):
    """
    Advanced detection using config to choose model.
    """
    model = config.get('detection_model', 'custom')
    if model in ['yolo', 'ssd', 'custom']:
        # YOLO path is now integrated in run_detection, so this just delegates
        return run_detection(frame, cascades, hog, config['sharp_angle_threshold'])
    else:
        return run_detection(frame, cascades, hog, config['sharp_angle_threshold'])


# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
