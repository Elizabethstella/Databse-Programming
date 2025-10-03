class AlertsManager {
    constructor() {
        this.alerts = [];
        this.currentFilter = 'all';
        this.init();
    }

    async init() {
        await this.loadAlerts();
        this.setupEventListeners();
    }

    async loadAlerts() {
        try {
            const response = await fetch('/api/alerts');
            this.alerts = await response.json();
            this.renderAlertsTable();
        } catch (error) {
            console.error('Error loading alerts:', error);
            this.showError('Failed to load alerts');
        }
    }

    renderAlertsTable() {
        const tableBody = document.getElementById('alertsTable');
        const emptyState = document.getElementById('alertsEmptyState');
        
        const filteredAlerts = this.filterAlerts(this.alerts);
        
        if (filteredAlerts.length === 0) {
            tableBody.innerHTML = '';
            emptyState.classList.remove('d-none');
            return;
        }
        
        emptyState.classList.add('d-none');
        
        tableBody.innerHTML = filteredAlerts.map(alert => `
            <tr class="${alert.is_read ? '' : 'table-warning'}">
                <td>
                    <strong>${alert.sensor_name}</strong>
                </td>
                <td>
                    <div class="d-flex align-items-center">
                        <i class="fas fa-${this.getAlertIcon(alert.alert_type)} me-2 text-${this.getSeverityColor(alert.severity)}"></i>
                        ${alert.message}
                    </div>
                </td>
                <td>
                    <span class="badge bg-${this.getSeverityColor(alert.severity)}">
                        ${alert.severity}
                    </span>
                </td>
                <td>
                    ${alert.triggered_value !== null ? alert.triggered_value.toFixed(2) : 'N/A'}
                </td>
                <td>
                    <small>${new Date(alert.created_at).toLocaleString()}</small>
                </td>
                <td>
                    <span class="badge ${alert.is_read ? 'bg-success' : 'bg-warning'}">
                        ${alert.is_read ? 'Read' : 'Unread'}
                    </span>
                </td>
                <td>
                    <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" onclick="viewAlertDetails(${alert.id})" title="View Details">
                            <i class="fas fa-eye"></i>
                        </button>
                        ${!alert.is_read ? `
                        <button class="btn btn-outline-success" onclick="markAlertRead(${alert.id})" title="Mark as Read">
                            <i class="fas fa-check"></i>
                        </button>
                        ` : ''}
                        <button class="btn btn-outline-danger" onclick="deleteAlert(${alert.id})" title="Delete">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </td>
            </tr>
        `).join('');
    }

    filterAlerts(alerts) {
        switch (this.currentFilter) {
            case 'unread':
                return alerts.filter(alert => !alert.is_read);
            case 'critical':
                return alerts.filter(alert => alert.severity === 'critical' || alert.severity === 'high');
            default:
                return alerts;
        }
    }

    getAlertIcon(alertType) {
        const icons = {
            'threshold': 'exclamation-triangle',
            'offline': 'plug',
            'battery': 'battery-quarter',
            'default': 'bell'
        };
        return icons[alertType] || icons.default;
    }

    getSeverityColor(severity) {
        const colors = {
            'critical': 'danger',
            'high': 'warning',
            'medium': 'info',
            'low': 'secondary'
        };
        return colors[severity] || 'secondary';
    }

    setupEventListeners() {
        // Filter buttons
        document.querySelectorAll('[data-filter]').forEach(button => {
            button.addEventListener('click', (e) => {
                const filter = e.target.dataset.filter;
                this.setFilter(filter);
            });
        });

        // Refresh button
        document.getElementById('refreshAlertsBtn').addEventListener('click', () => {
            this.loadAlerts();
            this.showToast('Alerts refreshed', 'info');
        });

        // Mark all as read
        document.getElementById('markAllReadBtn').addEventListener('click', () => {
            this.markAllAlertsRead();
        });
    }

    setFilter(filter) {
        this.currentFilter = filter;
        
        // Update active button
        document.querySelectorAll('[data-filter]').forEach(btn => {
            btn.classList.remove('active', 'btn-modern');
            btn.classList.add('btn-outline-light');
        });
        
        const activeBtn = document.querySelector(`[data-filter="${filter}"]`);
        activeBtn.classList.add('active', 'btn-modern');
        activeBtn.classList.remove('btn-outline-light');
        
        this.renderAlertsTable();
    }

    async markAllAlertsRead() {
        const unreadAlerts = this.alerts.filter(alert => !alert.is_read);
        const alertIds = unreadAlerts.map(alert => alert.id);
        
        if (alertIds.length === 0) {
            this.showToast('No unread alerts to mark', 'info');
            return;
        }

        try {
            const promises = alertIds.map(id => 
                fetch(`/api/alerts/${id}/read`, { method: 'POST' })
            );
            
            await Promise.all(promises);
            this.showToast(`Marked ${alertIds.length} alerts as read`, 'success');
            await this.loadAlerts();
        } catch (error) {
            console.error('Error marking alerts as read:', error);
            this.showToast('Failed to mark alerts as read', 'danger');
        }
    }

    showToast(message, type = 'info') {
        const toastHtml = `
            <div class="toast align-items-center text-bg-${type} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">
                        <i class="fas fa-${type === 'success' ? 'check' : 'info-circle'} me-2"></i>
                        ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `;
        
        const container = document.getElementById('toastContainer');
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

    showError(message) {
        this.showToast(message, 'danger');
    }
}

// Global functions
async function markAlertRead(alertId) {
    try {
        const response = await fetch(`/api/alerts/${alertId}/read`, {
            method: 'POST'
        });
        
        if (response.ok) {
        window.alertsManager.showToast('Alert marked as read', 'success');
            await window.alertsManager.loadAlerts();
        }
    } catch (error) {
        console.error('Error marking alert as read:', error);
        window.alertsManager.showError('Failed to mark alert as read');
    }
}

async function deleteAlert(alertId) {
    if (!confirm('Are you sure you want to delete this alert?')) {
        return;
    }

    try {
        // Note: You'll need to add a DELETE endpoint for alerts
        const response = await fetch(`/api/alerts/${alertId}`, {
            method: 'DELETE'
        });
        
        if (response.ok) {
            window.alertsManager.showToast('Alert deleted', 'success');
            await window.alertsManager.loadAlerts();
        }
    } catch (error) {
        console.error('Error deleting alert:', error);
        window.alertsManager.showError('Failed to delete alert');
    }
}

function viewAlertDetails(alertId) {
    const alert = window.alertsManager.alerts.find(a => a.id === alertId);
    if (!alert) return;

    const modalContent = document.getElementById('alertDetailsContent');
    modalContent.innerHTML = `
        <div class="row">
            <div class="col-md-6">
                <h6>Sensor Information</h6>
                <p><strong>Name:</strong> ${alert.sensor_name}</p>
                <p><strong>Alert Type:</strong> ${alert.alert_type}</p>
                <p><strong>Severity:</strong> <span class="badge bg-${window.alertsManager.getSeverityColor(alert.severity)}">${alert.severity}</span></p>
            </div>
            <div class="col-md-6">
                <h6>Alert Details</h6>
                <p><strong>Triggered:</strong> ${new Date(alert.created_at).toLocaleString()}</p>
                ${alert.triggered_value ? `<p><strong>Value:</strong> ${alert.triggered_value}</p>` : ''}
                <p><strong>Status:</strong> ${alert.is_read ? 'Read' : 'Unread'}</p>
            </div>
        </div>
        <div class="row mt-3">
            <div class="col-12">
                <h6>Message</h6>
                <div class="alert alert-${window.alertsManager.getSeverityColor(alert.severity)}">
                    ${alert.message}
                </div>
            </div>
        </div>
    `;

    const modal = new bootstrap.Modal(document.getElementById('alertDetailsModal'));
    modal.show();
}

// Initialize alerts manager
document.addEventListener('DOMContentLoaded', function() {
    window.alertsManager = new AlertsManager();
});