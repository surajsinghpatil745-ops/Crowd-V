// API Configuration
const API_BASE = 'http://localhost:5000/api';

console.log('='.repeat(50));
console.log('CROWD INTEL WEB UI - SCRIPT LOADED v3');
console.log('API Base:', API_BASE);
console.log('='.repeat(50));

// Global State
const state = {
    running: false,
    paused: false,
    cameraType: 'local', // 'local' or 'ip'
    localCameraId: 0,
    ipCameraUrl: '',
    stats: {
        currentCount: 0,
        totalDetections: 0,
        peakCount: 0,
        crowdAlerts: 0,
        weaponAlerts: 0,
        fps: 0
    },
    presets: [],
};

// DOM Elements
const elements = {
    // Camera toggles
    localCameraToggle: document.getElementById('localCameraToggle'),
    ipCameraToggle: document.getElementById('ipCameraToggle'),
    localCameraOptions: document.getElementById('localCameraOptions'),
    ipCameraOptions: document.getElementById('ipCameraOptions'),
    localCameraSelect: document.getElementById('localCameraSelect'),
    ipCameraUrl: document.getElementById('ipCameraUrl'),
    saveIpBtn: document.getElementById('saveIpBtn'),
    presetsBtn: document.getElementById('presetsBtn'),
    
    // Control buttons
    startBtn: document.getElementById('startBtn'),
    pauseBtn: document.getElementById('pauseBtn'),
    stopBtn: document.getElementById('stopBtn'),
    screenshotBtn: document.getElementById('screenshotBtn'),
    dashboardBtn: document.getElementById('dashboardBtn'),
    flowBtn: document.getElementById('flowBtn'),
    statsBtn: document.getElementById('statsBtn'),
    peaksBtn: document.getElementById('peaksBtn'),
    trendsBtn: document.getElementById('trendsBtn'),
    
    // Detection toggles
    personDetection: document.getElementById('personDetection'),
    weaponDetection: document.getElementById('weaponDetection'),
    
    // Display
    statusDot: document.getElementById('statusDot'),
    statusText: document.getElementById('statusText'),
    timeDisplay: document.getElementById('timeDisplay'),
    fpsValue: document.getElementById('fpsValue'),
    videoPlaceholder: document.getElementById('videoPlaceholder'),
    videoFeed: document.getElementById('videoFeed'),
    videoContainer: document.getElementById('videoContainer'),
    
    // Stats
    currentCount: document.getElementById('currentCount'),
    totalDetections: document.getElementById('totalDetections'),
    peakCount: document.getElementById('peakCount'),
    crowdAlerts: document.getElementById('crowdAlerts'),
    weaponAlerts: document.getElementById('weaponAlerts'),
    alertLog: document.getElementById('alertLog'),
    
    // Modals
    presetsModal: document.getElementById('presetsModal'),
    closePresetsModal: document.getElementById('closePresetsModal'),
    addPresetModal: document.getElementById('addPresetModal'),
    closeAddPresetModal: document.getElementById('closeAddPresetModal'),
    presetsList: document.getElementById('presetsList'),
    addPresetBtn: document.getElementById('addPresetBtn'),
    presetName: document.getElementById('presetName'),
    savePresetConfirm: document.getElementById('savePresetConfirm'),
    cancelPreset: document.getElementById('cancelPreset'),
    faceEnrollBtn: document.getElementById('faceEnrollBtn'),
    faceEnrollModal: document.getElementById('faceEnrollModal'),
    closeFaceEnrollModal: document.getElementById('closeFaceEnrollModal'),
    cancelFaceEnroll: document.getElementById('cancelFaceEnroll'),
    faceEnrollName: document.getElementById('faceEnrollName'),
    faceEnrollCategory: document.getElementById('faceEnrollCategory'),
    faceEnrollFile: document.getElementById('faceEnrollFile'),
    faceEnrollFileName: document.getElementById('faceEnrollFileName'),
    faceEnrollResult: document.getElementById('faceEnrollResult'),
    faceEnrollSubmit: document.getElementById('faceEnrollSubmit'),
    faceEnrollMatchCount: document.getElementById('faceEnrollMatchCount'),
    enrollMatchCountBadge: document.getElementById('enrollMatchCountBadge'),
    enrollMatchCountLabel: document.getElementById('enrollMatchCountLabel'),
    faceEnrollMatchDetails: document.getElementById('faceEnrollMatchDetails'),
    enrollMatchDetailsList: document.getElementById('enrollMatchDetailsList'),
    hideEnrollMatchDetails: document.getElementById('hideEnrollMatchDetails'),
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    console.log('Initializing Crowd Intel Web UI...');
    initializeApp();
    loadPresets();
    updateClock();
    setInterval(updateClock, 1000);
    
    // Start polling for stats and alerts when system is running
    setInterval(() => {
        if (state.running) {
            updateStatsFromAPI();
            updateAlertsFromAPI();
        }
    }, 1000);
});

function initializeApp() {
    // Camera toggle listeners
    elements.localCameraToggle.addEventListener('change', handleLocalCameraToggle);
    elements.ipCameraToggle.addEventListener('change', handleIpCameraToggle);
    elements.localCameraSelect.addEventListener('change', handleLocalCameraChange);
    elements.saveIpBtn.addEventListener('click', saveIpCamera);
    elements.presetsBtn.addEventListener('click', showPresetsModal);
    
    // Control button listeners
    elements.startBtn.addEventListener('click', startSystem);
    elements.pauseBtn.addEventListener('click', togglePause);
    elements.stopBtn.addEventListener('click', stopSystem);
    elements.screenshotBtn.addEventListener('click', takeScreenshot);
    elements.dashboardBtn.addEventListener('click', openDashboard);
    elements.flowBtn.addEventListener('click', () => addAlert('Flow analysis feature', 'info'));
    elements.statsBtn.addEventListener('click', () => addAlert('Zone statistics feature', 'info'));
    elements.peaksBtn.addEventListener('click', () => addAlert('Peak times feature', 'info'));
    elements.trendsBtn.addEventListener('click', () => addAlert('Trend report feature', 'info'));
    
    // Detection toggles
    elements.personDetection.addEventListener('change', async (e) => {
        await toggleDetection('person', e.target.checked);
    });
    
    elements.weaponDetection.addEventListener('change', async (e) => {
        await toggleDetection('weapon', e.target.checked);
    });
    
    // Modal listeners
    elements.closePresetsModal.addEventListener('click', () => hideModal('presetsModal'));
    elements.closeAddPresetModal.addEventListener('click', () => hideModal('addPresetModal'));
    elements.addPresetBtn.addEventListener('click', showAddPresetModal);
    elements.savePresetConfirm.addEventListener('click', savePreset);
    elements.cancelPreset.addEventListener('click', () => hideModal('addPresetModal'));

    // Enrollment modal listeners
    elements.faceEnrollBtn.addEventListener('click', showFaceEnrollModal);
    elements.closeFaceEnrollModal.addEventListener('click', hideFaceEnrollModal);
    elements.cancelFaceEnroll.addEventListener('click', hideFaceEnrollModal);
    elements.faceEnrollModal.addEventListener('click', (e) => {
        if (e.target === elements.faceEnrollModal) hideFaceEnrollModal();
    });
    elements.faceEnrollFile.addEventListener('change', handleFaceEnrollFile);
    elements.faceEnrollSubmit.addEventListener('click', enrollPerson);
    elements.faceEnrollMatchCount.addEventListener('click', () => {
        elements.faceEnrollMatchDetails.style.display =
            elements.faceEnrollMatchDetails.style.display === 'none' ? 'block' : 'none';
    });
    elements.hideEnrollMatchDetails.addEventListener('click', () => {
        elements.faceEnrollMatchDetails.style.display = 'none';
    });

    // Click outside modal to close
    elements.presetsModal.addEventListener('click', (e) => {
        if (e.target === elements.presetsModal) hideModal('presetsModal');
    });
    elements.addPresetModal.addEventListener('click', (e) => {
        if (e.target === elements.addPresetModal) hideModal('addPresetModal');
    });
    
    addAlert('System initialized', 'success');
    console.log('✓ App initialized');
}

// Camera Toggle Functions
function handleLocalCameraToggle(e) {
    if (e.target.checked) {
        // Turn off IP camera
        elements.ipCameraToggle.checked = false;
        elements.ipCameraOptions.style.display = 'none';
        elements.localCameraOptions.style.display = 'block';
        state.cameraType = 'local';
        state.localCameraId = parseInt(elements.localCameraSelect.value);
        addAlert('Local camera selected', 'info');
    } else {
        // If turning off local, turn on IP
        elements.ipCameraToggle.checked = true;
        elements.localCameraOptions.style.display = 'none';
        elements.ipCameraOptions.style.display = 'block';
        state.cameraType = 'ip';
        addAlert('IP camera selected', 'info');
    }
}

function handleIpCameraToggle(e) {
    if (e.target.checked) {
        // Turn off local camera
        elements.localCameraToggle.checked = false;
        elements.localCameraOptions.style.display = 'none';
        elements.ipCameraOptions.style.display = 'block';
        state.cameraType = 'ip';
        addAlert('IP camera selected', 'info');
    } else {
        // If turning off IP, turn on local
        elements.localCameraToggle.checked = true;
        elements.ipCameraOptions.style.display = 'none';
        elements.localCameraOptions.style.display = 'block';
        state.cameraType = 'local';
        state.localCameraId = parseInt(elements.localCameraSelect.value);
        addAlert('Local camera selected', 'info');
    }
}

function handleLocalCameraChange(e) {
    state.localCameraId = parseInt(e.target.value);
    addAlert(`Local camera ${state.localCameraId} selected`, 'info');
}

function saveIpCamera() {
    const url = elements.ipCameraUrl.value.trim();
    if (!url) {
        addAlert('Please enter IP camera URL', 'warning');
        return;
    }
    
    if (!url.startsWith('http://') && !url.startsWith('https://') && !url.startsWith('rtsp://')) {
        addAlert('URL must start with http://, https://, or rtsp://', 'danger');
        return;
    }
    
    state.ipCameraUrl = url;
    addAlert('IP camera URL saved', 'success');
}

// System Control Functions
async function startSystem() {
    if (state.running) return;
    
    console.log('Starting system...');
    
    // Validate camera selection
    if (state.cameraType === 'ip' && !state.ipCameraUrl) {
        addAlert('Please enter IP camera URL first', 'warning');
        return;
    }
    
    try {
        // Set camera first
        const cameraData = state.cameraType === 'local' 
            ? { type: 'local', camera_id: state.localCameraId }
            : { type: 'ip', url: state.ipCameraUrl };
        
        console.log('Setting camera:', cameraData);
        const cameraResponse = await fetch(`${API_BASE}/camera/set`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(cameraData)
        });
        
        if (!cameraResponse.ok) {
            const error = await cameraResponse.json();
            throw new Error(error.error || 'Failed to set camera');
        }
        
        // Start system
        console.log('Starting system...');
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
            
            // Start video feed
            startVideoFeed();
            
            addAlert('System started successfully', 'success');
            console.log('✓ System started');
        } else {
            throw new Error(data.error || 'Failed to start system');
        }
    } catch (error) {
        console.error('Error starting system:', error);
        addAlert(`Error: ${error.message}`, 'danger');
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
            
            addAlert('System stopped', 'info');
        }
    } catch (error) {
        console.error('Error stopping system:', error);
        addAlert('Error stopping system', 'danger');
    }
}

// Video Feed Functions
function startVideoFeed() {
    console.log('Starting video feed...');
    
    elements.videoPlaceholder.style.display = 'none';
    elements.videoFeed.style.display = 'block';
    
    // Set video feed source with timestamp to prevent caching
    const feedUrl = `${API_BASE}/video/feed?t=${Date.now()}`;
    console.log('Video feed URL:', feedUrl);
    elements.videoFeed.src = feedUrl;
    
    console.log('✓ Video feed started');
}

function stopVideoFeed() {
    console.log('Stopping video feed...');
    elements.videoFeed.src = '';
    elements.videoFeed.style.display = 'none';
    elements.videoPlaceholder.style.display = 'flex';
}

// API Polling Functions
async function updateStatsFromAPI() {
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
    try {
        const response = await fetch(`${API_BASE}/alerts`);
        const alerts = await response.json();
        
        // Update alert log
        elements.alertLog.innerHTML = '';
        alerts.slice(0, 20).forEach(alert => {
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

// Detection Toggle
async function toggleDetection(type, enabled) {
    try {
        await fetch(`${API_BASE}/detection/toggle`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ type, enabled })
        });
        addAlert(`${type} detection ${enabled ? 'enabled' : 'disabled'}`, 'info');
    } catch (error) {
        console.error('Error toggling detection:', error);
    }
}

// Screenshot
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

// Dashboard
function openDashboard() {
    addAlert('Opening analytics dashboard...', 'info');
    window.open('http://localhost:8501', '_blank');
}

// Presets Functions
async function loadPresets() {
    try {
        const response = await fetch(`${API_BASE}/camera/presets`);
        const data = await response.json();
        state.presets = data.presets || [];
    } catch (error) {
        console.error('Error loading presets:', error);
        state.presets = [];
    }
}

function showPresetsModal() {
    renderPresets();
    showModal('presetsModal');
}

function renderPresets() {
    elements.presetsList.innerHTML = '';
    
    if (state.presets.length === 0) {
        elements.presetsList.innerHTML = '<p style="color: #888; text-align: center;">No presets saved</p>';
        return;
    }
    
    state.presets.forEach(preset => {
        const btn = document.createElement('button');
        btn.className = 'btn btn-success btn-small';
        btn.style.marginBottom = '8px';
        btn.innerHTML = `<i class="fas fa-link"></i> ${preset.name}`;
        btn.addEventListener('click', () => quickConnect(preset));
        elements.presetsList.appendChild(btn);
    });
}

async function quickConnect(preset) {
    if (state.running) {
        addAlert('Stop system before changing camera', 'warning');
        return;
    }
    
    if (preset.type === 'ip') {
        // Switch to IP camera
        elements.localCameraToggle.checked = false;
        elements.ipCameraToggle.checked = true;
        elements.localCameraOptions.style.display = 'none';
        elements.ipCameraOptions.style.display = 'block';
        elements.ipCameraUrl.value = preset.url;
        
        state.cameraType = 'ip';
        state.ipCameraUrl = preset.url;
        
        addAlert(`Connected to: ${preset.name}`, 'success');
        hideModal('presetsModal');
    }
}

function showAddPresetModal() {
    if (state.cameraType !== 'ip' || !state.ipCameraUrl) {
        addAlert('Only IP cameras can be saved as presets', 'warning');
        return;
    }
    
    elements.presetName.value = '';
    showModal('addPresetModal');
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
            hideModal('addPresetModal');
            hideModal('presetsModal');
        } else {
            addAlert(data.error || 'Failed to save preset', 'danger');
        }
    } catch (error) {
        console.error('Error saving preset:', error);
        addAlert('Error saving preset', 'danger');
    }
}

// Escape HTML to prevent XSS when rendering match names/categories
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Face Enrollment Modal Functions
function showFaceEnrollModal() {
    elements.faceEnrollName.value = '';
    elements.faceEnrollCategory.value = 'vip';
    elements.faceEnrollFile.value = '';
    elements.faceEnrollFileName.textContent = 'No photo selected.';
    elements.faceEnrollResult.textContent = '';
    elements.faceEnrollSubmit.disabled = true;
    elements.faceEnrollMatchCount.style.display = 'none';
    elements.faceEnrollMatchDetails.style.display = 'none';
    elements.enrollMatchDetailsList.innerHTML = '';
    showModal('faceEnrollModal');
}

function hideFaceEnrollModal() {
    hideModal('faceEnrollModal');
    elements.faceEnrollName.value = '';
    elements.faceEnrollFile.value = '';
    elements.faceEnrollSubmit.disabled = true;
    elements.faceEnrollMatchCount.style.display = 'none';
    elements.faceEnrollMatchDetails.style.display = 'none';
    elements.enrollMatchDetailsList.innerHTML = '';
}

function handleFaceEnrollFile(event) {
    const file = event.target.files && event.target.files[0];
    if (!file) {
        elements.faceEnrollFileName.textContent = 'No photo selected.';
        elements.faceEnrollSubmit.disabled = true;
        return;
    }
    if (!file.type || !file.type.startsWith('image/')) {
        elements.faceEnrollFileName.textContent = 'Choose a valid image file.';
        elements.faceEnrollSubmit.disabled = true;
        return;
    }
    if (file.size > 5 * 1024 * 1024) {
        elements.faceEnrollFileName.textContent = 'Image is too large; maximum size is 5 MB.';
        elements.faceEnrollSubmit.disabled = true;
        return;
    }

    elements.faceEnrollFileName.textContent = file.name;
    elements.faceEnrollSubmit.disabled = !elements.faceEnrollName.value.trim();
}

elements.faceEnrollName.addEventListener('input', () => {
    elements.faceEnrollSubmit.disabled = !elements.faceEnrollName.value.trim() || !elements.faceEnrollFile.files?.[0];
});

async function enrollPerson() {
    const name = elements.faceEnrollName.value.trim();
    const category = elements.faceEnrollCategory.value;
    const file = elements.faceEnrollFile.files && elements.faceEnrollFile.files[0];
    if (!name || !file) return;

    elements.faceEnrollSubmit.disabled = true;
    elements.faceEnrollSubmit.textContent = 'Enrolling…';
    elements.faceEnrollResult.textContent = 'Enrolling and searching for duplicates…';
    elements.faceEnrollMatchCount.style.display = 'none';
    elements.faceEnrollMatchDetails.style.display = 'none';
    elements.enrollMatchDetailsList.innerHTML = '';

    try {
        const formData = new FormData();
        formData.append('name', name);
        formData.append('category', category);
        formData.append('image', file);
        const response = await fetch(`${API_BASE}/faces/enroll`, {
            method: 'POST',
            body: formData
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.error || 'Face enrollment failed.');

        if (data.status === 'enrolled') {
            const person = data.person || {};
            const count = data.count || 0;
            const matches = data.matches || [];
            const duplicate = data.duplicate_found || false;

            if (duplicate) {
                elements.faceEnrollResult.textContent =
                    `⚠️ Enrolled "${person.name}" but this face matches ${count} existing profile${count === 1 ? '' : 's'}. Click the number below for details.`;
                elements.faceEnrollResult.style.color = '#ff6b6b';
            } else {
                elements.faceEnrollResult.textContent =
                    `✓ Enrolled "${person.name}" (ID ${person.id}). No duplicate matches found.`;
                elements.faceEnrollResult.style.color = '#4caf50';
            }

            if (count > 0) {
                elements.enrollMatchCountBadge.textContent = count;
                elements.enrollMatchCountLabel.textContent = count === 1 ? 'face match' : 'face matches';
                elements.faceEnrollMatchCount.style.display = 'inline-flex';

                elements.enrollMatchDetailsList.innerHTML = '';
                matches.forEach(m => {
                    const item = document.createElement('div');
                    item.className = 'match-detail-item';
                    item.innerHTML = `
                        <div>
                            <span class="match-detail-name">${escapeHtml(m.name)}</span>
                            ${m.category ? `<span class="match-detail-category">${escapeHtml(m.category)}</span>` : ''}
                        </div>
                        <span class="match-detail-distance">${m.face_distance.toFixed(3)}</span>
                    `;
                    elements.enrollMatchDetailsList.appendChild(item);
                });
            }

            addAlert(`Person enrolled: ${person.name} (ID ${person.id})${duplicate ? ' - duplicate detected' : ''}`, duplicate ? 'warning' : 'success');
        } else {
            elements.faceEnrollResult.textContent = data.error || 'Enrollment failed.';
            elements.faceEnrollResult.style.color = '#ff6b6b';
        }
    } catch (error) {
        elements.faceEnrollResult.textContent = error.message || 'Face enrollment failed.';
        elements.faceEnrollResult.style.color = '#ff6b6b';
    } finally {
        elements.faceEnrollSubmit.textContent = 'Enroll';
        elements.faceEnrollSubmit.disabled = !elements.faceEnrollName.value.trim() || !elements.faceEnrollFile.files?.[0];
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

function addAlert(message, level = 'info') {
    const alertItem = document.createElement('div');
    alertItem.className = `alert-item alert-${level}`;
    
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
    elements.currentCount.textContent = state.stats.current_count || 0;
    elements.totalDetections.textContent = state.stats.total_detections || 0;
    elements.peakCount.textContent = state.stats.peak_count || 0;
    elements.crowdAlerts.textContent = state.stats.crowd_alerts || 0;
    elements.weaponAlerts.textContent = state.stats.weapon_alerts || 0;
    elements.fpsValue.textContent = state.stats.fps || 0;
}

// Keyboard Shortcuts
document.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        if (state.running) {
            stopSystem();
        } else {
            startSystem();
        }
    }
    
    if ((e.ctrlKey || e.metaKey) && e.key === 'p') {
        e.preventDefault();
        if (state.running) {
            togglePause();
        }
    }
    
    if (e.key === 'Escape') {
        hideModal('presetsModal');
        hideModal('addPresetModal');
    }
});

console.log('✓ Script loaded');
