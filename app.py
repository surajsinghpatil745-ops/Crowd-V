"""
Crowd Intelligence System - Web Backend API
Flask server that connects the HTML/CSS/JS frontend to the Python backend
"""

import cv2
import json
import time
import threading
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, Response, jsonify, request, send_from_directory
from flask_cors import CORS
import numpy as np

# Import system modules
from crowd_intel.modules.video_source import VideoSource
from crowd_intel.modules.detector import PersonDetector, CrowdAnalyzer
from crowd_intel.modules.weapon_detector import WeaponDetector
from crowd_intel.modules.alert_manager import CrowdAlertManager, WeaponAlertManager
from crowd_intel.modules.analytics_engine import AnalyticsEngine
from crowd_intel.modules.analytics_database import AnalyticsDatabase
from crowd_intel.modules.flow_analyzer import FlowPatternAnalyzer
from crowd_intel.modules.trend_reporter import TrendReporter

# Initialize Flask app
app = Flask(__name__, static_folder='.', static_url_path='')
CORS(app)  # Enable CORS for all routes

# Global system state
system_state = {
    'running': False,
    'paused': False,
    'camera_source': 'local',
    'camera_id': 0,
    'ip_camera_url': '',
    'show_detections': True,
    'show_weapons': True,
    'current_frame': None,
    'stats': {
        'current_count': 0,
        'total_detections': 0,
        'peak_count': 0,
        'crowd_alerts': 0,
        'weapon_alerts': 0,
        'fps': 0
    },
    'alerts': [],
    'config': {},
    'camera_presets': {'presets': []}
}

# System components
components = {
    'video_source': None,
    'person_detector': None,
    'weapon_detector': None,
    'crowd_analyzer': None,
    'crowd_alert_manager': None,
    'weapon_alert_manager': None,
    'analytics_engine': None,
    'analytics_database': None,
    'flow_analyzer': None,
    'trend_reporter': None
}

# Thread lock for thread-safe operations
state_lock = threading.Lock()


def load_config():
    """Load configuration from config.json"""
    config_path = Path("config.json")
    if config_path.exists():
        with open(config_path) as f:
            return json.load(f)
    return {}


def load_camera_presets():
    """Load camera presets from camera_presets.json"""
    presets_path = Path("camera_presets.json")
    if presets_path.exists():
        try:
            with open(presets_path) as f:
                return json.load(f)
        except:
            pass
    
    # Default presets
    return {
        "presets": [
            {
                "name": "Phone Camera - Living Room",
                "type": "ip",
                "url": "http://192.168.1.100:8080/video"
            },
            {
                "name": "Phone Camera - Bedroom",
                "type": "ip",
                "url": "http://192.168.1.101:8080/video"
            },
            {
                "name": "Phone Camera - Office",
                "type": "ip",
                "url": "http://192.168.1.102:8080/video"
            }
        ]
    }


def save_camera_presets():
    """Save camera presets to file"""
    presets_path = Path("camera_presets.json")
    try:
        with open(presets_path, 'w') as f:
            json.dump(system_state['camera_presets'], f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving presets: {e}")
        return False


def add_alert(message, level='info'):
    """Add alert to the alert log"""
    with state_lock:
        timestamp = datetime.now().strftime("%H:%M:%S")
        alert = {
            'timestamp': timestamp,
            'message': message,
            'level': level
        }
        system_state['alerts'].insert(0, alert)
        
        # Keep only last 50 alerts
        if len(system_state['alerts']) > 50:
            system_state['alerts'] = system_state['alerts'][:50]


def process_loop():
    """Main processing loop for video analysis"""
    print("Processing loop started...")
    fps_counter = 0
    fps_start = time.time()
    
    while system_state['running']:
        if system_state['paused']:
            time.sleep(0.1)
            continue
        
        try:
            # Read frame from camera
            ret, frame = components['video_source'].read()
            if not ret or frame is None:
                time.sleep(0.01)
                continue
            
            # Make a copy for processing
            display_frame = frame.copy()
            person_count = 0
            detections_list = []
            
            # Person detection
            if system_state['show_detections'] and components['person_detector']:
                detections, annotated = components['person_detector'].detect(frame, return_annotated=True)
                if annotated is not None:
                    display_frame = annotated
                person_count = len(detections)
                detections_list = detections
                
                # Update statistics
                with state_lock:
                    system_state['stats']['current_count'] = person_count
                    system_state['stats']['total_detections'] += person_count
                    system_state['stats']['peak_count'] = max(
                        system_state['stats']['peak_count'], 
                        person_count
                    )
                
                # Crowd analysis
                if detections:
                    status = components['crowd_analyzer'].analyze(detections)
                    if status['level'] in [1, 2]:
                        alert = components['crowd_alert_manager'].check_alert(
                            person_count,
                            'warning' if status['level'] == 1 else 'critical'
                        )
                        if alert:
                            with state_lock:
                                system_state['stats']['crowd_alerts'] += 1
                            add_alert(f"Crowd Alert: {person_count} people", "warning")
            
            # Weapon detection
            if system_state['show_weapons'] and components['weapon_detector']:
                weapon_detections, _ = components['weapon_detector'].detect(frame, return_annotated=False)
                if weapon_detections:
                    with state_lock:
                        system_state['stats']['weapon_alerts'] += 1
                    add_alert("⚠ WEAPON DETECTED!", "danger")
            
            # Store frame for display
            if isinstance(display_frame, np.ndarray):
                with state_lock:
                    system_state['current_frame'] = display_frame
            
            # Calculate FPS
            fps_counter += 1
            if time.time() - fps_start >= 1.0:
                with state_lock:
                    system_state['stats']['fps'] = fps_counter
                fps_counter = 0
                fps_start = time.time()
            
            time.sleep(0.01)
            
        except Exception as e:
            print(f"Error in process loop: {e}")
            import traceback
            traceback.print_exc()
            time.sleep(0.1)


def generate_video_feed():
    """Generate video feed for streaming"""
    while True:
        if system_state['current_frame'] is not None:
            with state_lock:
                frame = system_state['current_frame'].copy()
            
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            if ret:
                frame_bytes = buffer.tobytes()
                
                # Yield frame in multipart format
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        else:
            time.sleep(0.1)


# ============================================================================
# ROUTES
# ============================================================================

@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('.', 'index.html')


@app.route('/styles.css')
def styles():
    """Serve CSS file"""
    return send_from_directory('.', 'styles.css')


@app.route('/script.js')
def script():
    """Serve JavaScript file"""
    return send_from_directory('.', 'script.js')


@app.route('/api/status')
def get_status():
    """Get current system status"""
    with state_lock:
        return jsonify({
            'running': system_state['running'],
            'paused': system_state['paused'],
            'camera_source': system_state['camera_source'],
            'camera_id': system_state['camera_id'],
            'ip_camera_url': system_state['ip_camera_url'],
            'show_detections': system_state['show_detections'],
            'show_weapons': system_state['show_weapons']
        })


@app.route('/api/stats')
def get_stats():
    """Get current statistics"""
    with state_lock:
        return jsonify(system_state['stats'])


@app.route('/api/alerts')
def get_alerts():
    """Get recent alerts"""
    with state_lock:
        return jsonify(system_state['alerts'])


@app.route('/api/camera/presets')
def get_camera_presets():
    """Get camera presets"""
    with state_lock:
        return jsonify(system_state['camera_presets'])


@app.route('/api/camera/presets', methods=['POST'])
def add_camera_preset():
    """Add a new camera preset"""
    data = request.json
    
    if not data or 'name' not in data or 'url' not in data:
        return jsonify({'error': 'Invalid preset data'}), 400
    
    new_preset = {
        'name': data['name'],
        'type': 'ip',
        'url': data['url']
    }
    
    with state_lock:
        system_state['camera_presets']['presets'].append(new_preset)
    
    save_camera_presets()
    add_alert(f"Preset saved: {data['name']}", "success")
    
    return jsonify({'success': True, 'preset': new_preset})


@app.route('/api/camera/set', methods=['POST'])
def set_camera():
    """Set camera source"""
    data = request.json
    
    if system_state['running']:
        return jsonify({'error': 'Stop system before changing camera'}), 400
    
    camera_type = data.get('type', 'local')
    
    with state_lock:
        if camera_type == 'local':
            system_state['camera_source'] = 'local'
            system_state['camera_id'] = data.get('camera_id', 0)
            system_state['ip_camera_url'] = ''
            add_alert(f"Camera set to: Local Camera {system_state['camera_id']}", "success")
        elif camera_type == 'ip':
            url = data.get('url', '').strip()
            if not url:
                return jsonify({'error': 'Invalid URL'}), 400
            
            system_state['camera_source'] = 'ip'
            system_state['ip_camera_url'] = url
            system_state['camera_id'] = 0
            add_alert("Camera set to: IP Camera", "success")
    
    return jsonify({'success': True})


@app.route('/api/system/start', methods=['POST'])
def start_system():
    """Start the surveillance system"""
    if system_state['running']:
        return jsonify({'error': 'System already running'}), 400
    
    try:
        print("\n" + "="*70)
        print("STARTING SYSTEM...")
        print("="*70)
        
        add_alert("Initializing system...", "info")
        
        # Initialize video source
        print("1. Initializing camera...")
        if system_state['camera_source'] == 'local':
            camera_id = system_state['camera_id']
            resolution = (640, 480)  # Increased from 320x240
            print(f"   Using local camera {camera_id}")
            components['video_source'] = VideoSource(camera_id, resolution)
        else:
            ip_url = system_state['ip_camera_url']
            if not ip_url:
                raise Exception("No IP camera URL configured")
            print(f"   Using IP camera: {ip_url}")
            resolution = (640, 480)  # Increased from 320x240
            components['video_source'] = VideoSource(ip_url, resolution)
        
        if not components['video_source'].start():
            raise Exception("Failed to start camera")
        print("   ✓ Camera started")
        
        # Initialize person detector
        print("2. Loading person detector...")
        config = system_state['config']
        
        # Get detection config with safe defaults
        detection_config = config.get('detection', {})
        model_path = detection_config.get('model', 'yolov8n.pt')
        confidence = detection_config.get('confidence_threshold', 0.5)
        use_gpu = detection_config.get('use_gpu', False)
        
        print(f"   Model: {model_path}, Confidence: {confidence}, GPU: {use_gpu}")
        
        components['person_detector'] = PersonDetector(model_path, confidence, use_gpu)
        components['person_detector'].load_model()
        print("   ✓ Person detector loaded")
        
        # Initialize weapon detector
        print("3. Loading weapon detector...")
        components['weapon_detector'] = WeaponDetector(model_path, confidence, use_gpu)
        components['weapon_detector'].load_model()
        print("   ✓ Weapon detector loaded")
        
        # Initialize crowd analyzer
        print("4. Initializing crowd analyzer...")
        
        # Get crowd limits with safe defaults
        alerts_config = config.get('alerts', {})
        crowd_limits = config.get('crowd_limits', {})
        
        safe_limit = crowd_limits.get('safe', 5)
        warning_limit = crowd_limits.get('warning', 10)
        
        print(f"   Safe limit: {safe_limit}, Warning limit: {warning_limit}")
        
        components['crowd_analyzer'] = CrowdAnalyzer(
            safe_limit=safe_limit,
            warning_limit=warning_limit
        )
        print("   ✓ Crowd analyzer ready")
        
        # Initialize alert managers
        print("5. Initializing alert managers...")
        components['crowd_alert_manager'] = CrowdAlertManager()
        components['weapon_alert_manager'] = WeaponAlertManager()
        print("   ✓ Alert managers ready")
        
        # Initialize analytics components
        print("6. Initializing analytics engine...")
        
        # Get camera resolution with safe defaults
        cameras_config = config.get('cameras', {})
        camera_resolution = cameras_config.get('default_resolution', [640, 480])  # Increased from 320x240
        frame_shape = (camera_resolution[1], camera_resolution[0])  # (height, width)
        
        print(f"   Frame shape: {frame_shape}")
        
        components['analytics_engine'] = AnalyticsEngine(frame_shape=frame_shape)
        print("   ✓ Analytics engine ready")
        
        print("7. Initializing analytics database...")
        
        # Get database path with safe default
        analytics_config = config.get('analytics', {})
        database_config = analytics_config.get('database', {})
        db_path = database_config.get('path', 'database/analytics.db')
        
        print(f"   Database path: {db_path}")
        
        components['analytics_database'] = AnalyticsDatabase(db_path=db_path)
        print("   ✓ Analytics database ready")
        
        print("8. Initializing flow analyzer...")
        components['flow_analyzer'] = FlowPatternAnalyzer()
        print("   ✓ Flow analyzer ready")
        
        print("9. Initializing trend reporter...")
        components['trend_reporter'] = TrendReporter(components['analytics_database'])
        print("   ✓ Trend reporter ready")
        
        # Update state
        with state_lock:
            system_state['running'] = True
            system_state['paused'] = False
        
        add_alert("System started successfully", "success")
        
        print("\n" + "="*70)
        print("✓ SYSTEM RUNNING")
        print("="*70 + "\n")
        
        # Start processing thread
        threading.Thread(target=process_loop, daemon=True).start()
        
        return jsonify({'success': True})
        
    except Exception as e:
        error_msg = f"Error starting system: {str(e)}"
        print(f"\n✗ {error_msg}")
        import traceback
        traceback.print_exc()
        add_alert(error_msg, "danger")
        return jsonify({'error': error_msg}), 500


@app.route('/api/system/stop', methods=['POST'])
def stop_system():
    """Stop the surveillance system"""
    print("\nStopping system...")
    
    with state_lock:
        system_state['running'] = False
        system_state['paused'] = False
    
    if components['video_source']:
        components['video_source'].stop()
    
    add_alert("System stopped", "info")
    print("✓ System stopped\n")
    
    return jsonify({'success': True})


@app.route('/api/system/pause', methods=['POST'])
def toggle_pause():
    """Toggle pause state"""
    with state_lock:
        system_state['paused'] = not system_state['paused']
        paused = system_state['paused']
    
    if paused:
        add_alert("System paused", "warning")
        print("⏸ System paused")
    else:
        add_alert("System resumed", "success")
        print("▶ System resumed")
    
    return jsonify({'success': True, 'paused': paused})


@app.route('/api/detection/toggle', methods=['POST'])
def toggle_detection():
    """Toggle detection options"""
    data = request.json
    detection_type = data.get('type')
    enabled = data.get('enabled', True)
    
    with state_lock:
        if detection_type == 'person':
            system_state['show_detections'] = enabled
            add_alert(
                f"Person detection {'enabled' if enabled else 'disabled'}", 
                "info"
            )
        elif detection_type == 'weapon':
            system_state['show_weapons'] = enabled
            add_alert(
                f"Weapon detection {'enabled' if enabled else 'disabled'}", 
                "info"
            )
    
    return jsonify({'success': True})


@app.route('/api/video/feed')
def video_feed():
    """Video streaming route"""
    return Response(
        generate_video_feed(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/api/screenshot', methods=['POST'])
def take_screenshot():
    """Take a screenshot"""
    if system_state['current_frame'] is None:
        return jsonify({'error': 'No frame available'}), 400
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"screenshot_{timestamp}.jpg"
    filepath = Path("screenshots") / filename
    
    # Create screenshots directory
    Path("screenshots").mkdir(exist_ok=True)
    
    with state_lock:
        frame = system_state['current_frame'].copy()
    
    cv2.imwrite(str(filepath), frame)
    
    add_alert(f"Screenshot saved: {filename}", "success")
    print(f"✓ Screenshot saved: {filepath}")
    
    return jsonify({'success': True, 'filename': filename})


@app.route('/api/analytics/dashboard')
def open_dashboard():
    """Open analytics dashboard"""
    add_alert("Opening analytics dashboard...", "info")
    return jsonify({
        'success': True,
        'url': 'http://localhost:8501'
    })


# ============================================================================
# MAIN
# ============================================================================

def main():
    """Main entry point"""
    print("=" * 70)
    print("CROWD INTELLIGENCE SYSTEM - WEB BACKEND API")
    print("=" * 70)
    print()
    
    # Load configuration
    system_state['config'] = load_config()
    system_state['camera_presets'] = load_camera_presets()
    
    print("✓ Configuration loaded")
    print("✓ Camera presets loaded")
    print()
    print("Starting Flask server...")
    print("Access the web interface at: http://localhost:5000")
    print()
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)


if __name__ == "__main__":
    main()
