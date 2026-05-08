"""
Video Source Module - Handles camera and video file input
"""
import cv2
import threading
import queue
from typing import Optional, Tuple
import time


class VideoSource:
    """Handles video input from camera or file"""
    
    def __init__(self, source: int = 0, resolution: Tuple[int, int] = (640, 480)):
        """
        Initialize video source
        
        Args:
            source: Camera index (0, 1, etc.) or video file path
            resolution: (width, height) tuple
        """
        self.source = source
        self.resolution = resolution
        self.cap = None
        self.running = False
        self.frame_queue = queue.Queue(maxsize=2)
        self.thread = None
        
    def start(self) -> bool:
        """Start video capture"""
        try:
            self.cap = cv2.VideoCapture(self.source)
            
            if not self.cap.isOpened():
                print(f"Error: Could not open video source {self.source}")
                return False
            
            # Set resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            
            self.running = True
            self.thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.thread.start()
            
            print(f"✓ Video source started: {self.source}")
            return True
            
        except Exception as e:
            print(f"Error starting video source: {e}")
            return False
    
    def _capture_loop(self):
        """Background thread for capturing frames"""
        while self.running:
            ret, frame = self.cap.read()
            
            if not ret:
                print("Warning: Failed to read frame")
                time.sleep(0.1)
                continue
            
            # Clear old frames if queue is full
            if self.frame_queue.full():
                try:
                    self.frame_queue.get_nowait()
                except queue.Empty:
                    pass
            
            try:
                self.frame_queue.put(frame, block=False)
            except queue.Full:
                pass
    
    def read(self) -> Optional[Tuple[bool, any]]:
        """
        Read a frame from the queue
        
        Returns:
            (success, frame) tuple
        """
        try:
            frame = self.frame_queue.get(timeout=1.0)
            return True, frame
        except queue.Empty:
            return False, None
    
    def get_fps(self) -> float:
        """Get current FPS"""
        if self.cap:
            return self.cap.get(cv2.CAP_PROP_FPS)
        return 0.0
    
    def get_resolution(self) -> Tuple[int, int]:
        """Get current resolution"""
        if self.cap:
            width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            return (width, height)
        return (0, 0)
    
    def stop(self):
        """Stop video capture"""
        self.running = False
        
        if self.thread:
            self.thread.join(timeout=2.0)
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        print("✓ Video source stopped")
    
    def __del__(self):
        """Cleanup on deletion"""
        self.stop()


class MultiVideoSource:
    """Manages multiple video sources"""
    
    def __init__(self):
        self.sources = {}
    
    def add_source(self, name: str, source: int, resolution: Tuple[int, int] = (640, 480)) -> bool:
        """Add a video source"""
        if name in self.sources:
            print(f"Warning: Source '{name}' already exists")
            return False
        
        video_source = VideoSource(source, resolution)
        if video_source.start():
            self.sources[name] = video_source
            return True
        return False
    
    def remove_source(self, name: str):
        """Remove a video source"""
        if name in self.sources:
            self.sources[name].stop()
            del self.sources[name]
    
    def read(self, name: str) -> Optional[Tuple[bool, any]]:
        """Read frame from specific source"""
        if name in self.sources:
            return self.sources[name].read()
        return False, None
    
    def read_all(self) -> dict:
        """Read frames from all sources"""
        frames = {}
        for name, source in self.sources.items():
            ret, frame = source.read()
            if ret:
                frames[name] = frame
        return frames
    
    def stop_all(self):
        """Stop all video sources"""
        for source in self.sources.values():
            source.stop()
        self.sources.clear()
    
    def get_source_count(self) -> int:
        """Get number of active sources"""
        return len(self.sources)
