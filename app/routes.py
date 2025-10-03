from flask import render_template, jsonify, request, session, Blueprint
from flask_login import login_required, current_user
from app import db, socketio
from app.models import User, Sensor, SensorReading, Alert, Threshold, Dashboard
from app.services.alert_service import AlertService
from app.services.data_aggregation import DataAggregationService
from datetime import datetime, timedelta
import secrets
from sqlalchemy import desc

main = Blueprint('main', __name__)

@main.route('/')
@login_required
def index():
    return render_template('dashboard.html')

@main.route('/sensors')
@login_required
def sensors():
    return render_template('sensors.html')

@main.route('/alerts')
@login_required
def alerts():
    return render_template('alerts.html')

@main.route('/analytics')
@login_required
def analytics():
    return render_template('analytics.html')

@main.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@main.route('/api/sensors', methods=['GET'])
@login_required
def get_sensors():
    sensors = Sensor.query.filter_by(user_id=current_user.id).all()
    return jsonify([sensor.to_dict() for sensor in sensors])

@main.route('/api/sensors', methods=['POST'])
@login_required
def create_sensor():
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('sensor_type'):
        return jsonify({'error': 'Name and sensor type are required'}), 400
    
    valid_types = ['temperature', 'humidity', 'pressure', 'co2', 'light', 'motion']
    if data['sensor_type'] not in valid_types:
        return jsonify({'error': 'Invalid sensor type'}), 400
    
    sensor = Sensor(
        name=data['name'],
        sensor_type=data['sensor_type'],
        location=data.get('location', ''),
        description=data.get('description', ''),
        api_key=secrets.token_urlsafe(32),
        user_id=current_user.id
    )
    
    db.session.add(sensor)
    db.session.commit()
    
    return jsonify(sensor.to_dict()), 201

@main.route('/api/sensors/<int:sensor_id>/readings', methods=['POST'])
def add_sensor_reading(sensor_id):
    api_key = request.headers.get('X-API-Key')
    sensor = Sensor.query.filter_by(id=sensor_id, api_key=api_key).first()
    
    if not sensor or not sensor.is_active:
        return jsonify({'error': 'Invalid sensor or API key'}), 401
    
    data = request.get_json()
    if not data or 'value' not in data:
        return jsonify({'error': 'Value is required'}), 400
    
    reading = SensorReading(
        sensor_id=sensor_id,
        value=data['value'],
       reading_metadata=data.get('metadata', {})
    )
    
    db.session.add(reading)
    
    # Check for threshold alerts
    alerts = AlertService.check_thresholds(reading)
    for alert in alerts:
        db.session.add(alert)
        socketio.emit('new_alert', alert.to_dict(), room=f'user_{sensor.user_id}')
    
    db.session.commit()
    
    socketio.emit('sensor_update', {
        'sensor_id': sensor_id,
        'value': reading.value,
        'timestamp': reading.timestamp.isoformat(),
        'sensor_type': sensor.sensor_type
    }, room=f'user_{sensor.user_id}')
    
    return jsonify(reading.to_dict()), 201

@main.route('/api/dashboard/stats')
@login_required
def get_dashboard_stats():
    total_sensors = Sensor.query.filter_by(user_id=current_user.id).count()
    active_sensors = Sensor.query.filter_by(user_id=current_user.id, is_active=True).count()
    unread_alerts = AlertService.get_unread_alerts_count(current_user.id)
    
    recent_readings = SensorReading.query.join(Sensor).filter(
        Sensor.user_id == current_user.id,
        SensorReading.timestamp >= datetime.utcnow() - timedelta(hours=24)
    ).count()
    
    return jsonify({
        'total_sensors': total_sensors,
        'active_sensors': active_sensors,
        'unread_alerts': unread_alerts,
        'recent_readings': recent_readings
    })

@main.route('/api/alerts')
@login_required
def get_alerts():
    alerts = Alert.query.join(Sensor).filter(
        Sensor.user_id == current_user.id
    ).order_by(desc(Alert.created_at)).limit(50).all()
    
    return jsonify([alert.to_dict() for alert in alerts])

@main.route('/api/alerts/<int:alert_id>/read', methods=['POST'])
@login_required
def mark_alert_read(alert_id):
    alert = Alert.query.join(Sensor).filter(
        Alert.id == alert_id,
        Sensor.user_id == current_user.id
    ).first()
    
    if not alert:
        return jsonify({'error': 'Alert not found'}), 404
    
    alert.is_read = True
    db.session.commit()
    
    return jsonify({'message': 'Alert marked as read'})

@main.route('/api/analytics/sensor/<int:sensor_id>')
@login_required
def get_sensor_analytics(sensor_id):
    sensor = Sensor.query.filter_by(id=sensor_id, user_id=current_user.id).first()
    if not sensor:
        return jsonify({'error': 'Sensor not found'}), 404
    
    time_range = request.args.get('range', '24h')
    data = DataAggregationService.get_aggregated_readings(sensor_id, time_range)
    stats = DataAggregationService.get_sensor_statistics(sensor_id)
    
    return jsonify({
        'readings': data,
        'statistics': stats
    })

@main.route('/api/sensors/<int:sensor_id>/thresholds', methods=['POST'])
@login_required
def set_threshold(sensor_id):
    sensor = Sensor.query.filter_by(id=sensor_id, user_id=current_user.id).first()
    if not sensor:
        return jsonify({'error': 'Sensor not found'}), 404
    
    data = request.get_json()
    
    threshold = Threshold(
        sensor_id=sensor_id,
        min_value=data.get('min_value'),
        max_value=data.get('max_value'),
        alert_message=data.get('alert_message', '')
    )
    
    db.session.add(threshold)
    db.session.commit()
    
    return jsonify(threshold.to_dict()), 201

@main.route('/api/sensors/<int:sensor_id>', methods=['DELETE'])
@login_required
def delete_sensor(sensor_id):
    sensor = Sensor.query.filter_by(id=sensor_id, user_id=current_user.id).first()
    if not sensor:
        return jsonify({'error': 'Sensor not found'}), 404
    
    db.session.delete(sensor)
    db.session.commit()
    
    return jsonify({'message': 'Sensor deleted successfully'})


def init_socketio(app):
    socketio.init_app(app)
    return socketio

# In your routes.py
@socketio.on('connect')
def handle_connect():
    """Handle client connections"""
    try:
        if current_user.is_authenticated:
            room = f'user_{current_user.id}'
            join_room(room)
            print(f"✅ User {current_user.id} connected to room: {room}")
            emit('connection_status', {'status': 'connected', 'user_id': current_user.id})
        else:
            print("❌ Unauthenticated connection attempt")
            return False
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnections"""
    try:
        if current_user.is_authenticated:
            room = f'user_{current_user.id}'
            leave_room(room)
            print(f"✅ User {current_user.id} disconnected from room: {room}")
    except Exception as e:
        print(f"❌ Disconnection error: {e}")

# Example of sending data to a specific user
def send_to_user(user_id, event, data):
    """Send data to a specific user's room"""
    socketio.emit(event, data, room=f'user_{user_id}')

# Example of receiving data from client
@socketio.on('sensor_data')
def handle_sensor_data(data):
    """Handle incoming sensor data from clients"""
    if current_user.is_authenticated:
        print(f"Received sensor data from user {current_user.id}: {data}")
        # Process the sensor data here
        emit('data_received', {'status': 'success'})
@main.route('/api/sensors/<int:sensor_id>/regenerate-key', methods=['POST'])
@login_required
def regenerate_sensor_api_key(sensor_id):
    """Regenerate API key for a sensor"""
    try:
        # Verify sensor belongs to current user
        sensor = Sensor.query.filter_by(id=sensor_id, user_id=current_user.id).first()
        if not sensor:
            return jsonify({'error': 'Sensor not found'}), 404
        
        # Regenerate the API key using your SensorService
        from app.services.sensor_service import SensorService
        new_api_key = SensorService.regenerate_api_key(sensor_id, current_user.id)
        
        if new_api_key:
            return jsonify({
                'message': 'API key regenerated successfully',
                'new_api_key': new_api_key,
                'sensor_id': sensor_id,
                'sensor_name': sensor.name
            })
        else:
            return jsonify({'error': 'Failed to regenerate API key'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@main.route('/api/generate-test-data', methods=['POST'])
@login_required
def generate_test_data():
    """Generate test data for all sensors"""
    try:
        from app.services.real_time_simulator import real_time_simulator
        
        # Generate data for the last 24 hours
        hours = request.json.get('hours', 24)
        generate_historical_test_data(hours)
        
        return jsonify({
            'message': f'Generated {hours} hours of test data for all sensors',
            'sensors_updated': len(Sensor.query.all())
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_historical_test_data(hours=24):
    """Generate historical test data"""
    from app.models import Sensor, SensorReading
    from datetime import datetime, timedelta
    
    sensors = Sensor.query.all()
    
    for sensor in sensors:
        # Clear existing test data (optional)
        # SensorReading.query.filter_by(sensor_id=sensor.id).delete()
        
        # Generate data points for each hour
        for hour_offset in range(hours):
            for minute in [0, 15, 30, 45]:  # 4 readings per hour
                timestamp = datetime.utcnow() - timedelta(hours=hour_offset, minutes=minute)
                
                value = generate_realistic_value(sensor.sensor_type, timestamp)
                
                reading = SensorReading(
                    sensor_id=sensor.id,
                    value=value,
                    timestamp=timestamp
                )
                db.session.add(reading)
    
    db.session.commit()