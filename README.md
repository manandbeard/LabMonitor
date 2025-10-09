# PC Lab Monitor

A Python Flask-based monitoring system for tracking Windows PC lab activities including user logins, applications used, websites visited, and session times.

## System Components

### 1. Flask Server (Runs on Replit)
- Admin dashboard for viewing all activity logs
- REST API for receiving data from Windows clients
- SQLite database for storing activity data
- Real-time monitoring of active PCs

### 2. Windows Client (Runs on each lab PC)
- Monitors user activity (applications, websites, session time)
- Sends data to Flask server automatically
- Runs in the background on each PC

## Quick Start Guide

### Setting Up the Flask Server on Replit

1. **The server is already configured and ready to run!**
   - Just click the "Run" button in Replit
   - The server will start on port 5000

2. **Access the Admin Dashboard**
   - Once running, click the web preview
   - Login with default credentials:
     - Username: `admin`
     - Password: `admin123`

3. **Get Your Server URL**
   - Copy the URL from your browser (e.g., `https://your-repl-name.username.repl.co`)
   - You'll need this for the Windows clients

### Setting Up Windows Clients on Lab PCs

1. **Install Python on each PC**
   - Download Python from python.org
   - Make sure to check "Add Python to PATH" during installation

2. **Install Required Packages**
   ```bash
   pip install requests psutil pywin32
   ```

3. **Download the Client Script**
   - Copy `windows_client.py` from this Replit to each PC
   - Or download it from the Replit interface

4. **Configure the Client**
   - Open `windows_client.py` in a text editor
   - Find line: `SERVER_URL = "http://YOUR_REPLIT_URL"`
   - Replace with your Replit URL: `SERVER_URL = "https://your-repl-name.username.repl.co"`
   - Save the file

5. **Run the Client**
   ```bash
   python windows_client.py
   ```

6. **Optional: Auto-start on Windows Boot**
   - Press `Win + R` and type `shell:startup`
   - Create a shortcut to `windows_client.py` in the startup folder
   - Or create a batch file to run it automatically

## Features

### Admin Dashboard
- **Active Sessions**: See which PCs are currently active
- **Activity Logs**: View all historical sessions
- **Filtering**: Search by PC name, username, or date
- **Session Details**: Click any session to view:
  - Applications used
  - Websites visited
  - Session duration

### Windows Client Monitoring
- **Login Tracking**: Records when users log in/out
- **Application Monitoring**: Tracks which applications are being used
- **Website Tracking**: Monitors websites visited (from browser titles)
- **Session Duration**: Calculates total time spent on PC

## Database Schema

The system uses SQLite with these tables:

- **sessions**: User login/logout times and session duration
- **applications**: Applications used during each session
- **websites**: Websites visited during each session
- **admins**: Admin user credentials

## Migrating to SQL Server Express

When you're ready to move to your local lab PC with SQL Server Express:

1. **Export SQLite data** (if you have test data to keep)
2. **Update database connection** in `app.py`:
   - Replace SQLite connection with SQL Server connection
   - Install `pyodbc` or `pymssql` package
   - Update connection string

3. **Recreate tables** in SQL Server using the same schema

## Security Notes

- **Change default admin password** in production
- Use HTTPS when deploying to production
- Consider implementing proper password hashing (currently using plain text for MVP)
- Add authentication tokens for Windows clients in production

## Troubleshooting

### Windows Client Issues
- **"Required packages not installed"**: Run `pip install requests psutil pywin32`
- **"Failed to connect to server"**: Check SERVER_URL is correct and server is running
- **No data appearing**: Check Windows firewall settings

### Server Issues
- **Port 5000 already in use**: Stop other Flask applications
- **Database errors**: Delete `pc_lab_monitor.db` and restart to recreate

## Support

For issues or questions:
1. Check the console logs on both server and client
2. Verify network connectivity between PCs and server
3. Ensure all required packages are installed

## Future Enhancements

- Data export (CSV, PDF reports)
- Alert system for unauthorized applications
- User/student management interface
- Application usage time statistics
- Screenshot capture capability
