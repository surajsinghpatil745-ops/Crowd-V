"""
Alert Manager Module - Handles alerts and notifications
"""
import time
from datetime import datetime
from typing import List, Optional
import json
import os


class Alert:
    """Represents a single alert"""
    
    def __init__(self, alert_type: str, message: str, level: int, data: dict = None):
        """
        Create an alert
        
        Args:
            alert_type: Type of alert (crowd, zone, weapon, etc.)
            message: Alert message
            level: Alert level (0=info, 1=warning, 2=critical)
            data: Additional data
        """
        self.id = int(time.time() * 1000)  # Millisecond timestamp as ID
        self.alert_type = alert_type
        self.message = message
        self.level = level
        self.data = data or {}
        self.timestamp = datetime.now()
        self.acknowledged = False
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'type': self.alert_type,
            'message': self.message,
            'level': self.level,
            'data': self.data,
            'timestamp': self.timestamp.isoformat(),
            'acknowledged': self.acknowledged
        }
    
    def __str__(self) -> str:
        level_str = ['INFO', 'WARNING', 'CRITICAL'][self.level]
        return f"[{level_str}] {self.alert_type}: {self.message}"


class AlertManager:
    """Manages alerts and notifications"""
    
    def __init__(self, log_file: str = "database/alerts.log", max_alerts: int = 1000):
        """
        Initialize alert manager
        
        Args:
            log_file: Path to alert log file
            max_alerts: Maximum alerts to keep in memory
        """
        self.log_file = log_file
        self.max_alerts = max_alerts
        self.alerts: List[Alert] = []
        self.alert_callbacks = []
        
        # Create log directory if needed
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    def create_alert(self, alert_type: str, message: str, level: int, data: dict = None) -> Alert:
        """
        Create and register a new alert
        
        Args:
            alert_type: Type of alert
            message: Alert message
            level: Alert level (0=info, 1=warning, 2=critical)
            data: Additional data
            
        Returns:
            Created alert
        """
        alert = Alert(alert_type, message, level, data)
        
        # Add to list
        self.alerts.append(alert)
        
        # Trim if too many
        if len(self.alerts) > self.max_alerts:
            self.alerts = self.alerts[-self.max_alerts:]
        
        # Log to file
        self._log_alert(alert)
        
        # Trigger callbacks
        self._trigger_callbacks(alert)
        
        # Print to console
        print(f"🚨 {alert}")
        
        return alert
    
    def _log_alert(self, alert: Alert):
        """Log alert to file"""
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(alert.to_dict()) + '\n')
        except Exception as e:
            print(f"Error logging alert: {e}")
    
    def _trigger_callbacks(self, alert: Alert):
        """Trigger registered callbacks"""
        for callback in self.alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                print(f"Error in alert callback: {e}")
    
    def register_callback(self, callback):
        """Register a callback function for alerts"""
        self.alert_callbacks.append(callback)
    
    def get_alerts(self, level: Optional[int] = None, alert_type: Optional[str] = None, 
                   limit: int = 100) -> List[Alert]:
        """
        Get alerts with optional filtering
        
        Args:
            level: Filter by level
            alert_type: Filter by type
            limit: Maximum number of alerts to return
            
        Returns:
            List of alerts
        """
        filtered = self.alerts
        
        if level is not None:
            filtered = [a for a in filtered if a.level == level]
        
        if alert_type is not None:
            filtered = [a for a in filtered if a.alert_type == alert_type]
        
        return filtered[-limit:]
    
    def get_recent_alerts(self, seconds: int = 60) -> List[Alert]:
        """Get alerts from last N seconds"""
        cutoff = datetime.now().timestamp() - seconds
        return [a for a in self.alerts if a.timestamp.timestamp() > cutoff]
    
    def acknowledge_alert(self, alert_id: int) -> bool:
        """Acknowledge an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.acknowledged = True
                return True
        return False
    
    def clear_alerts(self):
        """Clear all alerts from memory"""
        self.alerts.clear()
    
    def get_alert_count(self, level: Optional[int] = None) -> int:
        """Get count of alerts"""
        if level is None:
            return len(self.alerts)
        return len([a for a in self.alerts if a.level == level])
    
    def get_statistics(self) -> dict:
        """Get alert statistics"""
        total = len(self.alerts)
        info = len([a for a in self.alerts if a.level == 0])
        warning = len([a for a in self.alerts if a.level == 1])
        critical = len([a for a in self.alerts if a.level == 2])
        acknowledged = len([a for a in self.alerts if a.acknowledged])
        
        return {
            'total': total,
            'info': info,
            'warning': warning,
            'critical': critical,
            'acknowledged': acknowledged,
            'unacknowledged': total - acknowledged
        }


class CrowdAlertManager(AlertManager):
    """Specialized alert manager for crowd monitoring"""
    
    def __init__(self, log_file: str = "database/alerts.log"):
        super().__init__(log_file)
        self.last_crowd_alert = 0
        self.alert_cooldown = 10  # Seconds between similar alerts
    
    def check_crowd_level(self, analysis: dict) -> Optional[Alert]:
        """
        Check crowd level and create alert if needed
        
        Args:
            analysis: Crowd analysis dict from CrowdAnalyzer
            
        Returns:
            Alert if created, None otherwise
        """
        count = analysis['count']
        status = analysis['status']
        level = analysis['level']
        
        # Check cooldown
        if time.time() - self.last_crowd_alert < self.alert_cooldown:
            return None
        
        # Create alert based on status
        if status == "WARNING":
            message = f"Crowd warning: {count} persons detected (limit: {analysis['warning_limit']})"
            alert = self.create_alert('crowd', message, 1, analysis)
            self.last_crowd_alert = time.time()
            return alert
            
        elif status == "CRITICAL":
            message = f"CRITICAL: {count} persons detected (limit: {analysis['critical_limit']})"
            alert = self.create_alert('crowd', message, 2, analysis)
            self.last_crowd_alert = time.time()
            return alert
        
        return None


class WeaponAlertManager(AlertManager):
    """Specialized alert manager for weapon detection"""
    
    def __init__(self, log_file: str = "database/weapon_alerts.log"):
        super().__init__(log_file)
        self.last_weapon_alerts = {}  # Track by weapon type
        self.alert_cooldown = 5  # Seconds between weapon alerts
    
    def check_weapon_detection(self, detections: List[dict], screenshot_path: str = None) -> List[Alert]:
        """
        Check weapon detections and create alerts
        
        Args:
            detections: List of weapon detections
            screenshot_path: Path to screenshot
            
        Returns:
            List of created alerts
        """
        alerts = []
        
        for detection in detections:
            weapon_type = detection['class_name']
            danger_level = detection['danger_level']
            confidence = detection['confidence']
            
            # Check cooldown for this weapon type
            last_alert = self.last_weapon_alerts.get(weapon_type, 0)
            if time.time() - last_alert < self.alert_cooldown:
                continue
            
            # Create alert based on danger level
            danger_emoji = ['', '⚠️', '⚠️⚠️', '🚨', '🚨🚨'][danger_level]
            message = f"{danger_emoji} WEAPON DETECTED: {weapon_type.upper()} (Confidence: {confidence:.1%})"
            
            # Map danger level to alert level
            # Danger 1-2 = Warning, Danger 3-4 = Critical
            alert_level = 1 if danger_level <= 2 else 2
            
            # Add screenshot path to data
            alert_data = detection.copy()
            if screenshot_path:
                alert_data['screenshot'] = screenshot_path
            
            alert = self.create_alert('weapon', message, alert_level, alert_data)
            alerts.append(alert)
            
            # Update last alert time
            self.last_weapon_alerts[weapon_type] = time.time()
        
        return alerts
    
    def get_weapon_statistics(self) -> dict:
        """Get weapon detection statistics"""
        weapon_alerts = [a for a in self.alerts if a.alert_type == 'weapon']
        
        by_type = {}
        for alert in weapon_alerts:
            weapon_type = alert.data.get('class_name', 'unknown')
            by_type[weapon_type] = by_type.get(weapon_type, 0) + 1
        
        return {
            'total_weapon_alerts': len(weapon_alerts),
            'by_type': by_type,
            'critical_alerts': len([a for a in weapon_alerts if a.level == 2]),
            'warning_alerts': len([a for a in weapon_alerts if a.level == 1])
        }
