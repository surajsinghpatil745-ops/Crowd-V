"""
Crowd Intelligence System - Web Interface
"""
import streamlit as st
import cv2
import json
import sys
import os
from pathlib import Path
import time
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from modules.video_source import VideoSource
from modules.detector import PersonDetector, CrowdAnalyzer
from modules.alert_manager import CrowdAlertManager


# Page configuration
st.set_page_config(
    page_title="Crowd Intelligence System",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
    }
    .alert-critical {
        background-color: #ff4b4b;
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        text-align: center;
    }
    .alert-warning {
        background-color: #ffa500;
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        text-align: center;
    }
    .alert-safe {
        background-color: #00cc00;
        color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


def load_config():
    """Load configuration"""
    config_path = Path(__file__).parent.parent / "config.json"
    with open(config_path, 'r') as f:
        return json.load(f)


def main():
    """Main application"""
    load_dotenv()
    
    # Header
    st.markdown('<div class="main-header">👥 Crowd Intelligence System</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Load config
    config = load_config()
    detection_config = config.get('detection', {})
    camera_config = config.get('cameras', {})
    alert_config = config.get('alerts', {})
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Camera selection
        camera_id = st.number_input("Camera ID", min_value=0, max_value=10, value=0)
        
        # Display settings
        st.subheader("Display Settings")
        display_scale = st.slider("Display Size", 1.0, 3.0, 2.0, 0.5)
        show_boxes = st.checkbox("Show Detection Boxes", value=True)
        
        # Detection settings
        st.subheader("Detection Settings")
        confidence = st.slider("Confidence Threshold", 0.0, 1.0, 
                              detection_config.get('confidence_threshold', 0.5), 0.05)
        
        # Crowd limits
        st.subheader("Crowd Limits")
        crowd_limits = alert_config.get('crowd_limits', {})
        safe_limit = st.number_input("Safe Limit", min_value=1, max_value=100, 
                                     value=crowd_limits.get('safe', 5))
        warning_limit = st.number_input("Warning Limit", min_value=1, max_value=100, 
                                        value=crowd_limits.get('warning', 10))
        critical_limit = st.number_input("Critical Limit", min_value=1, max_value=100, 
                                         value=crowd_limits.get('critical', 20))
        
        st.markdown("---")
        
        # Control buttons
        start_button = st.button("▶️ Start Monitoring", type="primary", use_container_width=True)
        stop_button = st.button("⏹️ Stop Monitoring", use_container_width=True)
    
    # Initialize session state
    if 'monitoring' not in st.session_state:
        st.session_state.monitoring = False
    
    if start_button:
        st.session_state.monitoring = True
    
    if stop_button:
        st.session_state.monitoring = False
        if 'video_source' in st.session_state and st.session_state.video_source:
            st.session_state.video_source.stop()
            st.session_state.video_source = None
    
    # Main content
    if not st.session_state.monitoring:
        # Welcome screen
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            st.info("👆 Click 'Start Monitoring' in the sidebar to begin")
            
            st.subheader("📊 Features")
            st.markdown("""
            - **Real-time Person Detection** using YOLO
            - **Crowd Counting** and density analysis
            - **Alert System** for crowd thresholds
            - **Live Video Feed** with annotations
            - **Statistics Dashboard** with metrics
            """)
            
            st.subheader("🎯 How to Use")
            st.markdown("""
            1. Configure camera and detection settings in the sidebar
            2. Set crowd limits (safe, warning, critical)
            3. Click 'Start Monitoring' to begin
            4. View live feed and statistics
            5. Click 'Stop Monitoring' when done
            """)
    
    else:
        # Monitoring active
        try:
            # Initialize components once
            if 'detector' not in st.session_state or st.session_state.detector is None:
                with st.spinner("Loading detection model..."):
                    model_path = detection_config.get('model', 'yolov8n.pt')
                    use_gpu = detection_config.get('use_gpu', False)
                    
                    st.session_state.detector = PersonDetector(model_path, confidence, use_gpu)
                    st.session_state.detector.load_model()
            
            # Update confidence if changed
            st.session_state.detector.confidence = confidence
            
            if 'crowd_analyzer' not in st.session_state:
                st.session_state.crowd_analyzer = CrowdAnalyzer(safe_limit, warning_limit, critical_limit)
            
            if 'alert_manager' not in st.session_state:
                st.session_state.alert_manager = CrowdAlertManager()
            
            # Create layout
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("📹 Live Feed")
                video_placeholder = st.empty()
            
            with col2:
                st.subheader("📊 Statistics")
                status_placeholder = st.empty()
                metrics_placeholder = st.empty()
                
                st.subheader("🚨 Recent Alerts")
                alerts_placeholder = st.empty()
            
            # Initialize video source once
            if 'video_source' not in st.session_state or st.session_state.video_source is None:
                resolution = tuple(camera_config.get('default_resolution', [320, 240]))
                st.session_state.video_source = VideoSource(camera_id, resolution)
                
                if not st.session_state.video_source.start():
                    st.error("❌ Failed to start camera. Please check camera ID.")
                    st.session_state.monitoring = False
                    st.stop()
            
            # Process frames continuously
            frame_count = 0
            max_frames = 300  # Process 300 frames then refresh
            
            while st.session_state.monitoring and frame_count < max_frames:
                # Read frame
                ret, frame = st.session_state.video_source.read()
                
                if not ret or frame is None:
                    st.error("❌ Failed to read from camera")
                    break
                
                frame_count += 1
                
                # Detect persons
                detections, annotated_frame = st.session_state.detector.detect(
                    frame, 
                    return_annotated=show_boxes
                )
                
                # Analyze crowd
                analysis = st.session_state.crowd_analyzer.analyze(detections)
                
                # Check for alerts every 30 frames
                if frame_count % 30 == 0:
                    st.session_state.alert_manager.check_crowd_level(analysis)
                
                # Scale frame for display
                display_frame = annotated_frame if show_boxes else frame
                display_frame = cv2.resize(
                    display_frame, 
                    None, 
                    fx=display_scale, 
                    fy=display_scale, 
                    interpolation=cv2.INTER_LINEAR
                )
                
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                
                # Display video
                video_placeholder.image(rgb_frame, channels="RGB", use_container_width=True)
                
                # Display status
                status = analysis['status']
                count = analysis['count']
                
                if status == "SAFE":
                    status_placeholder.markdown(
                        f'<div class="alert-safe">✅ SAFE - {count} persons detected</div>', 
                        unsafe_allow_html=True
                    )
                elif status == "WARNING":
                    status_placeholder.markdown(
                        f'<div class="alert-warning">⚠️ WARNING - {count} persons detected</div>', 
                        unsafe_allow_html=True
                    )
                else:
                    status_placeholder.markdown(
                        f'<div class="alert-critical">🚨 CRITICAL - {count} persons detected</div>', 
                        unsafe_allow_html=True
                    )
                
                # Display metrics
                with metrics_placeholder:
                    m1, m2 = st.columns(2)
                    with m1:
                        st.metric("👥 Person Count", count)
                        st.metric("⚡ FPS", f"{st.session_state.detector.get_fps():.1f}")
                    
                    with m2:
                        st.metric("✅ Safe Limit", safe_limit)
                        st.metric("⚠️ Warning Limit", warning_limit)
                
                # Display alerts
                recent_alerts = st.session_state.alert_manager.get_recent_alerts(60)
                
                if recent_alerts:
                    alert_text = ""
                    for alert in recent_alerts[-5:]:  # Show last 5
                        level_emoji = ['ℹ️', '⚠️', '🚨'][alert.level]
                        alert_text += f"{level_emoji} {alert.message}\n"
                    alerts_placeholder.text(alert_text)
                else:
                    alerts_placeholder.info("No recent alerts")
                
                # Small delay to prevent overwhelming
                time.sleep(0.03)  # ~30 FPS
            
            # Auto-refresh after processing frames
            if st.session_state.monitoring:
                time.sleep(0.1)
                st.rerun()
            
        except Exception as e:
            st.error(f"❌ Error: {e}")
            import traceback
            st.code(traceback.format_exc())
            st.session_state.monitoring = False
            if 'video_source' in st.session_state and st.session_state.video_source:
                st.session_state.video_source.stop()


if __name__ == "__main__":
    main()
