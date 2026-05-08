"""
Performance Optimizer Module
Implements caching, batch processing, and memory monitoring for analytics system
"""
import json
import time
import logging
import psutil
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from collections import OrderedDict
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LRUCache:
    """Least Recently Used (LRU) cache with size limit"""
    
    def __init__(self, max_size_mb: int = 100, ttl_seconds: int = 300):
        """
        Initialize LRU cache
        
        Args:
            max_size_mb: Maximum cache size in megabytes
            ttl_seconds: Time-to-live for cache entries in seconds
        """
        self.max_size_bytes = max_size_mb * 1024 * 1024
        self.ttl_seconds = ttl_seconds
        self.cache = OrderedDict()
        self.timestamps = {}
        self.current_size = 0
        
    def _estimate_size(self, value: Any) -> int:
        """Estimate size of value in bytes"""
        if isinstance(value, (str, bytes)):
            return len(value)
        elif isinstance(value, (int, float)):
            return 8
        elif isinstance(value, dict):
            return sum(self._estimate_size(k) + self._estimate_size(v) 
                      for k, v in value.items())
        elif isinstance(value, (list, tuple)):
            return sum(self._estimate_size(item) for item in value)
        elif isinstance(value, np.ndarray):
            return value.nbytes
        else:
            # Fallback: use string representation length
            return len(str(value))
    
    def _is_expired(self, key: str) -> bool:
        """Check if cache entry has expired"""
        if key not in self.timestamps:
            return True
        
        age = time.time() - self.timestamps[key]
        return age > self.ttl_seconds
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found or expired
        """
        if key not in self.cache:
            return None
        
        # Check if expired
        if self._is_expired(key):
            self.remove(key)
            return None
        
        # Move to end (most recently used)
        self.cache.move_to_end(key)
        return self.cache[key]
    
    def put(self, key: str, value: Any) -> bool:
        """
        Put value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            
        Returns:
            True if successfully cached, False otherwise
        """
        # Estimate size
        value_size = self._estimate_size(value)
        
        # Check if value is too large for cache
        if value_size > self.max_size_bytes:
            logger.warning(f"Value too large for cache: {value_size} bytes")
            return False
        
        # Remove existing entry if present
        if key in self.cache:
            self.remove(key)
        
        # Evict entries until there's space
        while self.current_size + value_size > self.max_size_bytes and self.cache:
            self._evict_oldest()
        
        # Add new entry
        self.cache[key] = value
        self.timestamps[key] = time.time()
        self.current_size += value_size
        
        return True
    
    def remove(self, key: str):
        """Remove entry from cache"""
        if key in self.cache:
            value = self.cache.pop(key)
            self.timestamps.pop(key, None)
            self.current_size -= self._estimate_size(value)
    
    def _evict_oldest(self):
        """Evict oldest (least recently used) entry"""
        if self.cache:
            key, value = self.cache.popitem(last=False)
            self.timestamps.pop(key, None)
            self.current_size -= self._estimate_size(value)
    
    def clear(self):
        """Clear all cache entries"""
        self.cache.clear()
        self.timestamps.clear()
        self.current_size = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        return {
            'entries': len(self.cache),
            'size_mb': self.current_size / (1024 * 1024),
            'max_size_mb': self.max_size_bytes / (1024 * 1024),
            'utilization': self.current_size / self.max_size_bytes if self.max_size_bytes > 0 else 0
        }


class BatchProcessor:
    """Batch processor for database operations"""
    
    def __init__(self, batch_size: int = 10, timeout_seconds: float = 1.0):
        """
        Initialize batch processor
        
        Args:
            batch_size: Maximum number of items per batch
            timeout_seconds: Maximum time to wait before flushing batch
        """
        self.batch_size = batch_size
        self.timeout_seconds = timeout_seconds
        self.batch = []
        self.last_flush_time = time.time()
        
    def add(self, item: Any) -> bool:
        """
        Add item to batch
        
        Args:
            item: Item to add
            
        Returns:
            True if batch should be flushed, False otherwise
        """
        self.batch.append(item)
        
        # Check if batch is full or timeout reached
        should_flush = (
            len(self.batch) >= self.batch_size or
            time.time() - self.last_flush_time >= self.timeout_seconds
        )
        
        return should_flush
    
    def get_batch(self) -> List[Any]:
        """
        Get current batch and reset
        
        Returns:
            List of batched items
        """
        batch = self.batch
        self.batch = []
        self.last_flush_time = time.time()
        return batch
    
    def is_empty(self) -> bool:
        """Check if batch is empty"""
        return len(self.batch) == 0
    
    def size(self) -> int:
        """Get current batch size"""
        return len(self.batch)


class MemoryMonitor:
    """Memory usage monitor"""
    
    def __init__(self, max_memory_mb: int = 2048, warning_threshold: float = 0.8):
        """
        Initialize memory monitor
        
        Args:
            max_memory_mb: Maximum allowed memory in megabytes
            warning_threshold: Threshold (0-1) for warning alerts
        """
        self.max_memory_bytes = max_memory_mb * 1024 * 1024
        self.warning_threshold = warning_threshold
        self.process = psutil.Process()
        
    def get_memory_usage(self) -> Dict[str, Any]:
        """
        Get current memory usage
        
        Returns:
            Dictionary with memory usage statistics
        """
        mem_info = self.process.memory_info()
        
        return {
            'rss_mb': mem_info.rss / (1024 * 1024),
            'vms_mb': mem_info.vms / (1024 * 1024),
            'percent': self.process.memory_percent(),
            'max_mb': self.max_memory_bytes / (1024 * 1024),
            'utilization': mem_info.rss / self.max_memory_bytes if self.max_memory_bytes > 0 else 0
        }
    
    def is_over_threshold(self) -> bool:
        """Check if memory usage is over warning threshold"""
        usage = self.get_memory_usage()
        return usage['utilization'] > self.warning_threshold
    
    def is_over_limit(self) -> bool:
        """Check if memory usage exceeds maximum limit"""
        usage = self.get_memory_usage()
        return usage['utilization'] > 1.0


class PerformanceOptimizer:
    """Main performance optimizer coordinating caching, batching, and monitoring"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize performance optimizer
        
        Args:
            config: Configuration dictionary (uses defaults if None)
        """
        # Load configuration
        if config is None:
            config = self._load_default_config()
        
        self.config = config
        
        # Initialize components
        cache_config = config.get('performance', {})
        self.query_cache = LRUCache(
            max_size_mb=cache_config.get('cache_size_mb', 100),
            ttl_seconds=cache_config.get('cache_ttl_seconds', 300)
        )
        
        processing_config = config.get('processing', {})
        self.batch_processor = BatchProcessor(
            batch_size=processing_config.get('batch_size', 10),
            timeout_seconds=processing_config.get('batch_timeout_seconds', 1.0)
        )
        
        self.memory_monitor = MemoryMonitor(
            max_memory_mb=cache_config.get('max_memory_mb', 2048),
            warning_threshold=0.8
        )
        
        # Statistics
        self.stats = {
            'cache_hits': 0,
            'cache_misses': 0,
            'batches_flushed': 0,
            'memory_warnings': 0
        }
        
        logger.info("✓ Performance optimizer initialized")
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration"""
        config_path = Path("config.json")
        
        if config_path.exists():
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    return config.get('analytics', {})
            except Exception as e:
                logger.warning(f"Failed to load config.json: {e}")
        
        # Return default configuration
        return {
            'processing': {
                'batch_size': 10,
                'batch_timeout_seconds': 1.0
            },
            'performance': {
                'cache_size_mb': 100,
                'cache_ttl_seconds': 300,
                'max_memory_mb': 2048
            }
        }
    
    def cache_query_result(self, query_key: str, result: Any) -> bool:
        """
        Cache query result
        
        Args:
            query_key: Unique query identifier
            result: Query result to cache
            
        Returns:
            True if successfully cached
        """
        return self.query_cache.put(query_key, result)
    
    def get_cached_query(self, query_key: str) -> Optional[Any]:
        """
        Get cached query result
        
        Args:
            query_key: Unique query identifier
            
        Returns:
            Cached result or None if not found
        """
        result = self.query_cache.get(query_key)
        
        if result is not None:
            self.stats['cache_hits'] += 1
        else:
            self.stats['cache_misses'] += 1
        
        return result
    
    def add_to_batch(self, item: Any) -> Tuple[bool, List[Any]]:
        """
        Add item to batch processor
        
        Args:
            item: Item to add to batch
            
        Returns:
            Tuple of (should_flush, batch_items)
        """
        should_flush = self.batch_processor.add(item)
        
        if should_flush:
            batch = self.batch_processor.get_batch()
            self.stats['batches_flushed'] += 1
            return True, batch
        
        return False, []
    
    def flush_batch(self) -> List[Any]:
        """
        Force flush current batch
        
        Returns:
            List of batched items
        """
        if not self.batch_processor.is_empty():
            batch = self.batch_processor.get_batch()
            self.stats['batches_flushed'] += 1
            return batch
        return []
    
    def check_memory(self) -> Dict[str, Any]:
        """
        Check memory usage and return status
        
        Returns:
            Dictionary with memory status
        """
        usage = self.memory_monitor.get_memory_usage()
        
        status = {
            'usage': usage,
            'warning': False,
            'critical': False,
            'action_required': None
        }
        
        if self.memory_monitor.is_over_limit():
            status['critical'] = True
            status['action_required'] = 'reduce_cache'
            logger.error(f"CRITICAL: Memory usage exceeds limit: {usage['rss_mb']:.1f}MB")
        elif self.memory_monitor.is_over_threshold():
            status['warning'] = True
            status['action_required'] = 'clear_cache'
            self.stats['memory_warnings'] += 1
            logger.warning(f"WARNING: Memory usage high: {usage['rss_mb']:.1f}MB")
        
        return status
    
    def reduce_memory_usage(self):
        """Reduce memory usage by clearing caches"""
        logger.info("Reducing memory usage...")
        
        # Clear query cache
        cache_stats_before = self.query_cache.get_stats()
        self.query_cache.clear()
        
        logger.info(f"✓ Cleared query cache: freed {cache_stats_before['size_mb']:.1f}MB")
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get performance statistics
        
        Returns:
            Dictionary with performance statistics
        """
        return {
            'cache': self.query_cache.get_stats(),
            'cache_hits': self.stats['cache_hits'],
            'cache_misses': self.stats['cache_misses'],
            'cache_hit_rate': (
                self.stats['cache_hits'] / (self.stats['cache_hits'] + self.stats['cache_misses'])
                if (self.stats['cache_hits'] + self.stats['cache_misses']) > 0 else 0
            ),
            'batches_flushed': self.stats['batches_flushed'],
            'batch_size': self.batch_processor.size(),
            'memory': self.memory_monitor.get_memory_usage(),
            'memory_warnings': self.stats['memory_warnings']
        }
    
    def generate_cache_key(self, operation: str, **params) -> str:
        """
        Generate cache key from operation and parameters
        
        Args:
            operation: Operation name
            **params: Operation parameters
            
        Returns:
            Cache key string
        """
        # Sort parameters for consistent keys
        param_str = '_'.join(f"{k}={v}" for k, v in sorted(params.items()))
        return f"{operation}_{param_str}"


if __name__ == "__main__":
    # Test performance optimizer
    print("Testing Performance Optimizer...")
    
    optimizer = PerformanceOptimizer()
    
    # Test caching
    print("\n1. Testing query caching...")
    query_key = optimizer.generate_cache_key('query_frames', start='2024-01-01', end='2024-01-02')
    test_data = {'frames': [1, 2, 3, 4, 5]}
    
    optimizer.cache_query_result(query_key, test_data)
    cached = optimizer.get_cached_query(query_key)
    print(f"✓ Cache test: {'PASS' if cached == test_data else 'FAIL'}")
    
    # Test batch processing
    print("\n2. Testing batch processing...")
    for i in range(15):
        should_flush, batch = optimizer.add_to_batch(f"item_{i}")
        if should_flush:
            print(f"✓ Batch flushed with {len(batch)} items")
    
    # Test memory monitoring
    print("\n3. Testing memory monitoring...")
    memory_status = optimizer.check_memory()
    print(f"✓ Memory usage: {memory_status['usage']['rss_mb']:.1f}MB")
    print(f"  Warning: {memory_status['warning']}")
    print(f"  Critical: {memory_status['critical']}")
    
    # Get statistics
    print("\n4. Performance statistics:")
    stats = optimizer.get_statistics()
    print(f"  Cache entries: {stats['cache']['entries']}")
    print(f"  Cache size: {stats['cache']['size_mb']:.2f}MB")
    print(f"  Cache hit rate: {stats['cache_hit_rate']:.1%}")
    print(f"  Batches flushed: {stats['batches_flushed']}")
    print(f"  Memory usage: {stats['memory']['rss_mb']:.1f}MB")
    
    print("\n✓ Performance optimizer test complete")
