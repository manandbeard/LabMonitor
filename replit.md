# PC Lab Monitor Project

## Overview
A Flask-based monitoring system for tracking Windows PC lab activities. The system consists of a Flask web server (running on Replit) that provides an admin dashboard, and Python client scripts that run on individual Windows PCs to collect and send activity data.

## Current State
- **Status**: MVP Complete and Running
- **Framework**: Python Flask
- **Database**: SQLite (designed for easy migration to SQL Server Express)
- **Last Updated**: October 9, 2025

## Project Architecture

### Flask Server Components
1. **app.py** - Main Flask application with:
   - Admin authentication system
   - REST API endpoints for receiving client data
   - Database initialization and management
   - Admin dashboard routes

2. **Database Schema** (SQLite):
   - `sessions` - User login/logout times and session duration
   - `applications` - Applications used during sessions
   - `websites` - Websites visited during sessions
   - `admins` - Admin user credentials

3. **Templates**:
   - `login.html` - Admin login page
   - `dashboard.html` - Admin dashboard for viewing activity logs

4. **Static Files**:
   - `css/style.css` - Styling for all pages
   - `js/dashboard.js` - Dashboard interactivity and API calls

### Windows Client
- **windows_client.py** - Python script that:
  - Monitors active applications and windows
  - Extracts website URLs from browser titles
  - Sends data to Flask server via REST API
  - Tracks session start/end times

## Key Features

### Admin Dashboard
- Real-time view of active PC sessions
- Historical activity logs with filtering (by PC name, username, date)
- Detailed session views showing applications and websites
- Auto-refresh for active sessions every 5 seconds

### Activity Tracking
- Windows user login/logout tracking
- Application usage monitoring
- Website visit tracking (from browser window titles)
- Session duration calculation

## API Endpoints

### Admin Routes (require login)
- `GET /` - Redirect to dashboard or login
- `GET /login` - Admin login page
- `POST /login` - Process login
- `GET /logout` - Logout admin
- `GET /dashboard` - Admin dashboard
- `GET /api/sessions` - Get sessions with optional filters
- `GET /api/applications/<session_id>` - Get applications for session
- `GET /api/websites/<session_id>` - Get websites for session
- `GET /api/active-sessions` - Get currently active sessions

### Client API Routes (no auth required)
- `POST /api/client/login` - Record PC login
- `POST /api/client/logout` - Record PC logout
- `POST /api/client/application` - Log application usage
- `POST /api/client/website` - Log website visit

## Dependencies
- Flask 3.1.2
- Flask-CORS 6.0.1
- SQLite3 (built-in)

### Windows Client Dependencies
- requests
- psutil
- pywin32

## Default Credentials
- Username: `admin`
- Password: `admin123`

## Deployment Notes

### Replit (Current)
- Server runs on port 5000
- Uses SESSION_SECRET from environment
- Database file: `pc_lab_monitor.db`

### Future Migration to Local Lab PC
- Replace SQLite with SQL Server Express
- Update connection string in app.py
- Install pyodbc or pymssql
- Recreate database schema in SQL Server

## User Preferences
- User prefers step-by-step guidance with explanations
- Non-technical background (minimal networking/database experience)
- Wants plain language explanations

## Recent Changes
- October 9, 2025: Initial MVP created with all core features
  - Flask server with admin authentication (password hashing with SHA-256)
  - API key authentication for Windows clients to prevent unauthorized data
  - SQLite database with complete schema
  - Admin dashboard with real-time monitoring (auto-refresh every 5-10 seconds)
  - API key display in dashboard for easy client configuration
  - Windows client script for activity tracking with API key support
  - Complete documentation and setup instructions
  
## Security Implementations
- Admin passwords hashed using SHA-256
- API key requirement for all client endpoints (prevents unauthorized data injection)
- Session-based authentication for admin dashboard
- API key displayed in admin dashboard and server console
- Default credentials require change for production use
