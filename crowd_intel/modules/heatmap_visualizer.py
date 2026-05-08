"""
Heatmap Visualizer Module
Generates visual heatmaps showing crowd density distribution over time and space
"""
import numpy as np
import cv2
from typing import Tuple, Optional, List
from datetime import datetime
from scipy.ndimage import gaussian_filter
import matplotlib
import matplotlib.pyplot as plt
from matplotlib import cm
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Use non-interactive backend for matplotlib
matplotlib.use('Agg')


class HeatmapVisualizer:
    """Generates crowd density heatmaps"""
    
    # Supported color schemes
    SUPPORTED_COLORMAPS = ['hot', 'jet', 'viridis', 'plasma', 'inferno', 'magma', 'coolwarm']
    
    def __init__(self, default_colormap: str = 'hot'):
        """
        Initialize heatmap visualizer
        
        Args:
            default_colormap: Default color scheme to use ('hot', 'jet', 'viridis', etc.)
        """
        if default_colormap not in self.SUPPORTED_COLORMAPS:
            logger.warning(f"Unsupported colormap '{default_colormap}', using 'hot' instead")
            default_colormap = 'hot'
        
        self.default_colormap = default_colormap
        logger.info(f"✓ Heatmap Visualizer initialized with colormap: {default_colormap}")
    
    def generate_heatmap(self, density_data: np.ndarray, 
                        frame_shape: Tuple[int, int], 
                        colormap: str = None,
                        apply_smoothing: bool = True,
                        sigma: float = 1.5) -> np.ndarray:
        """
        Generate heatmap visualization from density data
        
        Args:
            density_data: 2D numpy array of density values (normalized 0-1)
            frame_shape: (height, width) of target frame
            colormap: Color scheme to use ('hot', 'jet', 'viridis', etc.)
            apply_smoothing: Whether to apply Gaussian smoothing
            sigma: Gaussian smoothing sigma value
            
        Returns:
            RGB heatmap image as numpy array with shape (height, width, 3)
            
        Validates:
            - Requirements 4.1, 4.2, 4.3, 4.5
            - Property 2: Spatial Density Grid Shape
            - Property 3: Spatial Density Normalization
            - Property 25: Heatmap Color Mapping
        """
        # Use default colormap if not specified
        if colormap is None:
            colormap = self.default_colormap
        
        # Validate colormap
        if colormap not in self.SUPPORTED_COLORMAPS:
            logger.warning(f"Unsupported colormap '{colormap}', using default '{self.default_colormap}'")
            colormap = self.default_colormap
        
        # Validate density_data
        if not isinstance(density_data, np.ndarray):
            raise ValueError("density_data must be a numpy array")
        
        if density_data.ndim != 2:
            raise ValueError(f"density_data must be 2D, got shape {density_data.shape}")
        
        # Apply Gaussian smoothing if requested
        if apply_smoothing:
            density_data = gaussian_filter(density_data, sigma=sigma)
            
            # Re-normalize after smoothing
            max_val = np.max(density_data)
            if max_val > 0:
                density_data = density_data / max_val
        
        # Ensure values are in [0, 1] range
        density_data = np.clip(density_data, 0.0, 1.0)
        
        # Resize density grid to match frame shape
        frame_height, frame_width = frame_shape
        density_resized = cv2.resize(density_data, (frame_width, frame_height), 
                                    interpolation=cv2.INTER_LINEAR)
        
        # Apply colormap
        # Get matplotlib colormap (use newer API to avoid deprecation warning)
        try:
            cmap = matplotlib.colormaps.get_cmap(colormap)
        except AttributeError:
            # Fallback for older matplotlib versions
            cmap = cm.get_cmap(colormap)
        
        # Apply colormap to density values (returns RGBA)
        heatmap_rgba = cmap(density_resized)
        
        # Convert to RGB (0-255 range)
        heatmap_rgb = (heatmap_rgba[:, :, :3] * 255).astype(np.uint8)
        
        # Convert RGB to BGR for OpenCV
        heatmap_bgr = cv2.cvtColor(heatmap_rgb, cv2.COLOR_RGB2BGR)
        
        return heatmap_bgr
    
    def overlay_on_frame(self, heatmap: np.ndarray, 
                        background: np.ndarray, 
                        alpha: float = 0.6) -> np.ndarray:
        """
        Overlay heatmap on background image with transparency
        
        Args:
            heatmap: RGB/BGR heatmap image
            background: RGB/BGR background image
            alpha: Transparency of heatmap (0.0 = transparent, 1.0 = opaque)
            
        Returns:
            Blended image as numpy array
            
        Validates:
            - Requirements 4.4
        """
        # Validate inputs
        if not isinstance(heatmap, np.ndarray) or not isinstance(background, np.ndarray):
            raise ValueError("heatmap and background must be numpy arrays")
        
        if heatmap.shape != background.shape:
            # Resize heatmap to match background
            background_height, background_width = background.shape[:2]
            heatmap = cv2.resize(heatmap, (background_width, background_height))
        
        # Validate alpha
        alpha = np.clip(alpha, 0.0, 1.0)
        
        # Blend images
        blended = cv2.addWeighted(background, 1 - alpha, heatmap, alpha, 0)
        
        return blended
    
    def create_temporal_heatmap(self, time_series_data: List[np.ndarray], 
                               timestamps: List[datetime],
                               frame_shape: Tuple[int, int],
                               colormap: str = None) -> List[np.ndarray]:
        """
        Create sequence of heatmaps over time for animation
        
        Args:
            time_series_data: List of density grids over time
            timestamps: List of timestamps for each density grid
            frame_shape: (height, width) of target frame
            colormap: Color scheme to use
            
        Returns:
            List of heatmap images with timestamps overlaid
            
        Validates:
            - Requirements 17.1, 17.2, 17.3, 17.4
            - Property 26: Temporal Heatmap Consistency
            - Property 27: Temporal Heatmap Timestamps
        """
        if len(time_series_data) != len(timestamps):
            raise ValueError("time_series_data and timestamps must have same length")
        
        if len(time_series_data) == 0:
            return []
        
        # Use default colormap if not specified
        if colormap is None:
            colormap = self.default_colormap
        
        # Find global max for consistent color scaling
        global_max = 0.0
        for density_grid in time_series_data:
            max_val = np.max(density_grid)
            if max_val > global_max:
                global_max = max_val
        
        # Generate heatmaps with consistent scaling
        heatmaps = []
        for density_grid, timestamp in zip(time_series_data, timestamps):
            # Normalize to global max for consistency
            if global_max > 0:
                normalized_density = density_grid / global_max
            else:
                normalized_density = density_grid
            
            # Generate heatmap
            heatmap = self.generate_heatmap(
                normalized_density,
                frame_shape,
                colormap=colormap,
                apply_smoothing=True
            )
            
            # Overlay timestamp
            timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M:%S')
            cv2.putText(heatmap, timestamp_str, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            heatmaps.append(heatmap)
        
        return heatmaps
    
    def export_heatmap_image(self, heatmap: np.ndarray, 
                            filepath: str, 
                            include_legend: bool = True,
                            colormap: str = None) -> bool:
        """
        Export heatmap as image file with optional legend
        
        Args:
            heatmap: BGR heatmap image from generate_heatmap()
            filepath: Output file path (should end with .png)
            include_legend: Whether to include color legend
            colormap: Color scheme used (for legend generation)
            
        Returns:
            True if export successful, False otherwise
            
        Validates:
            - Requirements 4.6
            - Property 29: File Path Validation
        """
        try:
            # Validate file path
            if not filepath:
                logger.error("Empty file path provided")
                return False
            
            # Ensure .png extension
            if not filepath.lower().endswith('.png'):
                filepath += '.png'
            
            # Validate heatmap
            if not isinstance(heatmap, np.ndarray):
                logger.error("heatmap must be a numpy array")
                return False
            
            if include_legend:
                # Create heatmap with legend
                heatmap_with_legend = self._add_legend_to_heatmap(heatmap, colormap)
                cv2.imwrite(filepath, heatmap_with_legend)
            else:
                # Save heatmap directly
                cv2.imwrite(filepath, heatmap)
            
            logger.info(f"✓ Heatmap exported to: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export heatmap: {e}")
            return False
    
    def _add_legend_to_heatmap(self, heatmap: np.ndarray, 
                               colormap: str = None) -> np.ndarray:
        """
        Add color legend to heatmap image
        
        Args:
            heatmap: BGR heatmap image
            colormap: Color scheme used
            
        Returns:
            Heatmap with legend added on the right side
        """
        # Use default colormap if not specified
        if colormap is None:
            colormap = self.default_colormap
        
        # Get heatmap dimensions
        height, width = heatmap.shape[:2]
        
        # Create legend
        legend_width = 100
        legend_height = height
        
        # Create gradient for legend
        gradient = np.linspace(1.0, 0.0, legend_height).reshape(-1, 1)
        gradient = np.repeat(gradient, legend_width, axis=1)
        
        # Apply colormap to gradient
        try:
            cmap = matplotlib.colormaps.get_cmap(colormap)
        except AttributeError:
            # Fallback for older matplotlib versions
            cmap = cm.get_cmap(colormap)
        legend_rgba = cmap(gradient)
        legend_rgb = (legend_rgba[:, :, :3] * 255).astype(np.uint8)
        legend_bgr = cv2.cvtColor(legend_rgb, cv2.COLOR_RGB2BGR)
        
        # Add border to legend
        legend_bgr = cv2.copyMakeBorder(legend_bgr, 0, 0, 2, 2, 
                                       cv2.BORDER_CONSTANT, value=(255, 255, 255))
        
        # Add labels
        cv2.putText(legend_bgr, 'High', (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(legend_bgr, 'Low', (10, legend_height - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Concatenate heatmap and legend
        heatmap_with_legend = np.hstack([heatmap, legend_bgr])
        
        return heatmap_with_legend
    
    def export_temporal_heatmap_video(self, heatmaps: List[np.ndarray],
                                     filepath: str,
                                     fps: int = 10) -> bool:
        """
        Export temporal heatmap sequence as video file
        
        Args:
            heatmaps: List of heatmap images
            filepath: Output video file path (should end with .mp4 or .avi)
            fps: Frames per second for video
            
        Returns:
            True if export successful, False otherwise
            
        Validates:
            - Requirements 17.5, 17.6
        """
        try:
            if not heatmaps:
                logger.error("Empty heatmaps list provided")
                return False
            
            # Validate fps
            fps = max(1, min(fps, 30))
            
            # Get frame dimensions from first heatmap
            height, width = heatmaps[0].shape[:2]
            
            # Determine codec and extension
            if filepath.lower().endswith('.mp4'):
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            elif filepath.lower().endswith('.avi'):
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
            else:
                # Default to mp4
                filepath += '.mp4'
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            
            # Create video writer
            video_writer = cv2.VideoWriter(filepath, fourcc, fps, (width, height))
            
            if not video_writer.isOpened():
                logger.error("Failed to open video writer")
                return False
            
            # Write frames
            for heatmap in heatmaps:
                video_writer.write(heatmap)
            
            # Release video writer
            video_writer.release()
            
            logger.info(f"✓ Temporal heatmap video exported to: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export temporal heatmap video: {e}")
            return False
    
    def get_supported_colormaps(self) -> List[str]:
        """
        Get list of supported color schemes
        
        Returns:
            List of colormap names
        """
        return self.SUPPORTED_COLORMAPS.copy()


if __name__ == "__main__":
    # Test heatmap visualizer
    print("Testing Heatmap Visualizer...")
    
    # Initialize visualizer
    visualizer = HeatmapVisualizer(default_colormap='hot')
    
    # Create mock density data
    density_data = np.random.rand(24, 32)
    
    # Apply some structure (simulate crowd hotspots)
    density_data[10:15, 15:20] = 0.9
    density_data[5:8, 8:12] = 0.7
    
    # Normalize
    density_data = density_data / np.max(density_data)
    
    print(f"✓ Created mock density data: shape={density_data.shape}")
    
    # Test 1: Generate heatmap with different colormaps
    for colormap in ['hot', 'jet', 'viridis']:
        heatmap = visualizer.generate_heatmap(
            density_data,
            frame_shape=(480, 640),
            colormap=colormap
        )
        print(f"✓ Generated heatmap with '{colormap}' colormap: shape={heatmap.shape}")
    
    # Test 2: Overlay on background
    background = np.zeros((480, 640, 3), dtype=np.uint8)
    background[:] = (50, 50, 50)  # Gray background
    
    heatmap = visualizer.generate_heatmap(density_data, (480, 640))
    overlaid = visualizer.overlay_on_frame(heatmap, background, alpha=0.6)
    print(f"✓ Overlaid heatmap on background: shape={overlaid.shape}")
    
    # Test 3: Export heatmap
    import tempfile
    import os
    
    with tempfile.TemporaryDirectory() as tmpdir:
        filepath = os.path.join(tmpdir, 'test_heatmap.png')
        success = visualizer.export_heatmap_image(heatmap, filepath, include_legend=True)
        
        if success and os.path.exists(filepath):
            print(f"✓ Exported heatmap with legend: {filepath}")
        else:
            print("✗ Failed to export heatmap")
    
    # Test 4: Temporal heatmap
    time_series_data = []
    timestamps = []
    
    for i in range(5):
        # Create evolving density pattern
        density = np.random.rand(24, 32) * 0.5
        density[10+i:15+i, 15:20] = 0.9
        time_series_data.append(density)
        timestamps.append(datetime.now())
    
    temporal_heatmaps = visualizer.create_temporal_heatmap(
        time_series_data,
        timestamps,
        frame_shape=(480, 640),
        colormap='hot'
    )
    print(f"✓ Created temporal heatmap sequence: {len(temporal_heatmaps)} frames")
    
    # Test 5: Export temporal heatmap video
    with tempfile.TemporaryDirectory() as tmpdir:
        video_path = os.path.join(tmpdir, 'test_temporal_heatmap.mp4')
        success = visualizer.export_temporal_heatmap_video(
            temporal_heatmaps,
            video_path,
            fps=2
        )
        
        if success and os.path.exists(video_path):
            print(f"✓ Exported temporal heatmap video: {video_path}")
        else:
            print("✗ Failed to export temporal heatmap video")
    
    # Test 6: Get supported colormaps
    colormaps = visualizer.get_supported_colormaps()
    print(f"✓ Supported colormaps: {colormaps}")
    
    print("\n✓ Heatmap Visualizer test complete")
