// Global State
const state = {
    running: false,
    paused: false,
    cameraSource: 'local',
    cameraId: 0,
    ipCameraUrl: '',
    stats: {
        currentCount: 0,
        totalDetections: 0,
        peakCount: 0,
        crowdAlerts: 0,
        weaponAlerts: 0,
        fps: 0
    },
    presets: []
};

// DOM Elements
const elements = {
    // Buttons
    startBtn: document.getElementById('startBtn'),
    pauseBtn: document.getElementById('pauseBtn'),
    stopBtn: document.getElementById('stopBtn'),
    cameraBtn: document.getElementById('cameraBtn'),
    dashboardBtn: document.getElementById('dashboardBtn'),
    flowBtn: document.getElementById('flowBtn'),
    statsBtn: document.getElementById('statsBtn'),
    peaksBtn: document.getElementById('peaksBtn'),
    trendsBtn: document.getElementById('trendsBtn'),
    screenshotBtn: document.getElementById('screenshotBtn'),
    
    // Toggles
    personDetection: document.getElementById('personDetection'),
    weaponDetection: document.getElementById('weaponDetection'),
    
    // Display
    statusDot: document.getElementById('statusDot'),
    statusText: document.getElementById('statusText'),
    timeDisplay: document.getElementById('timeDisplay'),
    fpsValue: document.getElementById('fpsValue'),
    videoPlaceholder: document.getElementById('videoPlaceholder'),
    videoCanvas: document.getElementById('videoCanvas'),
    
    // Stats
    currentCount: document.getElementById('currentCount'),
    totalDetections: document.getElementById('totalDetections'),
    peakCount: document.getElementById('peakCount'),
    crowdAlerts: document.getElementById('crowdAlerts'),
    weaponAlerts: document.getElementById('weaponAlerts'),
    alertLog: document.getElementById('alertLog'),
    
    // Modals
    cameraModal: document.getElementById('cameraModal'),
    closeModal: document.getElementById('closeModal'),
    presetModal: document.getElementById('presetModal'),
    closePresetModal: document.getElementById('closePresetModal'),
    
    // Camera Dialog
    currentCamera: document.getElementById('currentCamera'),
    quickConnectList: document.getElementById('quickConnectList'),
    savePresetBtn: document.getElementById('savePresetBtn'),
    ipCameraUrl: document.getElementById('ipCameraUrl'),
    connectIpBtn: document.getElementById('connectIpBtn'),
    
    // Preset Dialog
    presetName: document.getElementById('presetName'),
    savePresetConfirm: document.getElementById('savePresetConfirm'),
    cancelPreset: document.getElementById('cancelPreset')
};

// API Configuration
const API_BASE = 'http://localhost:5000/api';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    loadPresets();
    updateClock();
    setInterval(updateClock, 1000);
    
    // Start polling for stats and alerts
    setInterval(updateStatsFromAPI, 1000);
    setInterval(updateAlertsFromAPI, 2000);
});

function initializeApp() {
    // Button Event Listeners
    elements.startBtn.addEventListener('click', startSystem);
    elements.pauseBtn.addEventListener('click', togglePause);
    elements.stopBtn.addEventListener('click', stopSystem);
    elements.cameraBtn.addEventListener('click', showCameraDialog);
    elements.dashboardBtn.addEventListener('click', openDashboard);
    elements.flowBtn.addEventListener('click', showFlowAnalysis);
    elements.statsBtn.addEventListener('click', showZoneStatistics);
    elements.peaksBtn.addEventListener('click', showPeakTimes);
    elements.trendsBtn.addEventListener('click', showTrendReport);
    elements.screenshotBtn.addEventListener('click', takeScreenshot);
    
    // Modal Event Listeners
    elements.closeModal.addEventListener('click', () => hideModal('cameraModal'));
    elements.closePresetModal.addEventListener('click', () => hideModal('presetModal'));
    elements.cameraModal.addEventListener('click', (e) => {
        if (e.target === elements.cameraModal) hideModal('cameraModal');
    });
    
    // Camera Dialog
    elements.savePresetBtn.addEventListener('click', showPresetDialog);
    elements.connectIpBtn.addEventListener('click', connectIpCamera);
    
    // Preset Dialog
    elements.savePresetConfirm.addEventListener('click', savePreset);
    elements.cancelPreset.addEventListener('click', () => hideModal('presetModal'));
    
    // Local Camera Buttons
    document.querySelectorAll('.btn-camera-option').forEach(btn => {
        btn.addEventListener('click', () => {
            const cameraId = btn.getAttribute('data-camera');
            switchToLocalCamera(parseInt(cameraId));
        });
    });
    
    // Detection Toggles
    elements.personDetection.addEventListener('change', async (e) => {
        try {
            await fetch(`${API_BASE}/detection/toggle`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    type: 'person',
                    enabled: e.target.checked
                })
            });
            addAlert(e.target.checked ? 'Person detection enabled' : 'Person detection disabled', 'info');
        } catch (error) {
            console.error('Error toggling person detection:', error);
        }
    });
    
    elements.weaponDetection.addEventListener('change', async (e) => {
        try {
            await fetch(`${API_BASE}/detection/toggle`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    type: 'weapon',
                    enabled: e.target.checked
                })
            });
            addAlert(e.target.checked ? 'Weapon detection enabled' : 'Weapon detection disabled', 'info');
        } catch (error) {
            console.error('Error toggling weapon detection:', error);
        }
    });
    
    addAlert('System initialized', 'success');
}

// System Control Functions
async function startSystem() {
    if (state.running) return;
    
    try {
        const response = await fetch(`${API_BASE}/system/start`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        
        if (data.success) {
            state.running = true;
            state.paused = false;
            
            // Update UI
            elements.startBtn.disabled = true;
            elements.pauseBtn.disabled = false;
            elements.stopBtn.disabled = false;
            elements.screenshotBtn.disabled = false;
            elements.dashboardBtn.disabled = false;
            elements.flowBtn.disabled = false;
            elements.statsBtn.disabled = false;
            elements.peaksBtn.disabled = false;
            elements.trendsBtn.disabled = false;
            
            elements.statusDot.classList.add('active');
            elements.statusText.textContent = 'System Running';
            
            elements.videoPlaceholder.style.display = 'none';
            
            // Start video feed
            startVideoFeed();
            
            addAlert('System started successfully', 'success');
        } else {
            addAlert(data.error || 'Failed to start system', 'danger');
        }
    } catch (error) {
        console.error('Error starting system:', error);
        addAlert('Error starting system', 'danger');
    }
}

async function togglePause() {
    try {
        const response = await fetch(`${API_BASE}/system/pause`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        
        if (data.success) {
            state.paused = data.paused;
            
            if (state.paused) {
                elements.pauseBtn.innerHTML = '<i class="fas fa-play"></i> Resume';
                elements.statusDot.classList.remove('active');
                elements.statusDot.classList.add('paused');
                elements.statusText.textContent = 'System Paused';
                addAlert('System paused', 'warning');
            } else {
                elements.pauseBtn.innerHTML = '<i class="fas fa-pause"></i> Pause';
                elements.statusDot.classList.remove('paused');
                elements.statusDot.classList.add('active');
                elements.statusText.textContent = 'System Running';
                addAlert('System resumed', 'success');
            }
        }
    } catch (error) {
        console.error('Error toggling pause:', error);
        addAlert('Error toggling pause', 'danger');
    }
}

async function stopSystem() {
    if (!state.running) return;
    
    try {
        const response = await fetch(`${API_BASE}/system/stop`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        
        if (data.success) {
            state.running = false;
            state.paused = false;
            
            // Update UI
            elements.startBtn.disabled = false;
            elements.pauseBtn.disabled = true;
            elements.stopBtn.disabled = true;
            elements.screenshotBtn.disabled = true;
            elements.flowBtn.disabled = true;
            elements.statsBtn.disabled = true;
            elements.peaksBtn.disabled = true;
            elements.trendsBtn.disabled = true;
            
            elements.pauseBtn.innerHTML = '<i class="fas fa-pause"></i> Pause';
            elements.statusDot.classList.remove('active', 'paused');
            elements.statusText.textContent = 'System Stopped';
            
            // Stop video feed
            stopVideoFeed();
            elements.videoPlaceholder.style.display = 'flex';
            
            addAlert('System stopped', 'info');
        }
    } catch (error) {
        console.error('Error stopping system:', error);
        addAlert('Error stopping system', 'danger');
    }
}

// Camera Functions
function showCameraDialog() {
    updateCurrentCameraDisplay();
    renderQuickConnect();
    showModal('cameraModal');
}

// Video Feed Functions
let videoFeedImg = null;

function startVideoFeed() {
    console.log('Starting video feed...');
    
    // Create img element for video feed
    if (!videoFeedImg) {
        console.log('Creating video feed image element');
        videoFeedImg = document.createElement('img');
        videoFeedImg.id = 'videoFeedImg';
        videoFeedImg.style.width = '100%';
        videoFeedImg.style.height = '100%';
        videoFeedImg.style.objectFit = 'contain';
        videoFeedImg.style.backgroundColor = '#000';
        
        // Add error handler
        videoFeedImg.onerror = function() {
            console.error('Video feed error - failed to load image');
            addAlert('Video feed connection error', 'danger');
        };
        
        videoFeedImg.onload = function() {
            console.log('Video feed image loaded successfully');
        };
        
        // Find the video container
        const videoContainer = document.querySelector('.video-container');
        if (videoContainer) {
            videoContainer.appendChild(videoFeedImg);
            console.log('Video feed image added to container');
        } else {
            console.error('Video container not found!');
        }
    }
    
    // Set video feed source
    const feedUrl = `${API_BASE}/video/feed?t=${Date.now()}`;
    console.log('Video feed URL:', feedUrl);
    videoFeedImg.src = feedUrl;
    videoFeedImg.style.display = 'block';
    elements.videoCanvas.style.display = 'none';
    elements.videoPlaceholder.style.display = 'none';
    
    console.log('Video feed started');
}

function stopVideoFeed() {
    if (videoFeedImg) {
        videoFeedImg.src = '';
        videoFeedImg.style.display = 'none';
    }
    elements.videoCanvas.style.display = 'none';
}

// API Polling Functions
async function updateStatsFromAPI() {
    if (!state.running) return;
    
    try {
        const response = await fetch(`${API_BASE}/stats`);
        const stats = await response.json();
        
        state.stats = stats;
        updateStats();
    } catch (error) {
        console.error('Error fetching stats:', error);
    }
}

async function updateAlertsFromAPI() {
    if (!state.running) return;
    
    try {
        const response = await fetch(`${API_BASE}/alerts`);
        const alerts = await response.json();
        
        // Update alert log with new alerts
        elements.alertLog.innerHTML = '';
        alerts.forEach(alert => {
            const alertItem = document.createElement('div');
            alertItem.className = `alert-item alert-${alert.level}`;
            alertItem.innerHTML = `
                <span class="alert-time">${alert.timestamp}</span>
                <span class="alert-message">${alert.message}</span>
            `;
            elements.alertLog.appendChild(alertItem);
        });
    } catch (error) {
        console.error('Error fetching alerts:', error);
    }
}

// Camera Functions
function showCameraDialog() {
    updateCurrentCameraDisplay();
    renderQuickConnect();
    showModal('cameraModal');
}

function updateCurrentCameraDisplay() {
    let cameraText = 'Not Connected';
    
    if (state.cameraSource === 'local') {
        cameraText = `LOCAL (Camera ${state.cameraId})`;
    } else if (state.ipCameraUrl) {
        cameraText = `IP (${state.ipCameraUrl})`;
    }
    
    elements.currentCamera.textContent = cameraText;
}

async function switchToLocalCamera(cameraId) {
    if (state.running) {
        addAlert('Stop system before changing camera', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/camera/set`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                type: 'local',
                camera_id: cameraId
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            state.cameraSource = 'local';
            state.cameraId = cameraId;
            state.ipCameraUrl = '';
            
            addAlert(`Camera set to: Local Camera ${cameraId}`, 'success');
            hideModal('cameraModal');
        } else {
            addAlert(data.error || 'Failed to set camera', 'danger');
        }
    } catch (error) {
        console.error('Error setting camera:', error);
        addAlert('Error setting camera', 'danger');
    }
}

async function connectIpCamera() {
    if (state.running) {
        addAlert('Stop system before changing camera', 'warning');
        return;
    }
    
    const url = elements.ipCameraUrl.value.trim();
    
    if (!url) {
        addAlert('Please enter a valid URL', 'danger');
        return;
    }
    
    if (!url.startsWith('http://') && !url.startsWith('https://') && !url.startsWith('rtsp://')) {
        addAlert('URL must start with http://, https://, or rtsp://', 'danger');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/camera/set`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                type: 'ip',
                url: url
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            state.cameraSource = 'ip';
            state.ipCameraUrl = url;
            state.cameraId = 0;
            
            addAlert('Camera set to: IP Camera', 'success');
            hideModal('cameraModal');
        } else {
            addAlert(data.error || 'Failed to set camera', 'danger');
        }
    } catch (error) {
        console.error('Error setting camera:', error);
        addAlert('Error setting camera', 'danger');
    }
}

// Preset Functions
async function loadPresets() {
    try {
        const response = await fetch(`${API_BASE}/camera/presets`);
        const data = await response.json();
        state.presets = data.presets || [];
    } catch (error) {
        console.error('Error loading presets:', error);
        // Use default presets
        state.presets = [
            { name: 'Phone Camera - Living Room', type: 'ip', url: 'http://192.168.1.100:8080/video' },
            { name: 'Phone Camera - Bedroom', type: 'ip', url: 'http://192.168.1.101:8080/video' },
            { name: 'Phone Camera - Office', type: 'ip', url: 'http://192.168.1.102:8080/video' }
        ];
    }
}

function renderQuickConnect() {
    elements.quickConnectList.innerHTML = '';
    
    state.presets.forEach((preset, index) => {
        const btn = document.createElement('button');
        btn.className = 'btn-quick-connect';
        btn.innerHTML = `<i class="fas fa-link"></i> ${preset.name}`;
        btn.addEventListener('click', () => quickConnect(preset));
        elements.quickConnectList.appendChild(btn);
    });
}

async function quickConnect(preset) {
    if (state.running) {
        addAlert('Stop system before changing camera', 'warning');
        return;
    }
    
    if (preset.type === 'ip') {
        try {
            const response = await fetch(`${API_BASE}/camera/set`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    type: 'ip',
                    url: preset.url
                })
            });
            
            const data = await response.json();
            
            if (data.success) {
                state.cameraSource = 'ip';
                state.ipCameraUrl = preset.url;
                state.cameraId = 0;
                elements.ipCameraUrl.value = preset.url;
                
                addAlert(`Connected to: ${preset.name}`, 'success');
                hideModal('cameraModal');
            } else {
                addAlert(data.error || 'Failed to connect', 'danger');
            }
        } catch (error) {
            console.error('Error connecting to preset:', error);
            addAlert('Error connecting to preset', 'danger');
        }
    }
}

function showPresetDialog() {
    if (state.cameraSource !== 'ip' || !state.ipCameraUrl) {
        addAlert('Only IP cameras can be saved as presets', 'warning');
        return;
    }
    
    elements.presetName.value = '';
    showModal('presetModal');
}

async function savePreset() {
    const name = elements.presetName.value.trim();
    
    if (!name) {
        addAlert('Please enter a name', 'warning');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/camera/presets`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                name: name,
                url: state.ipCameraUrl
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            state.presets.push(data.preset);
            addAlert(`Preset saved: ${name}`, 'success');
            hideModal('presetModal');
            hideModal('cameraModal');
        } else {
            addAlert(data.error || 'Failed to save preset', 'danger');
        }
    } catch (error) {
        console.error('Error saving preset:', error);
        addAlert('Error saving preset', 'danger');
    }
}

// Analytics Functions
function openDashboard() {
    addAlert('Opening analytics dashboard...', 'info');
    // In real app, this would open the Streamlit dashboard
    window.open('http://localhost:8501', '_blank');
}

function showFlowAnalysis() {
    addAlert('Flow analysis feature coming soon', 'info');
}

function showZoneStatistics() {
    addAlert('Zone statistics feature coming soon', 'info');
}

function showPeakTimes() {
    addAlert('Peak times feature coming soon', 'info');
}

function showTrendReport() {
    addAlert('Trend report feature coming soon', 'info');
}

async function takeScreenshot() {
    try {
        const response = await fetch(`${API_BASE}/screenshot`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const data = await response.json();
        
        if (data.success) {
            addAlert(`Screenshot saved: ${data.filename}`, 'success');
        } else {
            addAlert(data.error || 'Failed to take screenshot', 'danger');
        }
    } catch (error) {
        console.error('Error taking screenshot:', error);
        addAlert('Error taking screenshot', 'danger');
    }
}

// UI Helper Functions
function showModal(modalId) {
    document.getElementById(modalId).classList.add('active');
}

function hideModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function updateClock() {
    const now = new Date();
    const timeString = now.toLocaleTimeString('en-US', { hour12: false });
    elements.timeDisplay.textContent = timeString;
}

function addAlert(message, type = 'info') {
    const alertItem = document.createElement('div');
    alertItem.className = `alert-item alert-${type}`;
    
    const time = new Date().toLocaleTimeString('en-US', { hour12: false });
    
    alertItem.innerHTML = `
        <span class="alert-time">${time}</span>
        <span class="alert-message">${message}</span>
    `;
    
    elements.alertLog.insertBefore(alertItem, elements.alertLog.firstChild);
    
    // Keep only last 50 alerts
    while (elements.alertLog.children.length > 50) {
        elements.alertLog.removeChild(elements.alertLog.lastChild);
    }
}

function updateStats() {
    elements.currentCount.textContent = state.stats.currentCount;
    elements.totalDetections.textContent = state.stats.totalDetections;
    elements.peakCount.textContent = state.stats.peakCount;
    elements.crowdAlerts.textContent = state.stats.crowdAlerts;
    elements.weaponAlerts.textContent = state.stats.weaponAlerts;
    elements.fpsValue.textContent = state.stats.fps;
}

// Keyboard Shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + S: Start/Stop
    if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        if (state.running) {
            stopSystem();
        } else {
            startSystem();
        }
    }
    
    // Ctrl/Cmd + P: Pause/Resume
    if ((e.ctrlKey || e.metaKey) && e.key === 'p') {
        e.preventDefault();
        if (state.running) {
            togglePause();
        }
    }
    
    // Ctrl/Cmd + C: Camera Dialog
    if ((e.ctrlKey || e.metaKey) && e.key === 'c') {
        e.preventDefault();
        showCameraDialog();
    }
    
    // Escape: Close Modals
    if (e.key === 'Escape') {
        hideModal('cameraModal');
        hideModal('presetModal');
    }
});
