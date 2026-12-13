#!/bin/bash
# dragoniOS_integration.sh
# This script helps with iOS device integration for Project DragoniOS

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored status messages
print_status() {
    echo -e "${BLUE}[*]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[+]${NC} $1"
}

print_error() {
    echo -e "${RED}[-]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

# Create workspace directories
WORKSPACE_DIR="/Users/nexus/Desktop/DragoniOS_workspace"
mkdir -p "$WORKSPACE_DIR/firmware"
mkdir -p "$WORKSPACE_DIR/tools"
mkdir -p "$WORKSPACE_DIR/output"
mkdir -p "$WORKSPACE_DIR/sparse_bundles"

# Function to check for connected iOS devices
check_ios_devices() {
    print_status "Checking for connected iOS devices..."
    
    # Check if idevice_id is available (from libimobiledevice)
    if command -v idevice_id &> /dev/null; then
        DEVICES=$(idevice_id -l)
        if [ -z "$DEVICES" ]; then
            print_warning "No iOS devices detected."
            return 1
        else
            print_success "Found iOS devices:"
            for device in $DEVICES; do
                DEVICE_INFO=$(ideviceinfo -u "$device" 2>/dev/null)
                DEVICE_NAME=$(echo "$DEVICE_INFO" | grep "DeviceName:" | awk '{print $2}')
                PRODUCT_TYPE=$(echo "$DEVICE_INFO" | grep "ProductType:" | awk '{print $2}')
                IOS_VERSION=$(echo "$DEVICE_INFO" | grep "ProductVersion:" | awk '{print $2}')
                echo "  - $DEVICE_NAME ($PRODUCT_TYPE, iOS $IOS_VERSION) - UDID: $device"
            done
            return 0
        fi
    else
        # Fallback to system_profiler
        DEVICES=$(system_profiler SPUSBDataType 2>/dev/null | grep -A 15 "iPhone" | grep "Serial Number" | awk '{print $3}')
        if [ -z "$DEVICES" ]; then
            print_warning "No iOS devices detected."
            return 1
        else
            print_success "Found iOS devices (limited information available):"
            system_profiler SPUSBDataType 2>/dev/null | grep -A 15 "iPhone" | grep -E "Product ID|Serial Number"
            return 0
        fi
    fi
}

# Function to create a sparse bundle for iOS device
create_sparse_bundle() {
    print_status "Creating sparse bundle for iOS device integration..."
    
    # Ask for size
    read -p "Enter size for sparse bundle in GB (default: 5): " BUNDLE_SIZE
    BUNDLE_SIZE=${BUNDLE_SIZE:-5}
    
    # Create sparse bundle
    BUNDLE_NAME="DragoniOS_$(date +%Y%m%d_%H%M%S).sparsebundle"
    BUNDLE_PATH="$WORKSPACE_DIR/sparse_bundles/$BUNDLE_NAME"
    
    print_status "Creating $BUNDLE_SIZE GB sparse bundle at $BUNDLE_PATH..."
    hdiutil create -size ${BUNDLE_SIZE}g -fs APFS -volname "DragoniOS" -type SPARSEBUNDLE "$BUNDLE_PATH"
    
    if [ $? -eq 0 ]; then
        print_success "Sparse bundle created successfully."
        
        # Mount the sparse bundle
        print_status "Mounting sparse bundle..."
        hdiutil attach "$BUNDLE_PATH"
        
        if [ $? -eq 0 ]; then
            print_success "Sparse bundle mounted at /Volumes/DragoniOS"
            
            # Create directory structure in the sparse bundle
            mkdir -p "/Volumes/DragoniOS/firmware"
            mkdir -p "/Volumes/DragoniOS/tools"
            mkdir -p "/Volumes/DragoniOS/output"
            mkdir -p "/Volumes/DragoniOS/synapse"
            
            # Copy necessary tools
            if [ -f "/Applications/checkra1n.app/Contents/MacOS/checkra1n" ]; then
                cp "/Applications/checkra1n.app/Contents/MacOS/checkra1n" "/Volumes/DragoniOS/tools/"
                cp "/Applications/checkra1n.app/Contents/MacOS/libfatman.dylib" "/Volumes/DragoniOS/tools/"
                print_success "Copied checkra1n to sparse bundle."
            fi
            
            return 0
        else
            print_error "Failed to mount sparse bundle."
            return 1
        fi
    else
        print_error "Failed to create sparse bundle."
        return 1
    fi
}

# Function to create synapse_landing file
create_synapse_landing() {
    print_status "Creating synapse_landing file..."
    
    # Check if sparse bundle is mounted
    if [ ! -d "/Volumes/DragoniOS" ]; then
        print_error "DragoniOS volume not mounted. Please mount the sparse bundle first."
        return 1
    fi
    
    # Create synapse_landing.py
    cat > "/Volumes/DragoniOS/synapse/synapse_landing.py" << 'EOF'
#!/usr/bin/env python3
"""
Synapse Landing - Bridge for iOS device communication
This script establishes a secure connection between macOS and iOS device
"""

import os
import sys
import json
import time
import socket
import hashlib
import argparse
import subprocess
import logging
from logging.handlers import RotatingFileHandler
import threading
import ssl
import uuid

# Configure logging
log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../logs")
os.makedirs(log_dir, exist_ok=True)
log_file = os.path.join(log_dir, "synapse_landing.log")

logger = logging.getLogger("SynapseLanding")
logger.setLevel(logging.INFO)
handler = RotatingFileHandler(log_file, maxBytes=10485760, backupCount=5)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

class SynapseLanding:
    """Bridge class for iOS device communication"""
    
    def __init__(self, config_path=None):
        """Initialize the Synapse Landing"""
        self.config_path = config_path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        self.config = self._load_config()
        self.session_id = self._generate_session_id()
        self.device_info = None
        self.is_connected = False
        self.local_server = None
        self.server_thread = None
        self.local_port = self.config.get("local_port", 5152)
        
        logger.info(f"Synapse Landing initialized with session {self.session_id}")
    
    def _load_config(self):
        """Load configuration from file or create default"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Error loading config: {str(e)}")
                return self._create_default_config()
        else:
            return self._create_default_config()
    
    def _create_default_config(self):
        """Create default configuration"""
        config = {
            "local_port": 5152,
            "connection_timeout": 60,
            "log_level": "INFO",
            "trusted_devices": []
        }
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        
        try:
            with open(self.config_path, 'w') as f:
                json.dump(config, f, indent=2)
            logger.info(f"Created default config at {self.config_path}")
        except Exception as e:
            logger.error(f"Error creating default config: {str(e)}")
        
        return config
    
    def _generate_session_id(self):
        """Generate a unique session ID"""
        timestamp = str(time.time())
        hostname = socket.gethostname()
        unique_str = f"{timestamp}-{hostname}-{os.getpid()}"
        return hashlib.sha256(unique_str.encode()).hexdigest()[:12]
    
    def detect_ios_devices(self):
        """Detect connected iOS devices"""
        try:
            # Try using libimobiledevice if available
            result = subprocess.run(["idevice_id", "-l"], capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                devices = result.stdout.strip().split('\n')
                logger.info(f"Detected {len(devices)} iOS device(s)")
                
                # Get detailed info for the first device
                if devices:
                    udid = devices[0]
                    info_result = subprocess.run(["ideviceinfo", "-u", udid], capture_output=True, text=True)
                    if info_result.returncode == 0:
                        # Parse the device info
                        info_lines = info_result.stdout.strip().split('\n')
                        device_info = {}
                        for line in info_lines:
                            if ': ' in line:
                                key, value = line.split(': ', 1)
                                device_info[key] = value
                        
                        self.device_info = device_info
                        logger.info(f"Connected to device: {device_info.get('DeviceName', 'Unknown')} ({device_info.get('ProductType', 'Unknown')})")
                        return device_info
            
            # Fallback to system_profiler
            result = subprocess.run(["system_profiler", "SPUSBDataType"], capture_output=True, text=True)
            if result.returncode == 0:
                if "iPhone" in result.stdout or "iPad" in result.stdout:
                    logger.info("Detected iOS device via system_profiler")
                    return {"DeviceDetected": "Yes", "DetailedInfo": "Limited information available"}
            
            logger.warning("No iOS devices detected")
            return None
        except Exception as e:
            logger.error(f"Error detecting iOS devices: {str(e)}")
            return None
    
    def start_local_server(self):
        """Start a local HTTP server for device communication"""
        from http.server import HTTPServer, BaseHTTPRequestHandler
        import threading
        
        class DeviceHandler(BaseHTTPRequestHandler):
            landing_instance = self
            
            def do_GET(self):
                if self.path == '/status':
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    status = {
                        "status": "active",
                        "connected": self.landing_instance.is_connected,
                        "session_id": self.landing_instance.session_id,
                        "device_info": self.landing_instance.device_info
                    }
                    self.wfile.write(json.dumps(status).encode())
                elif self.path == '/connect':
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html')
                    self.end_headers()
                    html = f"""
                    <html><body>
                    <h2>Synapse Landing - iOS Device Connection</h2>
                    <p>Session ID: {self.landing_instance.session_id}</p>
                    <div id="status">Checking for iOS devices...</div>
                    <script>
                        function checkStatus() {{
                            fetch('/status')
                                .then(response => response.json())
                                .then(data => {{
                                    let statusDiv = document.getElementById('status');
                                    if (data.connected) {{
                                        statusDiv.innerHTML = '<p style="color:green">Connected to device: ' + 
                                            (data.device_info ? data.device_info.DeviceName || 'iOS Device' : 'iOS Device') + '</p>';
                                    }} else {{
                                        statusDiv.innerHTML = '<p style="color:red">No device connected</p>';
                                    }}
                                }});
                        }}
                        setInterval(checkStatus, 2000);
                        checkStatus();
                    </script>
                    </body></html>
                    """
                    self.wfile.write(html.encode())
                else:
                    self.send_response(404)
                    self.end_headers()
        
        def run_server():
            server_address = ('', self.local_port)
            self.local_server = HTTPServer(server_address, DeviceHandler)
            
            # Attempt to use SSL if certificates exist
            cert_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cert.pem")
            key_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "key.pem")
            
            if os.path.exists(cert_path) and os.path.exists(key_path):
                self.local_server.socket = ssl.wrap_socket(
                    self.local_server.socket,
                    keyfile=key_path,
                    certfile=cert_path,
                    server_side=True
                )
                logger.info(f"HTTPS server started on port {self.local_port}")
            else:
                logger.info(f"HTTP server started on port {self.local_port} (SSL certificates not found)")
                
            self.local_server.serve_forever()
        
        self.server_thread = threading.Thread(target=run_server, daemon=True)
        self.server_thread.start()
        logger.info(f"Local server thread started on port {self.local_port}")
        return True
    
    def start_device_monitor(self):
        """Start monitoring for iOS device connections"""
        def monitor_loop():
            logger.info("Starting device monitor loop")
            while True:
                try:
                    device_info = self.detect_ios_devices()
                    if device_info:
                        self.device_info = device_info
                        self.is_connected = True
                    else:
                        self.is_connected = False
                        self.device_info = None
                    
                    # Sleep before checking again
                    time.sleep(5)
                except Exception as e:
                    logger.error(f"Error in device monitor loop: {str(e)}")
                    time.sleep(5)
        
        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()
        logger.info("Device monitor started")
        return monitor_thread
    
    def shutdown(self):
        """Clean shutdown of the landing"""
        logger.info("Shutting down Synapse Landing")
        if self.local_server:
            self.local_server.shutdown()
        if self.server_thread and self.server_thread.is_alive():
            self.server_thread.join(timeout=5)
        logger.info("Synapse Landing shutdown complete")

def main():
    """Main function to run the landing as a standalone script"""
    parser = argparse.ArgumentParser(description="Synapse Landing - iOS Device Bridge")
    parser.add_argument("--config", help="Path to configuration file")
    parser.add_argument("--port", help="Local server port", type=int, default=5152)
    args = parser.parse_args()
    
    landing = SynapseLanding(config_path=args.config)
    
    if args.port:
        landing.local_port = args.port
    
    try:
        # Start local server
        landing.start_local_server()
        
        # Start device monitor
        monitor_thread = landing.start_device_monitor()
        
        # Print connection URL
        print(f"Synapse Landing running with session ID: {landing.session_id}")
        print(f"Visit http://localhost:{landing.local_port}/connect to view connection status")
        
        # Initial device check
        device_info = landing.detect_ios_devices()
        if device_info:
            print("iOS device detected!")
            if isinstance(device_info, dict) and "DeviceName" in device_info:
                print(f"Connected to: {device_info['DeviceName']} ({device_info.get('ProductType', 'Unknown')})")
                print(f"iOS Version: {device_info.get('ProductVersion', 'Unknown')}")
        else:
            print("No iOS devices detected. Connect a device and it will be detected automatically.")
        
        # Keep the script running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("Shutting down...")
    finally:
        landing.shutdown()

if __name__ == "__main__":
    main()
EOF
    
    # Make the script executable
    chmod +x "/Volumes/DragoniOS/synapse/synapse_landing.py"
    
    print_success "Created synapse_landing.py in /Volumes/DragoniOS/synapse/"
    return 0
}

# Function to check for Working Copy app
check_working_copy() {
    print_status "Checking for Working Copy app..."
    
    if [ -d "/Applications/Working Copy.app" ]; then
        print_success "Working Copy app found."
        return 0
    else
        print_warning "Working Copy app not found. This is recommended for Git integration."
        return 1
    fi
}

# Main menu function
show_menu() {
    clear
    echo "=================================================="
    echo "  Project DragoniOS - iOS Integration Tool"
    echo "=================================================="
    echo ""
    echo "1. Check for connected iOS devices"
    echo "2. Create sparse bundle for iOS device"
    echo "3. Create synapse_landing file"
    echo "4. Check for Working Copy app"
    echo "5. Launch checkra1n in CLI mode"
    echo "6. Exit"
    echo ""
    read -p "Enter your choice [1-6]: " choice
    
    case $choice in
        1) check_ios_devices; press_enter_to_continue ;;
        2) create_sparse_bundle; press_enter_to_continue ;;
        3) create_synapse_landing; press_enter_to_continue ;;
        4) check_working_copy; press_enter_to_continue ;;
        5) bash /Users/nexus/Desktop/launch_checkra1n_cli.sh; press_enter_to_continue ;;
        6) exit 0 ;;
        *) print_error "Invalid choice"; press_enter_to_continue ;;
    esac
}

# Helper function to pause
press_enter_to_continue() {
    echo ""
    read -p "Press Enter to continue..."
    show_menu
}

# Start the menu
show_menu
