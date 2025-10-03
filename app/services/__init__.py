"""
Services package for business logic and data processing.

This package contains service classes that handle the business logic
separate from the routes and models, following the separation of concerns principle.

Available services:
- AlertService: Handles alert generation, threshold checking, and alert management
- DataAggregationService: Manages data processing, analytics, and time-series operations  
- SensorService: Provides sensor-related operations and API key management
"""

from app.services.alert_service import AlertService
from app.services.data_aggregation import DataAggregationService
from app.services.sensor_service import SensorService
from app.services.sensor_data_generator import SensorDataGenerator
from app.services.real_time_simulator import real_time_simulator

real_time_simulator.start()

__all__ = ['AlertService', 'DataAggregationService', 'SensorService', 'SensorDataGenerator']
