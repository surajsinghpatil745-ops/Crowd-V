"""
Utility functions for Secura Vision Pro
"""
import time
import logging
from functools import wraps
from typing import Callable, Any

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('SecuraVision')


def timer(func: Callable) -> Callable:
    """Decorator to measure function execution time"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        logger.debug(f"{func.__name__} took {elapsed:.4f}s")
        return result
    return wrapper


class FPSCounter:
    """Track and calculate FPS"""
    def __init__(self, window_size: int = 30):
        self.window_size = window_size
        self.timestamps = []
        
    def tick(self) -> float:
        """Record a frame and return current FPS"""
        now = time.time()
        self.timestamps.append(now)
        
        # Keep only recent timestamps
        if len(self.timestamps) > self.window_size:
            self.timestamps.pop(0)
        
        if len(self.timestamps) < 2:
            return 0.0
        
        elapsed = self.timestamps[-1] - self.timestamps[0]
        return (len(self.timestamps) - 1) / elapsed if elapsed > 0 else 0.0
    
    def reset(self):
        """Reset the counter"""
        self.timestamps.clear()


class PerformanceMonitor:
    """Monitor system performance metrics"""
    def __init__(self):
        self.metrics = {}
        
    def record(self, name: str, value: float):
        """Record a metric"""
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(value)
        
    def get_average(self, name: str) -> float:
        """Get average value for a metric"""
        if name not in self.metrics or not self.metrics[name]:
            return 0.0
        return sum(self.metrics[name]) / len(self.metrics[name])
    
    def get_stats(self, name: str) -> dict:
        """Get statistics for a metric"""
        if name not in self.metrics or not self.metrics[name]:
            return {'min': 0, 'max': 0, 'avg': 0, 'count': 0}
        
        values = self.metrics[name]
        return {
            'min': min(values),
            'max': max(values),
            'avg': sum(values) / len(values),
            'count': len(values)
        }
    
    def clear(self, name: str = None):
        """Clear metrics"""
        if name:
            self.metrics[name] = []
        else:
            self.metrics.clear()


def validate_camera_url(url: str) -> bool:
    """Validate camera URL format"""
    if not url:
        return False
    
    # Check for common URL patterns
    valid_prefixes = ['http://', 'https://', 'rtsp://', 'rtmp://']
    return any(url.startswith(prefix) for prefix in valid_prefixes)


def format_time(seconds: float) -> str:
    """Format seconds into human-readable time"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"


def get_system_info() -> dict:
    """Get system information"""
    import platform
    import psutil
    
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        cuda_device = torch.cuda.get_device_name(0) if cuda_available else "N/A"
    except ImportError:
        cuda_available = False
        cuda_device = "PyTorch not installed"
    
    return {
        'platform': platform.system(),
        'platform_version': platform.version(),
        'python_version': platform.python_version(),
        'cpu_count': psutil.cpu_count(),
        'memory_total': f"{psutil.virtual_memory().total / (1024**3):.2f} GB",
        'cuda_available': cuda_available,
        'cuda_device': cuda_device
    }


def optimize_frame(frame, target_width: int = 640):
    """Optimize frame size for processing"""
    import cv2
    height, width = frame.shape[:2]
    
    if width > target_width:
        scale = target_width / width
        new_height = int(height * scale)
        return cv2.resize(frame, (target_width, new_height))
    
    return frame


class ConfigManager:
    """Manage application configuration"""
    def __init__(self, config_file: str = 'config.json'):
        self.config_file = config_file
        self.config = self.load()
    
    def load(self) -> dict:
        """Load configuration from file"""
        import json
        import os
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load config: {e}")
        
        return self.get_default_config()
    
    def save(self):
        """Save configuration to file"""
        import json
        
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value"""
        return self.config.get(key, default)
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        self.config[key] = value
        self.save()
    
    @staticmethod
    def get_default_config() -> dict:
        """Get default configuration"""
        return {
            "sharp_angle_threshold": 35,
            "crowd_limits": {"safe": 3, "caution": 5, "warning": 10},
            "detection_model": "yolo",
            "min_area": 1500,
            "iou_threshold": 0.05,
            "hog_winstride": [8, 8],
            "hog_padding": [32, 32],
            "hog_scale": 1.05,
            "cascade_scale": 1.1,
            "cascade_min_neighbors": 5,
            "cascade_min_size": [30, 30]
        }
