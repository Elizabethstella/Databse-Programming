-- PostgreSQL initialization script for IoT Dashboard
-- This script runs when the PostgreSQL container is first created

-- Enable UUID extension for potential future use
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create additional indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_sensor_readings_timestamp_desc 
ON sensor_readings (sensor_id, timestamp DESC);

CREATE INDEX IF NOT EXISTS idx_sensor_readings_sensor_timestamp 
ON sensor_readings (sensor_id, timestamp);

CREATE INDEX IF NOT EXISTS idx_alerts_created_at_user 
ON alerts (user_id, created_at DESC);

CREATE INDEX IF NOT EXISTS idx_alerts_is_read 
ON alerts (is_read) WHERE is_read = false;

CREATE INDEX IF NOT EXISTS idx_users_email_lower 
ON users (LOWER(email));

CREATE INDEX IF NOT EXISTS idx_sensors_user_active 
ON sensors (user_id, is_active);

CREATE INDEX IF NOT EXISTS idx_thresholds_sensor_active 
ON thresholds (sensor_id, is_active);

-- Create function to update sensor last_reading_at timestamp
CREATE OR REPLACE FUNCTION update_sensor_last_reading()
RETURNS TRIGGER AS $$
BEGIN
    UPDATE sensors 
    SET last_reading_at = NEW.timestamp 
    WHERE id = NEW.sensor_id;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger for automatic last_reading_at updates
DROP TRIGGER IF EXISTS trigger_update_sensor_last_reading ON sensor_readings;
CREATE TRIGGER trigger_update_sensor_last_reading
    AFTER INSERT ON sensor_readings
    FOR EACH ROW
    EXECUTE FUNCTION update_sensor_last_reading();

-- Insert default admin user (optional - remove in production)
-- INSERT INTO users (username, email, password_hash, is_admin, created_at) 
-- VALUES ('admin', 'admin@iotdashboard.com', 'hashed_password_here', true, NOW())
-- ON CONFLICT (email) DO NOTHING;

-- Create comments on tables for documentation
COMMENT ON TABLE users IS 'Stores user account information and authentication details';
COMMENT ON TABLE sensors IS 'Stores IoT sensor configurations and metadata';
COMMENT ON TABLE sensor_readings IS 'Time-series data from IoT sensors with JSON metadata';
COMMENT ON TABLE thresholds IS 'Alert threshold configurations for sensors';
COMMENT ON TABLE alerts IS 'Generated alert notifications for users';
COMMENT ON TABLE dashboards IS 'User dashboard layout configurations';