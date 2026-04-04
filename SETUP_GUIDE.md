# PC Lab Monitor - Quick Setup Guide

## 🚀 Getting Started (5 Minutes)

### Step 1: Start the Server on Replit
1. Click the **Run** button at the top
2. Wait for the server to start (you'll see "PC LAB MONITOR - SERVER STARTED")
3. The web preview will open automatically

### Step 2: Login to Admin Dashboard
1. Use these credentials:
   - **Username**: `admin`
   - **Password**: `admin123`
2. ⚠️ **Important**: Change the password after first login for security

### Step 3: Get Your Configuration Details
After logging in, you'll see:
1. **Server URL** - Copy from your browser address bar (e.g., `https://yourapp.replit.dev`)
2. **API Key** - Displayed at the top of the dashboard (also stored in `client_api.key` on the server)

### Step 4: Save API Key (Prevents Reset on Restart)
1. The key is saved automatically to `client_api.key` in your project so it persists across restarts
2. (Recommended on Replit) Add the key to the **Secrets** tool (🔒 lock icon)
   - Key: `CLIENT_API_KEY`
   - Value: [paste the API key from dashboard]
3. Click "Add Secret" so you can rotate the key easily in the future

### Step 5: Setup Windows Clients
On each lab PC:

1. **Install Python** (if not already installed)
   - Download from [python.org](https://www.python.org)
   - ✅ Check "Add Python to PATH" during installation

2. **Install Required Packages**
   ```bash
   pip install requests psutil pywin32
   ```

3. **Download Client Script**
   - Download `windows_client.py` from this Replit
   - Save it somewhere easy to find (e.g., Desktop)

4. **Configure the Client**
   - Right-click `windows_client.py` → "Edit with Notepad"
   - Find these lines and update them:
   ```python
   SERVER_URL = "http://YOUR_REPLIT_URL"
   API_KEY = "YOUR_API_KEY_HERE"
   ```
   - Replace with your actual values:
   ```python
   SERVER_URL = "https://yourapp.replit.dev"
   API_KEY = "your-actual-api-key-from-dashboard"
   ```
   - Save the file

5. **Test the Client**
   ```bash
   python windows_client.py
   ```
   - You should see "Login successful!" and monitoring will start
   - Press Ctrl+C to stop

6. **Optional: Auto-start on Login**
   - Press `Win + R`, type `shell:startup`, press Enter
   - Create a shortcut to `windows_client.py` in that folder
   - The client will now start automatically when the PC boots

### Running the Server on a Local PC

If you prefer to host the Flask server on your own computer instead of Replit:

1. Install Python 3.10+ on the server PC
2. Open a terminal in the project folder and run:
   ```bash
   python -m venv .venv
   .venv\\Scripts\\activate  # Windows
   pip install -r requirements.txt
   python app.py
   ```
3. Set environment variables before launching when needed:
   - `SESSION_SECRET` for securing admin logins
   - `CLIENT_API_KEY` to supply your own key (otherwise `client_api.key` is used)
   - `FLASK_DEBUG=1` only when troubleshooting

## ✅ Verification

### Check if it's working:
1. Run the client on a Windows PC
2. Open the admin dashboard in your browser
3. You should see the PC appear in "Currently Active PCs"
4. Open some applications on the Windows PC
5. Refresh the dashboard - you'll see the applications and websites being tracked

## 📊 Using the Dashboard

### Active Sessions
- Shows all currently logged-in PCs in real-time
- Auto-refreshes every 5 seconds

### Activity Logs
- Filter by PC name, username, or date
- Click "View Details" on any session to see:
  - Applications used
  - Websites visited
  - Session duration

### API Key Management
- Copy API key directly from dashboard
- Share with new Windows clients as needed

## 🔧 Troubleshooting

### Client won't connect
- ✅ Check `SERVER_URL` is correct (copy from browser)
- ✅ Check `API_KEY` is correct (copy from dashboard)
- ✅ Verify server is running on Replit
- ✅ Check Windows firewall isn't blocking Python

### Dashboard not updating
- ✅ Verify client is running (`python windows_client.py`)
- ✅ Check client console for "Login successful!" message
- ✅ Refresh browser or wait for auto-refresh (5-10 seconds)

### API Key changed after restart
- ✅ Add `CLIENT_API_KEY` to Replit Secrets (see Step 4)
- This keeps the same key across server restarts

## 🔐 Security Notes

- **Default password**: Change immediately after first login
- **API Key**: Keep secure, only share with trusted lab PCs
- **HTTPS**: Replit provides secure connections automatically
- **Session secret**: Set the `SESSION_SECRET` environment variable on the server to protect admin logins
- **Password Storage**: All passwords are hashed with SHA-256

## 📝 Next Steps

When ready to move to local lab server:
1. Export data from SQLite if needed
2. Setup SQL Server Express on lab PC
3. Update `app.py` database connection
4. Run server locally instead of Replit

---

**Need Help?** Check `README.md` for detailed documentation or console logs for error messages.
