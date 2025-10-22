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
   - **IMPORTANT**: Change the default password after first login for security

3. **Get Your Server URL and API Key**
   - Copy the URL from your browser (e.g., `https://your-repl-name.username.repl.co`)
   - After logging in, the dashboard will display the **API Key** - copy this key
   - Alternative: Check the server console logs for the API Key
   - You'll need both the URL and API Key for the Windows clients
   - The server writes the key to `client_api.key` so it persists across restarts
   - **Important**: If you prefer to manage the key manually, set the environment variable `CLIENT_API_KEY`
     or update `client_api.key` with the desired value

### Running the Flask Server on a Local PC

If you are hosting the server on your own computer instead of Replit:

1. **Create a virtual environment (recommended)**
   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate  # On Windows
   source .venv/bin/activate    # On macOS/Linux
   ```
2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Launch the server**
   ```bash
   python app.py
   ```
4. **Optional configuration**
   - Set `SESSION_SECRET` to a long random string to secure admin sessions
   - Set `CLIENT_API_KEY` if you want to use a custom API key instead of the auto-generated one
   - Set `FLASK_DEBUG=1` only when you are actively debugging the server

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
   - Find line: `API_KEY = "YOUR_API_KEY_HERE"`
   - Replace with the API key from step 3: `API_KEY = "your-actual-api-key"`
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

## Security Features

- **Password Hashing**: Admin passwords are hashed using SHA-256
- **API Key Authentication**: Windows clients must provide a valid API key to send data
- **Session Management**: Admin sessions are secured with Flask session management
- **Default Credentials**: Username: `admin`, Password: `admin123` (change after first login)

## Security Best Practices

- **Change default admin password** immediately after first login
- **Keep API Key secure** - only share with trusted Windows clients
- **Use HTTPS** in production (Replit provides this automatically)
- **Rotate the API key** by updating `CLIENT_API_KEY` or `client_api.key` and distributing the new key to clients
- **Set a unique `SESSION_SECRET`** environment variable before deployment so admin cookies are protected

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
