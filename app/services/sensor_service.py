from app.models import db, Sensor
import secrets
from app.models import db, Sensor, SensorReading
import secrets

class SensorService:
    @staticmethod
    def create_sensor(user_id, name, sensor_type, location=None, description=None):
        sensor = Sensor(
            name=name,
            sensor_type=sensor_type,
            location=location,
            description=description,
            api_key=secrets.token_urlsafe(32),
            user_id=user_id
        )
        
        db.session.add(sensor)
        db.session.commit()
        
        return sensor
    
    @staticmethod
    def regenerate_api_key(sensor_id, user_id):
        sensor = Sensor.query.filter_by(id=sensor_id, user_id=user_id).first()
        if not sensor:
            return None
        
        sensor.api_key = secrets.token_urlsafe(32)
        db.session.commit()
        
        return sensor.api_key
    
    @staticmethod
    def get_sensor_readings(sensor_id, limit=100):
        from app.models import SensorReading
        return SensorReading.query.filter_by(sensor_id=sensor_id)\
            .order_by(SensorReading.timestamp.desc())\
            .limit(limit)\
            .all()
    @staticmethod
    def get_sensor_readings(sensor_id, limit=100):
        """Get readings for a specific sensor"""
        return SensorReading.query.filter_by(sensor_id=sensor_id)\
            .order_by(SensorReading.timestamp.desc())\
            .limit(limit)\
            .all()
    
    @staticmethod
    def get_sensor_by_id(sensor_id, user_id):
        """Get a specific sensor with ownership check"""
        return Sensor.query.filter_by(id=sensor_id, user_id=user_id).first()