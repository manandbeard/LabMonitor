let currentSessionId = null;
let apiKey = null;

async function loadApiKey() {
    try {
        const response = await fetch('/api/get-client-key');
        const data = await response.json();
        apiKey = data.api_key;
        document.getElementById('api-key-display').textContent = apiKey;
    } catch (error) {
        console.error('Error loading API key:', error);
        document.getElementById('api-key-display').textContent = 'Error loading API key';
    }
}

function copyApiKey() {
    if (apiKey) {
        navigator.clipboard.writeText(apiKey).then(() => {
            alert('API Key copied to clipboard!');
        }).catch(err => {
            console.error('Failed to copy:', err);
        });
    }
}

async function loadActiveSessions() {
    try {
        const response = await fetch('/api/active-sessions');
        const sessions = await response.json();
        
        const container = document.getElementById('active-sessions-list');
        
        if (sessions.length === 0) {
            container.innerHTML = '<div class="empty-state">No active sessions</div>';
            return;
        }
        
        container.innerHTML = sessions.map(session => {
            const loginTime = new Date(session.login_time).toLocaleString();
            return `
                <div class="session-card">
                    <h3>${session.pc_name}</h3>
                    <p><strong>User:</strong> ${session.username}</p>
                    <p><strong>Login:</strong> ${loginTime}</p>
                    <span class="status-badge status-active">Active</span>
                    <button onclick="viewSessionDetails(${session.id})">View Details</button>
                </div>
            `;
        }).join('');
    } catch (error) {
        console.error('Error loading active sessions:', error);
    }
}

async function loadSessions() {
    const pcName = document.getElementById('filter-pc').value;
    const username = document.getElementById('filter-user').value;
    const date = document.getElementById('filter-date').value;
    
    const params = new URLSearchParams();
    if (pcName) params.append('pc_name', pcName);
    if (username) params.append('username', username);
    if (date) params.append('date', date);
    
    try {
        const response = await fetch(`/api/sessions?${params}`);
        const sessions = await response.json();
        
        const container = document.getElementById('sessions-list');
        
        if (sessions.length === 0) {
            container.innerHTML = '<div class="empty-state">No sessions found</div>';
            return;
        }
        
        container.innerHTML = '<div class="sessions-grid">' + sessions.map(session => {
            const loginTime = new Date(session.login_time).toLocaleString();
            const logoutTime = session.logout_time ? new Date(session.logout_time).toLocaleString() : 'Still active';
            const duration = session.session_duration ? formatDuration(session.session_duration) : 'N/A';
            const statusClass = session.is_active ? 'status-active' : 'status-inactive';
            const statusText = session.is_active ? 'Active' : 'Ended';
            const cardClass = session.is_active ? '' : 'inactive';
            
            return `
                <div class="session-card ${cardClass}">
                    <h3>${session.pc_name}</h3>
                    <p><strong>User:</strong> ${session.username}</p>
                    <p><strong>Login:</strong> ${loginTime}</p>
                    <p><strong>Logout:</strong> ${logoutTime}</p>
                    <p><strong>Duration:</strong> ${duration}</p>
                    <span class="status-badge ${statusClass}">${statusText}</span>
                    <button onclick="viewSessionDetails(${session.id})">View Details</button>
                </div>
            `;
        }).join('') + '</div>';
    } catch (error) {
        console.error('Error loading sessions:', error);
    }
}

async function viewSessionDetails(sessionId) {
    currentSessionId = sessionId;
    
    try {
        const [appsResponse, websitesResponse] = await Promise.all([
            fetch(`/api/applications/${sessionId}`),
            fetch(`/api/websites/${sessionId}`)
        ]);
        
        const apps = await appsResponse.json();
        const websites = await websitesResponse.json();
        
        const modalBody = document.getElementById('modal-body');
        
        let html = '<div class="detail-section"><h3>Applications Used</h3>';
        if (apps.length === 0) {
            html += '<p class="empty-state">No applications recorded</p>';
        } else {
            html += apps.map(app => {
                const time = new Date(app.timestamp).toLocaleString();
                return `
                    <div class="detail-item">
                        <p><strong>${app.app_name}</strong></p>
                        ${app.window_title ? `<p>${app.window_title}</p>` : ''}
                        <p style="color: #999; font-size: 0.9em;">${time}</p>
                    </div>
                `;
            }).join('');
        }
        html += '</div>';
        
        html += '<div class="detail-section"><h3>Websites Visited</h3>';
        if (websites.length === 0) {
            html += '<p class="empty-state">No websites recorded</p>';
        } else {
            html += websites.map(site => {
                const time = new Date(site.timestamp).toLocaleString();
                return `
                    <div class="detail-item">
                        <p><strong>${site.url}</strong></p>
                        ${site.title ? `<p>${site.title}</p>` : ''}
                        <p style="color: #999; font-size: 0.9em;">${time}</p>
                    </div>
                `;
            }).join('');
        }
        html += '</div>';
        
        modalBody.innerHTML = html;
        document.getElementById('details-modal').style.display = 'block';
    } catch (error) {
        console.error('Error loading session details:', error);
    }
}

function closeModal() {
    document.getElementById('details-modal').style.display = 'none';
}

function clearFilters() {
    document.getElementById('filter-pc').value = '';
    document.getElementById('filter-user').value = '';
    document.getElementById('filter-date').value = '';
    loadSessions();
}

function formatDuration(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
        return `${hours}h ${minutes}m ${secs}s`;
    } else if (minutes > 0) {
        return `${minutes}m ${secs}s`;
    } else {
        return `${secs}s`;
    }
}

window.onclick = function(event) {
    const modal = document.getElementById('details-modal');
    if (event.target === modal) {
        modal.style.display = 'none';
    }
}

loadApiKey();
loadActiveSessions();
loadSessions();

setInterval(loadActiveSessions, 5000);
setInterval(loadSessions, 10000);
