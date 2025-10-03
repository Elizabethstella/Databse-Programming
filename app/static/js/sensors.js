class SensorsManager {
    constructor() {
        this.sensors = [];
        this.init();
    }

    async init() {
        await this.loadSensorsTable();
        this.setupEventListeners();
    }

    async loadSensorsTable() {
        try {
            const response = await fetch('/api/sensors');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            this.sensors = await response.json();
            this.renderSensorsTable(this.sensors);
        } catch (error) {
            console.error('Error loading sensors:', error);
            this.showError('Failed to load sensors: ' + error.message);
        }
    }

    renderSensorsTable(sensors) {
        const tableBody = document.getElementById('sensorsTable');
        
        if (!sensors || sensors.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="7" class="text-center py-5">
                        <div class="text-muted">
                            <i class="fas fa-microchip fa-3x mb-3"></i>
                            <p>No sensors configured yet</p>
                            <button class="btn btn-modern mt-2" data-bs-toggle="modal" data-bs-target="#addSensorModal">
                                <i class="fas fa-plus me-2"></i>Add Your First Sensor
                            </button>
                        </div>
                    </td>
                </tr>
            `;
            return;
        }

        tableBody.innerHTML = sensors.map(sensor => `
            <tr id="sensor-row-${sensor.id}">
                <td>
                    <strong>${sensor.name}</strong>
                    ${sensor.description ? `<br><small class="text-muted">${sensor.description}</small>` : ''}
                </td>
                <td>
                    <span class="badge bg-primary">
                        <i class="fas fa-${this.getSensorIcon(sensor.sensor_type)} me-1"></i>
                        ${sensor.sensor_type}
                    </span>
                </td>
                <td>${sensor.location || '<span class="text-muted">Not specified</span>'}</td>
                <td>
                    <span class="badge ${sensor.is_active ? 'bg-success' : 'bg-danger'}">
                        <i class="fas fa-${sensor.is_active ? 'check' : 'times'} me-1"></i>
                        ${sensor.is_active ? 'Active' : 'Inactive'}
                    </span>
                </td>
                <td>
                    ${sensor.last_reading_at ? 
                        `<span class="text-success">
                            <i class="fas fa-circle me-1"></i>
                            ${new Date(sensor.last_reading_at).toLocaleString()}
                         </span>` : 
                        '<span class="text-muted">Never</span>'
                    }
                </td>
                <td>
                    <div class="input-group input-group-sm">
                        <input type="text" class="form-control" value="${sensor.api_key}" readonly id="api-key-${sensor.id}">
                        <button class="btn btn-outline-secondary" type="button" onclick="copyApiKey(${sensor.id})" title="Copy API Key">
                            <i class="fas fa-copy"></i>
                        </button>
                        <button class="btn btn-outline-warning" type="button" onclick="regenerateApiKey(${sensor.id})" title="Regenerate API Key">
                            <i class="fas fa-sync-alt"></i>
                        </button>
                    </div>
                </td>
                <td>
                    <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" onclick="viewSensor(${sensor.id})" title="View Details">
                            <i class="fas fa-eye"></i>
                        </button>
                        <button class="btn btn-outline-warning" onclick="editSensor(${sensor.id})" title="Edit Sensor">
                            <i class="fas fa-edit"></i>
                        </button>
                        <button class="btn btn-outline-danger" onclick="deleteSensor(${sensor.id})" title="Delete Sensor">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </td>
            </tr>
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

    setupEventListeners() {
    // Add sensor form submission - FIXED
    document.getElementById('submitAddSensor')?.addEventListener('click', () => {
        this.addSensor();
    });

    // Modal hidden event - reset form
    document.getElementById('addSensorModal')?.addEventListener('hidden.bs.modal', () => {
        document.getElementById('addSensorForm').reset();
    });
}
    async addSensor() {
        const form = document.getElementById('addSensorForm');
        const formData = new FormData(form);
        
        const sensorData = {
            name: formData.get('name'),
            sensor_type: formData.get('sensor_type'),
            location: formData.get('location'),
            description: formData.get('description')
        };

        // Basic validation
        if (!sensorData.name || !sensorData.sensor_type) {
            this.showError('Name and sensor type are required');
            return;
        }

        try {
            const response = await fetch('/api/sensors', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(sensorData)
            });

            if (response.ok) {
                const newSensor = await response.json();
                this.showSuccess('Sensor added successfully!');
                
                // Close modal and reset form
                const modal = bootstrap.Modal.getInstance(document.getElementById('addSensorModal'));
                modal.hide();
                form.reset();
                
                // Reload sensors table
                await this.loadSensorsTable();
            } else {
                const error = await response.json();
                this.showError(error.error || 'Failed to add sensor');
            }
        } catch (error) {
            console.error('Error adding sensor:', error);
            this.showError('Failed to add sensor: ' + error.message);
        }
    }

    showSuccess(message) {
        this.showToast(message, 'success');
    }

    showError(message) {
        this.showToast(message, 'danger');
    }

 showToast(message, type = 'info') {
        // Create and show toast notification
        const toastHtml = `
            <div class="toast align-items-center text-bg-${type} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">
                        <i class="fas fa-${type === 'success' ? 'check' : 'exclamation-triangle'} me-2"></i>
                        ${message}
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
        
        const tempDiv = document.createElement('div');
        tempDiv.innerHTML = toastHtml;
        const toastElement = tempDiv.firstElementChild;
        
        container.appendChild(toastElement);
        const toast = new bootstrap.Toast(toastElement, { delay: 3000 });
        toast.show();
        
        toastElement.addEventListener('hidden.bs.toast', () => {
            toastElement.remove();
        });
    }
}

// Global functions for sensor actions
function copyApiKey(sensorId) {
    const input = document.getElementById(`api-key-${sensorId}`);
    if (!input) {
        console.error('API key input not found for sensor:', sensorId);
        return;
    }
    
    input.select();
    input.setSelectionRange(0, 99999); // For mobile devices
    
    navigator.clipboard.writeText(input.value).then(() => {
        const button = input.nextElementSibling;
        const originalHtml = button.innerHTML;
        button.innerHTML = '<i class="fas fa-check"></i>';
        button.classList.remove('btn-outline-secondary');
        button.classList.add('btn-success');
        
        setTimeout(() => {
            button.innerHTML = originalHtml;
            button.classList.remove('btn-success');
            button.classList.add('btn-outline-secondary');
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy API key:', err);
    });
}

async function regenerateApiKey(sensorId) {
    if (!confirm('Are you sure you want to regenerate the API key? Existing integrations using this key will stop working.')) {
        return;
    }

    try {
        // This endpoint needs to be implemented in your backend
        const response = await fetch(`/api/sensors/${sensorId}/regenerate-key`, {
            method: 'POST'
        });

        if (response.ok) {
            const result = await response.json();
            document.getElementById(`api-key-${sensorId}`).value = result.api_key;
            if (window.sensorsManager) {
                window.sensorsManager.showSuccess('API key regenerated successfully!');
            }
        } else {
            if (window.sensorsManager) {
                window.sensorsManager.showError('Failed to regenerate API key');
            }
        }
    } catch (error) {
        console.error('Error regenerating API key:', error);
        if (window.sensorsManager) {
            window.sensorsManager.showError('Failed to regenerate API key');
        }
    }
}

function viewSensor(sensorId) {
    alert(`View sensor details for ID: ${sensorId}`);
    // In a real implementation, you might show a modal with sensor details and charts
}

function editSensor(sensorId) {
    alert(`Edit sensor with ID: ${sensorId}`);
    // In a real implementation, you would show an edit form
}

async function deleteSensor(sensorId) {
    if (!confirm('Are you sure you want to delete this sensor? This action cannot be undone.')) {
        return;
    }

    try {
        const response = await fetch(`/api/sensors/${sensorId}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            if (window.sensorsManager) {
                window.sensorsManager.showSuccess('Sensor deleted successfully!');
            }
            // Remove the row from the table
            const row = document.getElementById(`sensor-row-${sensorId}`);
            if (row) {
                row.remove();
            }
            
            // Reload the table if no sensors left
            const tableBody = document.getElementById('sensorsTable');
            if (tableBody && tableBody.children.length === 0) {
                if (window.sensorsManager) {
                    window.sensorsManager.loadSensorsTable();
                }
            }
        } else {
            const error = await response.json();
            if (window.sensorsManager) {
                window.sensorsManager.showError(error.error || 'Failed to delete sensor');
            }
        }
    } catch (error) {
        console.error('Error deleting sensor:', error);
        if (window.sensorsManager) {
            window.sensorsManager.showError('Failed to delete sensor');
        }
    }
}

// Initialize sensors manager when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.sensorsManager = new SensorsManager();
});