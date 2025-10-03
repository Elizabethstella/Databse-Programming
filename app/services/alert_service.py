from app.models import db, SensorReading, Threshold, Alert, Sensor
from datetime import datetime, timedelta
from sqlalchemy import and_, or_

class AlertService:
    @staticmethod
    def check_thresholds(sensor_reading):
        """Check if a sensor reading triggers any threshold alerts"""
        thresholds = Threshold.query.filter_by(
            sensor_id=sensor_reading.sensor_id,
            is_active=True
        ).all()
        
        alerts_triggered = []
        for threshold in thresholds:
            # Check if reading violates threshold
            threshold_violated = False
            alert_message = ""
            
            if threshold.min_value is not None and sensor_reading.value < threshold.min_value:
                threshold_violated = True
                alert_message = threshold.alert_message or f"Sensor value {sensor_reading.value} below minimum threshold ({threshold.min_value})"
            elif threshold.max_value is not None and sensor_reading.value > threshold.max_value:
                threshold_violated = True
                alert_message = threshold.alert_message or f"Sensor value {sensor_reading.value} above maximum threshold ({threshold.max_value})"
            
            if threshold_violated:
                # Check cooldown to prevent alert spam
                recent_alert = Alert.query.filter(
                    and_(
                        Alert.sensor_id == sensor_reading.sensor_id,
                        Alert.threshold_id == threshold.id,
                        Alert.created_at >= datetime.utcnow() - timedelta(minutes=threshold.cooldown_minutes or 30)
                    )
                ).first()
                
                if not recent_alert:
                    alert = Alert(
                        sensor_id=sensor_reading.sensor_id,
                        threshold_id=threshold.id,
                        user_id=sensor_reading.sensor.user_id,
                        message=alert_message,
                        alert_type='threshold',
                        severity=AlertService._calculate_severity(sensor_reading.value, threshold),
                        triggered_value=sensor_reading.value,
                        is_read=False
                    )
                    alerts_triggered.append(alert)
                    db.session.add(alert)
        
        if alerts_triggered:
            db.session.commit()
        
        return alerts_triggered
    
    @staticmethod
    def _calculate_severity(value, threshold):
        """Calculate alert severity based on how far the value is from threshold"""
        if threshold.min_value is not None and value < threshold.min_value:
            difference = threshold.min_value - value
        elif threshold.max_value is not None and value > threshold.max_value:
            difference = value - threshold.max_value
        else:
            return 'medium'
        
        # Define severity levels based on percentage deviation
        threshold_value = threshold.min_value or threshold.max_value
        percentage_deviation = abs(difference) / threshold_value * 100
        
        if percentage_deviation > 20:
            return 'critical'
        elif percentage_deviation > 10:
            return 'high'
        elif percentage_deviation > 5:
            return 'medium'
        else:
            return 'low'
    
    @staticmethod
    def check_sensor_health():
        """Check for offline sensors"""
        offline_threshold = datetime.utcnow() - timedelta(minutes=10)
        
        offline_sensors = Sensor.query.filter(
            and_(
                Sensor.is_active == True,
                or_(
                    Sensor.last_reading_at == None,
                    Sensor.last_reading_at < offline_threshold
                )
            )
        ).all()
        
        alerts = []
        for sensor in offline_sensors:
            # Check if there's already a recent offline alert
            recent_alert = Alert.query.filter(
                and_(
                    Alert.sensor_id == sensor.id,
                    Alert.alert_type == 'offline',
                    Alert.created_at >= datetime.utcnow() - timedelta(hours=1)
                )
            ).first()
            
            if not recent_alert:
                alert = Alert(
                    sensor_id=sensor.id,
                    user_id=sensor.user_id,
                    message=f"Sensor {sensor.name} appears to be offline",
                    alert_type='offline',
                    severity='medium',
                    triggered_value=None,
                    is_read=False
                )
                alerts.append(alert)
                db.session.add(alert)
        
        if alerts:
            db.session.commit()
        
        return alerts
    
    @staticmethod
    def get_unread_alerts_count(user_id):
        """Get count of unread alerts for a user"""
        return Alert.query.filter_by(user_id=user_id, is_read=False).count()
    
    @staticmethod
    def mark_alerts_read(alert_ids, user_id):
        """Mark specific alerts as read"""
        Alert.query.filter(
            and_(
                Alert.id.in_(alert_ids),
                Alert.user_id == user_id
            )
        ).update({'is_read': True}, synchronize_session=False)
        db.session.commit()
    
    @staticmethod
    def mark_all_alerts_read(user_id):
        """Mark all alerts as read for a user"""
        Alert.query.filter_by(user_id=user_id, is_read=False).update({'is_read': True})
        db.session.commit()
    
    @staticmethod
    def get_alerts(user_id, limit=50, include_read=False):
        """Get alerts for a user"""
        query = Alert.query.filter_by(user_id=user_id)
        
        if not include_read:
            query = query.filter_by(is_read=False)
        
        return query.order_by(Alert.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def create_threshold(sensor_id, min_value=None, max_value=None, alert_message=None, cooldown_minutes=30):
        """Create a new threshold for a sensor"""
        threshold = Threshold(
            sensor_id=sensor_id,
            min_value=min_value,
            max_value=max_value,
            alert_message=alert_message,
            cooldown_minutes=cooldown_minutes,
            is_active=True
        )
        
        db.session.add(threshold)
        db.session.commit()
        return threshold
    
    @staticmethod
    def process_sensor_reading(sensor_reading):
        """Process a new sensor reading and check for alerts"""
        # Update sensor's last reading timestamp
        sensor_reading.sensor.last_reading_at = datetime.utcnow()
        db.session.commit()
        
        # Check for threshold alerts
        threshold_alerts = AlertService.check_thresholds(sensor_reading)
        
        return threshold_alerts