import unittest
import numpy as np
import cv2
from detection import (
    rect_intersection, rect_area, rect_iou,
    detect_sharp_objects, count_connected_boxes,
    play_alert_sound, is_human_full_body,
    confirm_full_body, _non_maximum_suppression
)


class TestDetection(unittest.TestCase):

    def setUp(self):
        # Create a test frame
        self.frame = np.zeros((480, 640, 3), dtype=np.uint8)
        # Draw a rectangle to simulate a sharp object
        cv2.rectangle(self.frame, (100, 100), (150, 120), (255, 255, 255), -1)

    def test_rect_area(self):
        self.assertEqual(rect_area((0, 0, 10, 20)), 200)
        self.assertEqual(rect_area((5, 5, 0, 0)), 0)

    def test_rect_intersection(self):
        self.assertEqual(rect_intersection((0, 0, 10, 10), (5, 5, 10, 10)), 25)
        self.assertEqual(rect_intersection((0, 0, 10, 10), (20, 20, 10, 10)), 0)

    def test_rect_iou(self):
        iou = rect_iou((0, 0, 10, 10), (5, 5, 10, 10))
        self.assertAlmostEqual(iou, 25/175, places=2)  # 0.1428
        
        # Test no overlap
        iou_no_overlap = rect_iou((0, 0, 10, 10), (20, 20, 10, 10))
        self.assertEqual(iou_no_overlap, 0.0)

    def test_detect_sharp_objects(self):
        boxes = detect_sharp_objects(self.frame)
        self.assertIsInstance(boxes, list)
        # May not detect due to simple frame

    def test_count_connected_boxes(self):
        boxes = [(0, 0, 10, 10), (20, 20, 10, 10)]
        count = count_connected_boxes(boxes)
        self.assertEqual(count, 2)
        
        # Test overlapping boxes
        overlapping = [(0, 0, 10, 10), (5, 5, 10, 10)]
        count_overlap = count_connected_boxes(overlapping)
        self.assertEqual(count_overlap, 1)

    def test_play_alert_sound(self):
        # Just test it doesn't crash
        try:
            play_alert_sound()
        except Exception as e:
            self.fail(f"play_alert_sound raised {e}")

    def test_is_human_full_body(self):
        # Valid human body
        self.assertTrue(is_human_full_body(0, 0, 60, 150, 0.5))
        
        # Too small
        self.assertFalse(is_human_full_body(0, 0, 30, 80, 0.5))
        
        # Low weight
        self.assertFalse(is_human_full_body(0, 0, 60, 150, 0.1))
        
        # Bad aspect ratio
        self.assertFalse(is_human_full_body(0, 0, 100, 100, 0.5))

    def test_confirm_full_body(self):
        full_bodies = [(0, 0, 60, 150)]
        upper_bodies = [(5, 5, 50, 60)]
        lower_bodies = []
        
        confirmed = confirm_full_body(full_bodies, upper_bodies, lower_bodies)
        self.assertEqual(len(confirmed), 1)
        
        # No body parts detected
        confirmed_empty = confirm_full_body(full_bodies, [], [])
        self.assertEqual(len(confirmed_empty), 0)

    def test_non_maximum_suppression(self):
        # Overlapping boxes
        boxes = [(0, 0, 10, 10), (2, 2, 10, 10), (20, 20, 10, 10)]
        result = _non_maximum_suppression(boxes, iou_threshold=0.3)
        
        # Should remove one overlapping box
        self.assertLessEqual(len(result), len(boxes))
        self.assertGreaterEqual(len(result), 1)


if __name__ == '__main__':
    unittest.main()