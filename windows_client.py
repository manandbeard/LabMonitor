"""
Windows PC Lab Monitor Client
This script runs on each Windows PC in the lab and sends activity data to the Flask server.

Requirements:
    pip install requests psutil pywin32

Configuration:
    Update SERVER_URL with your Flask server address
"""

import os
import sys
import time
import json
import requests
from datetime import datetime
import socket

try:
    import psutil
    import win32gui
    import win32process
except ImportError:
    print("ERROR: Required packages not installed!")
    print("Please run: pip install requests psutil pywin32")
    sys.exit(1)

SERVER_URL = "http://YOUR_REPLIT_URL"
API_KEY = "YOUR_API_KEY_HERE"

session_id = None
last_app = None
last_url = None

def get_pc_name():
    """Get the computer name."""
    return socket.gethostname()

def get_username():
    """Get the current logged-in username."""
    return os.getlogin()

def get_active_window():
    """Get information about the currently active window."""
    try:
        window = win32gui.GetForegroundWindow()
        if window:
            title = win32gui.GetWindowText(window)
            _, pid = win32process.GetWindowThreadProcessId(window)
            
            try:
                process = psutil.Process(pid)
                app_name = process.name()
                return app_name, title
            except:
                pass
    except:
        pass
    
    return None, None

def extract_url_from_title(title, app_name):
    """Extract URL from browser window titles."""
    if not title:
        return None
    
    browsers = ['chrome.exe', 'firefox.exe', 'msedge.exe', 'iexplore.exe', 'opera.exe', 'brave.exe']
    
    if app_name.lower() in browsers:
        if ' - ' in title:
            url_part = title.split(' - ')[0]
            if url_part:
                return url_part
    
    return None

def send_login():
    """Send login event to server."""
    global session_id
    
    try:
        data = {
            'pc_name': get_pc_name(),
            'username': get_username()
        }
        
        headers = {'X-API-Key': API_KEY}
        response = requests.post(f"{SERVER_URL}/api/client/login", json=data, headers=headers, timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            session_id = result.get('session_id')
            print(f"Login successful! Session ID: {session_id}")
            return True
        else:
            print(f"Login failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"Error sending login: {e}")
        return False

def send_logout():
    """Send logout event to server."""
    global session_id
    
    if not session_id:
        return
    
    try:
        data = {'session_id': session_id}
        headers = {'X-API-Key': API_KEY}
        response = requests.post(f"{SERVER_URL}/api/client/logout", json=data, headers=headers, timeout=5)
        
        if response.status_code == 200:
            print("Logout successful!")
        else:
            print(f"Logout failed: {response.status_code}")
    except Exception as e:
        print(f"Error sending logout: {e}")

def send_application(app_name, window_title):
    """Send application usage to server."""
    global session_id, last_app
    
    if not session_id or not app_name:
        return
    
    current_app = f"{app_name}:{window_title}"
    if current_app == last_app:
        return
    
    last_app = current_app
    
    try:
        data = {
            'session_id': session_id,
            'app_name': app_name,
            'window_title': window_title
        }
        
        headers = {'X-API-Key': API_KEY}
        response = requests.post(f"{SERVER_URL}/api/client/application", json=data, headers=headers, timeout=5)
        
        if response.status_code == 200:
            print(f"Logged application: {app_name}")
    except Exception as e:
        print(f"Error sending application: {e}")

def send_website(url, title):
    """Send website visit to server."""
    global session_id, last_url
    
    if not session_id or not url:
        return
    
    if url == last_url:
        return
    
    last_url = url
    
    try:
        data = {
            'session_id': session_id,
            'url': url,
            'title': title
        }
        
        headers = {'X-API-Key': API_KEY}
        response = requests.post(f"{SERVER_URL}/api/client/website", json=data, headers=headers, timeout=5)
        
        if response.status_code == 200:
            print(f"Logged website: {url}")
    except Exception as e:
        print(f"Error sending website: {e}")

def monitor():
    """Main monitoring loop."""
    global session_id
    
    print("=" * 50)
    print("PC Lab Monitor - Windows Client")
    print("=" * 50)
    print(f"PC Name: {get_pc_name()}")
    print(f"Username: {get_username()}")
    print(f"Server: {SERVER_URL}")
    print("=" * 50)
    
    if SERVER_URL == "http://YOUR_REPLIT_URL":
        print("\nERROR: Please update SERVER_URL in the script with your Flask server address!")
        print("Example: SERVER_URL = 'https://your-repl-name.your-username.repl.co'")
        sys.exit(1)
    
    if API_KEY == "YOUR_API_KEY_HERE":
        print("\nERROR: Please update API_KEY in the script with your server's API key!")
        print("Get the API key from the server console or from the admin dashboard.")
        sys.exit(1)
    
    if not send_login():
        print("Failed to connect to server. Please check SERVER_URL and try again.")
        sys.exit(1)
    
    print("\nMonitoring started... Press Ctrl+C to stop.")
    
    try:
        while True:
            app_name, window_title = get_active_window()
            
            if app_name:
                send_application(app_name, window_title)
                
                url = extract_url_from_title(window_title, app_name)
                if url:
                    send_website(url, window_title)
            
            time.sleep(3)
    
    except KeyboardInterrupt:
        print("\n\nStopping monitor...")
        send_logout()
        print("Monitor stopped.")

if __name__ == "__main__":
    monitor()
