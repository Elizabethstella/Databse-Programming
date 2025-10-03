from app.models import db, SensorReading
from datetime import datetime, timedelta
from sqlalchemy import func, extract
import statistics

class DataAggregationService:
    @staticmethod
    def get_aggregated_readings(sensor_id, time_range='1h'):
        end_time = datetime.utcnow()
        
        if time_range == '1h':
            start_time = end_time - timedelta(hours=1)
        elif time_range == '24h':
            start_time = end_time - timedelta(hours=24)
        elif time_range == '7d':
            start_time = end_time - timedelta(days=7)
        else:  # 30d
            start_time = end_time - timedelta(days=30)
        
        readings = SensorReading.query.filter(
            SensorReading.sensor_id == sensor_id,
            SensorReading.timestamp >= start_time,
            SensorReading.timestamp <= end_time
        ).order_by(SensorReading.timestamp).all()
        
        return [reading.to_dict() for reading in readings]
    
    @staticmethod
    def get_sensor_statistics(sensor_id, days=7):
        start_time = datetime.utcnow() - timedelta(days=days)
        
        readings = SensorReading.query.filter(
            SensorReading.sensor_id == sensor_id,
            SensorReading.timestamp >= start_time
        ).all()
        
        if not readings:
            return None
        
        values = [r.value for r in readings]
        
        return {
            'count': len(values),
            'average': statistics.mean(values),
            'median': statistics.median(values),
            'min': min(values),
            'max': max(values),
            'std_dev': statistics.stdev(values) if len(values) > 1 else 0
        }
    
    @staticmethod
    def cleanup_old_data(retention_days=30):
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        deleted_count = SensorReading.query.filter(
            SensorReading.timestamp < cutoff_date
        ).delete()
        
        db.session.commit()
        return deleted_count