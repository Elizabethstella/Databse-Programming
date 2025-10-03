// app/static/js/analytics.js
console.log('✅ analytics.js loaded successfully!');

class AnalyticsManager {
    constructor() {
        this.currentSensorId = null;
        this.currentRange = '24h';
        this.analyticsChart = null;
        this.today = new Date().toISOString().split('T')[0]; // Today's date in YYYY-MM-DD
        this.init();
    }

    async init() {
        console.log('📊 Initializing analytics manager...');
        await this.loadSensors();
        this.setupEventListeners();
        this.initializeChart();
        this.setMaxDates(); // Set max dates for date inputs
    }

    setMaxDates() {
        // Set max date to today for both date inputs
        document.getElementById('startDate').max = this.today;
        document.getElementById('endDate').max = this.today;
        
        // Set default dates (last 7 days)
        const oneWeekAgo = new Date();
        oneWeekAgo.setDate(oneWeekAgo.getDate() - 7);
        document.getElementById('startDate').value = oneWeekAgo.toISOString().split('T')[0];
        document.getElementById('endDate').value = this.today;
    }

    async loadSensors() {
        try {
            console.log('🔍 Loading sensors for analytics...');
            const response = await fetch('/api/sensors');
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            const sensors = await response.json();
            this.populateSensorSelect(sensors);
            console.log('✅ Sensors loaded for analytics:', sensors.length);
        } catch (error) {
            console.error('❌ Error loading sensors:', error);
            this.showError('Failed to load sensors');
        }
    }

    populateSensorSelect(sensors) {
        const select = document.getElementById('sensorSelect');
        
        select.innerHTML = '<option value="">Select a sensor...</option>' +
            sensors.map(sensor => `
                <option value="${sensor.id}">
                    ${sensor.name} (${sensor.sensor_type})
                </option>
            `).join('');
        
        if (sensors.length > 0) {
            this.currentSensorId = sensors[0].id;
            select.value = this.currentSensorId;
            // Auto-load data for first sensor
            this.loadAnalyticsData();
        }
    }

    initializeChart() {
        const ctx = document.getElementById('analyticsChart');
        if (!ctx) {
            console.error('❌ Analytics chart canvas not found');
            return;
        }

        console.log('📈 Initializing analytics chart...');
        this.analyticsChart = new Chart(ctx.getContext('2d'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Sensor Readings',
                    borderColor: '#ec407a',
                    backgroundColor: 'rgba(236, 64, 122, 0.1)',
                    borderWidth: 3,
                    fill: true,
                    tension: 0.4,
                    pointBackgroundColor: '#ec407a',
                    pointBorderColor: '#ffffff',
                    pointBorderWidth: 2,
                    pointRadius: 3,
                    data: []
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: true,
                        position: 'top',
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false,
                    }
                },
                scales: {
                    x: {
                        display: true,
                        title: {
                            display: true,
                            text: 'Time'
                        },
                        grid: {
                            display: false
                        }
                    },
                    y: {
                        display: true,
                        title: {
                            display: true,
                            text: 'Value'
                        },
                        grid: {
                            color: 'rgba(0, 0, 0, 0.1)'
                        }
                    }
                }
            }
        });
        console.log('✅ Analytics chart initialized');
    }

    setupEventListeners() {
        console.log('🔧 Setting up analytics event listeners...');
        
        // Time range buttons
        document.querySelectorAll('[data-range]').forEach(button => {
            button.addEventListener('click', (e) => {
                this.setRange(e.target.getAttribute('data-range'));
            });
        });

        // Sensor selection
        document.getElementById('sensorSelect').addEventListener('change', (e) => {
            this.currentSensorId = e.target.value;
            if (this.currentSensorId) {
                this.loadAnalyticsData();
            }
        });

        // Apply filters button
        document.getElementById('applyFiltersBtn').addEventListener('click', () => {
            this.loadAnalyticsData();
        });

        // Date validation
        document.getElementById('startDate').addEventListener('change', (e) => {
            this.validateDateRange();
        });

        document.getElementById('endDate').addEventListener('change', (e) => {
            this.validateDateRange();
        });

        console.log('✅ Analytics event listeners setup complete');
    }

    validateDateRange() {
        const startDate = document.getElementById('startDate').value;
        const endDate = document.getElementById('endDate').value;
        
        if (startDate && endDate) {
            if (new Date(startDate) > new Date(endDate)) {
                alert('Start date cannot be after end date');
                document.getElementById('startDate').value = endDate;
            }
            
            // Prevent future dates
            if (new Date(startDate) > new Date()) {
                document.getElementById('startDate').value = this.today;
            }
            if (new Date(endDate) > new Date()) {
                document.getElementById('endDate').value = this.today;
            }
        }
    }

    setRange(range) {
        this.currentRange = range;
        
        // Update active button
        document.querySelectorAll('[data-range]').forEach(btn => {
            btn.classList.remove('active', 'btn-modern');
            btn.classList.add('btn-outline-primary');
        });
        
        const activeBtn = document.querySelector(`[data-range="${range}"]`);
        activeBtn.classList.add('active', 'btn-modern');
        activeBtn.classList.remove('btn-outline-primary');

        // Show/hide custom date range
        const customRangeDiv = document.getElementById('customDateRange');
        if (range === 'custom') {
            customRangeDiv.style.display = 'block';
        } else {
            customRangeDiv.style.display = 'none';
        }

        this.loadAnalyticsData();
    }

    async loadAnalyticsData() {
        if (!this.currentSensorId) {
            this.showError('Please select a sensor first');
            return;
        }

        console.log('📊 Loading analytics data for sensor:', this.currentSensorId);
        
        try {
            let url = `/api/analytics/sensor/${this.currentSensorId}?range=${this.currentRange}`;
            
            // Add custom date range if selected
            if (this.currentRange === 'custom') {
                const startDate = document.getElementById('startDate').value;
                const endDate = document.getElementById('endDate').value;
                
                if (!startDate || !endDate) {
                    this.showError('Please select both start and end dates');
                    return;
                }
                
                url += `&start_date=${startDate}&end_date=${endDate}`;
            }

            const response = await fetch(url);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            console.log('✅ Analytics data loaded:', data);
            
            this.updateChart(data.readings);
            this.updateStatistics(data.statistics);
            this.updateDataSummary(data.readings);
            
        } catch (error) {
            console.error('❌ Error loading analytics data:', error);
            this.showError('Failed to load analytics data: ' + error.message);
        }
    }

    updateChart(readings) {
        if (!this.analyticsChart) return;

        // Group readings by hour for better visualization
        const groupedReadings = this.groupReadingsByTime(readings);
        
        this.analyticsChart.data.labels = groupedReadings.labels;
        this.analyticsChart.data.datasets[0].data = groupedReadings.values;
        
        // Update chart title based on sensor type
        const sensorSelect = document.getElementById('sensorSelect');
        const selectedOption = sensorSelect.options[sensorSelect.selectedIndex];
        const sensorName = selectedOption.text.split(' (')[0];
        
        this.analyticsChart.data.datasets[0].label = sensorName;
        this.analyticsChart.update();
    }

    groupReadingsByTime(readings) {
        if (!readings || readings.length === 0) {
            return { labels: [], values: [] };
        }

        // For large datasets, group by hour; for small datasets, show all
        if (readings.length > 50) {
            const hourlyData = {};
            readings.forEach(reading => {
                const hour = new Date(reading.timestamp).toLocaleDateString() + ' ' + 
                            new Date(reading.timestamp).getHours() + ':00';
                if (!hourlyData[hour]) {
                    hourlyData[hour] = [];
                }
                hourlyData[hour].push(reading.value);
            });

            const labels = Object.keys(hourlyData);
            const values = Object.values(hourlyData).map(hourReadings => 
                hourReadings.reduce((a, b) => a + b, 0) / hourReadings.length
            );

            return { labels, values };
        } else {
            // Show all readings for smaller datasets
            const labels = readings.map(r => new Date(r.timestamp).toLocaleString());
            const values = readings.map(r => r.value);
            return { labels, values };
        }
    }

    updateStatistics(stats) {
        const container = document.getElementById('sensorStatistics');
        
        if (!stats) {
            container.innerHTML = `
                <div class="text-center text-muted py-4">
                    <i class="fas fa-chart-bar fa-2x mb-2"></i>
                    <p>No data available for selected period</p>
                </div>
            `;
            return;
        }

        container.innerHTML = `
            <div class="row text-center">
                <div class="col-6 mb-3">
                    <div class="card bg-light">
                        <div class="card-body py-3">
                            <h6 class="card-title text-muted mb-1">Average</h6>
                            <h4 class="text-primary">${stats.average?.toFixed(2) || '0.00'}</h4>
                        </div>
                    </div>
                </div>
                <div class="col-6 mb-3">
                    <div class="card bg-light">
                        <div class="card-body py-3">
                            <h6 class="card-title text-muted mb-1">Count</h6>
                            <h4 class="text-primary">${stats.count || 0}</h4>
                        </div>
                    </div>
                </div>
                <div class="col-6">
                    <div class="card bg-light">
                        <div class="card-body py-3">
                            <h6 class="card-title text-muted mb-1">Min</h6>
                            <h4 class="text-success">${stats.min?.toFixed(2) || '0.00'}</h4>
                        </div>
                    </div>
                </div>
                <div class="col-6">
                    <div class="card bg-light">
                        <div class="card-body py-3">
                            <h6 class="card-title text-muted mb-1">Max</h6>
                            <h4 class="text-danger">${stats.max?.toFixed(2) || '0.00'}</h4>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    updateDataSummary(readings) {
        const table = document.getElementById('dataSummaryTable');
        
        if (!readings || readings.length === 0) {
            table.querySelector('tbody').innerHTML = `
                <tr>
                    <td colspan="5" class="text-center text-muted">No data available</td>
                </tr>
            `;
            return;
        }

        // Group by day for summary
        const dailyData = {};
        readings.forEach(reading => {
            const date = new Date(reading.timestamp).toLocaleDateString();
            if (!dailyData[date]) {
                dailyData[date] = [];
            }
            dailyData[date].push(reading.value);
        });

        let tableHtml = '';
        Object.keys(dailyData).sort().forEach(date => {
            const values = dailyData[date];
            const avg = values.reduce((a, b) => a + b, 0) / values.length;
            const min = Math.min(...values);
            const max = Math.max(...values);
            
            tableHtml += `
                <tr>
                    <td>${date}</td>
                    <td>${values.length}</td>
                    <td>${avg.toFixed(2)}</td>
                    <td>${min.toFixed(2)}</td>
                    <td>${max.toFixed(2)}</td>
                </tr>
            `;
        });

        table.querySelector('tbody').innerHTML = tableHtml;
    }

    showError(message) {
        // Simple alert for now - you can replace with toast notifications
        alert('Error: ' + message);
    }
}

// Initialize analytics manager
document.addEventListener('DOMContentLoaded', function() {
    console.log('🏠 DOM loaded, initializing analytics...');
    window.analyticsManager = new AnalyticsManager();
});