// app/static/js/dashboard.js
console.log('✅ dashboard.js loaded successfully');

class IoTDashboard {
    constructor() {
        console.log('🚀 Initializing IoT Dashboard...');
        this.socket = io();
        this.init();
    }

    init() {
        console.log('📊 Loading dashboard data...');
        this.loadDashboardStats();
        this.loadSensors();
        this.loadRecentAlerts();
        this.setupEventListeners();
        this.setupWebSocket();
    }

    setupEventListeners() {
        console.log('🔧 Setting up event listeners...');
        
        // Refresh button
        const refreshBtn = document.getElementById('refreshBtn');
        if (refreshBtn) {
            console.log('✅ Found refresh button');
            refreshBtn.addEventListener('click', () => {
                console.log('🔄 Refresh button clicked');
                this.refreshDashboard();
            });
        } else {
            console.error('❌ Refresh button not found');
        }

        // Add sensor button
        const addSensorBtn = document.getElementById('addSensorBtn');
        if (addSensorBtn) {
            console.log('✅ Found add sensor button');
            addSensorBtn.addEventListener('click', () => {
                console.log('➕ Add sensor button clicked');
                window.location.href = '/sensors';
            });
        } else {
            console.error('❌ Add sensor button not found');
        }

        console.log('🎯 Event listeners setup complete');
    }

    setupWebSocket() {
        this.socket.on('connect', () => {
            console.log('🔌 WebSocket connected');
        });

        this.socket.on('sensor_update', (data) => {
            console.log('📡 Sensor update received:', data);
            this.updateSensorDisplay(data.sensor_id, data.value, data.sensor_type);
            this.pulseSensorCard(data.sensor_id);
        });

        this.socket.on('new_alert', (alert) => {
            console.log('🚨 New alert received:', alert);
            this.showNewAlert(alert);
            this.updateAlertBadge();
            this.loadRecentAlerts();
            this.loadDashboardStats();
        });
    }

    async refreshDashboard() {
        console.log('🔄 Refreshing dashboard...');
        try {
            await this.loadDashboardStats();
            await this.loadSensors();
            await this.loadRecentAlerts();
            this.showToast('Dashboard refreshed successfully!', 'success');
        } catch (error) {
            console.error('Error refreshing dashboard:', error);
            this.showToast('Error refreshing dashboard', 'danger');
        }
    }

    async loadDashboardStats() {
        try {
            console.log('📈 Loading dashboard stats...');
            const response = await fetch('/api/dashboard/stats');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const stats = await response.json();
            
            document.getElementById('totalSensors').textContent = stats.total_sensors;
            document.getElementById('activeSensors').textContent = stats.active_sensors;
            document.getElementById('unreadAlerts').textContent = stats.unread_alerts;
            document.getElementById('recentReadings').textContent = stats.recent_readings.toLocaleString();
            
            console.log('✅ Dashboard stats loaded:', stats);
        } catch (error) {
            console.error('❌ Error loading dashboard stats:', error);
            this.showError('Failed to load dashboard statistics');
        }
    }

    async loadSensors() {
        try {
            console.log('🔍 Loading sensors...');
            const response = await fetch('/api/sensors');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const sensors = await response.json();
            this.renderSensors(sensors);
            console.log('✅ Sensors loaded:', sensors.length);
        } catch (error) {
            console.error('❌ Error loading sensors:', error);
            this.showError('Failed to load sensors');
        }
    }

    renderSensors(sensors) {
        const container = document.getElementById('sensorsGrid');
        
        if (!sensors || sensors.length === 0) {
            container.innerHTML = `
                <div class="col-12 text-center py-5">
                    <div class="text-muted">
                        <i class="fas fa-microchip fa-3x mb-3"></i>
                        <p>No sensors configured yet</p>
                        <button class="btn btn-modern" id="addSensorBtnEmpty">
                            <i class="fas fa-plus me-2"></i>Add Your First Sensor
                        </button>
                    </div>
                </div>
            `;
            
            // Add event listener to the empty state button
            const emptyBtn = document.getElementById('addSensorBtnEmpty');
            if (emptyBtn) {
                emptyBtn.addEventListener('click', () => {
                    window.location.href = '/sensors';
                });
            }
            return;
        }

        container.innerHTML = sensors.map(sensor => `
            <div class="col-md-6 col-lg-4 mb-4" id="sensor-${sensor.id}">
                <div class="card card-modern sensor-card ${sensor.is_active ? 'online' : 'offline'}">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-start mb-3">
                            <h5 class="card-title mb-0">${sensor.name}</h5>
                            <span class="badge badge-modern ${sensor.is_active ? 'bg-success' : 'bg-danger'}">
                                ${sensor.is_active ? 'Online' : 'Offline'}
                            </span>
                        </div>
                        <p class="text-muted small mb-2">
                            <i class="fas fa-${this.getSensorIcon(sensor.sensor_type)} me-1"></i> 
                            ${sensor.sensor_type}
                            ${sensor.location ? ` • <i class="fas fa-map-marker-alt me-1"></i>${sensor.location}` : ''}
                        </p>
                        <div class="sensor-value-container text-center my-4">
                            <div class="sensor-value" id="sensor-value-${sensor.id}">--</div>
                            <div class="sensor-unit">${this.getUnit(sensor.sensor_type)}</div>
                        </div>
                        <div class="sensor-meta">
                            <small class="text-muted">
                                Last update: <span class="last-update" id="last-update-${sensor.id}">Never</span>
                            </small>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');
    }

    getSensorIcon(sensorType) {
        const icons = {
            'temperature': 'thermometer-half',
            'humidity': 'tint',
            'pressure': 'tachometer-alt',
            'co2': 'wind',
            'light': 'sun',
            'motion': 'running'
        };
        return icons[sensorType] || 'microchip';
    }

    getUnit(sensorType) {
        const units = {
            'temperature': '°C',
            'humidity': '%',
            'pressure': 'hPa',
            'co2': 'ppm',
            'light': 'lux',
            'motion': 'movement'
        };
        return units[sensorType] || 'units';
    }

    updateSensorDisplay(sensorId, value, sensorType = null) {
        const sensorElement = document.getElementById(`sensor-value-${sensorId}`);
        const updateElement = document.getElementById(`last-update-${sensorId}`);
        
        if (sensorElement) {
            sensorElement.textContent = typeof value === 'number' ? value.toFixed(2) : value;
            sensorElement.classList.add('pulse');
            setTimeout(() => sensorElement.classList.remove('pulse'), 600);
        }
        
        if (updateElement) {
            updateElement.textContent = new Date().toLocaleString();
        }
    }

    pulseSensorCard(sensorId) {
        const card = document.querySelector(`#sensor-${sensorId} .sensor-card`);
        if (card) {
            card.classList.add('pulse');
            setTimeout(() => card.classList.remove('pulse'), 600);
        }
    }

    async loadRecentAlerts() {
        try {
            const response = await fetch('/api/alerts');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const alerts = await response.json();
            this.renderAlerts(alerts);
        } catch (error) {
            console.error('Error loading alerts:', error);
        }
    }

    renderAlerts(alerts) {
        const container = document.getElementById('alertsList');
        
        if (!alerts || alerts.length === 0) {
            container.innerHTML = `
                <div class="text-center text-muted py-4">
                    <i class="fas fa-check-circle fa-2x mb-2"></i>
                    <p>No recent alerts</p>
                </div>
            `;
            return;
        }

        container.innerHTML = alerts.slice(0, 5).map(alert => `
            <div class="alert-card card card-modern mb-3 ${alert.severity.toLowerCase()}">
                <div class="card-body">
                    <div class="d-flex justify-content-between align-items-start">
                        <div class="flex-grow-1">
                            <h6 class="card-title mb-1">${alert.sensor_name}</h6>
                            <p class="mb-1">${alert.message}</p>
                            <small class="text-muted">
                                ${new Date(alert.created_at).toLocaleString()}
                            </small>
                        </div>
                        <span class="badge badge-modern ms-2 ${
                            alert.severity === 'critical' ? 'bg-danger' :
                            alert.severity === 'high' ? 'bg-warning' : 
                            alert.severity === 'medium' ? 'bg-info' : 'bg-secondary'
                        }">
                            ${alert.severity}
                        </span>
                    </div>
                    ${alert.triggered_value !== null ? `
                        <div class="mt-2">
                            <small>Triggered value: <strong>${alert.triggered_value}</strong></small>
                        </div>
                    ` : ''}
                </div>
            </div>
        `).join('');
    }

    showNewAlert(alert) {
        this.showToast(alert.message, this.getAlertType(alert.severity));
    }

    getAlertType(severity) {
        const types = {
            'critical': 'danger',
            'high': 'warning',
            'medium': 'info',
            'low': 'secondary'
        };
        return types[severity] || 'info';
    }

    showToast(message, type = 'info') {
        const toastId = 'toast-' + Date.now();
        const toastHtml = `
            <div id="${toastId}" class="toast align-items-center text-bg-${type} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">
                        <i class="fas fa-bell me-2"></i>${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        const container = document.getElementById('toastContainer');
        if (!container) {
            console.error('Toast container not found');
            return;
        }
        
        container.insertAdjacentHTML('beforeend', toastHtml);
        
        const toastElement = document.getElementById(toastId);
        const toast = new bootstrap.Toast(toastElement, { delay: 5000 });
        toast.show();
        
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }

    updateAlertBadge() {
        const badge = document.querySelector('.alert-badge');
        if (badge) {
            const currentCount = parseInt(badge.textContent) || 0;
            badge.textContent = currentCount + 1;
            badge.classList.add('pulse');
            setTimeout(() => badge.classList.remove('pulse'), 600);
        }
    }

    showError(message) {
        this.showToast(message, 'danger');
    }
}

// Initialize dashboard when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('🏠 DOM loaded, initializing dashboard...');
    window.iotDashboard = new IoTDashboard();
});

// Global error handler
window.addEventListener('error', function(e) {
    console.error('Global error:', e.error);
});