"""
System Tray Application for Windows Smart Wi-Fi Auto Switcher.
Wraps the main logic in a GUI-less tray icon.
"""
import threading
import time
import os
import sys
from PIL import Image, ImageDraw
import pystray
from pystray import MenuItem as item
import logging
import utils
import config
from wifi_manager import WifiManager
from portal_manager import PortalManager

# Ensure src directory is in path
sys.path.append(os.path.join(os.path.dirname(__file__)))

class WifiSwitcherApp:
    def __init__(self):
        self.logger = utils.setup_logging()
        self.running = True
        self.icon = None
        self.manager = WifiManager()
        self.portal = PortalManager()
        self.status_message = "Initializing..."
        
    def create_image(self, color="green"):
        """Creates a simple colored circle icon."""
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), (255, 255, 255))
        dc = ImageDraw.Draw(image)
        dc.rectangle((0, 0, width, height), fill=(255, 255, 255))
        dc.ellipse((10, 10, width-10, height-10), fill=color)
        return image

    def run_scheduler(self):
        """Runs the main logic loop in a separate thread."""
        self.logger.info("Starting background monitor...")
        
        while self.running:
            try:
                # 1. Check Connectivity
                connected_ssid, current_signal = self.manager.get_current_connection_info()
                has_internet = utils.check_internet()
                
                # Update Status for Tooltip
                if connected_ssid:
                     self.status_message = f"Connected: {connected_ssid} ({current_signal}%)\nInternet: {'Yes' if has_internet else 'No'}"
                     # Update icon color based on health
                     if has_internet and current_signal >= config.SIGNAL_QUALITY_GOOD:
                         self.icon.icon = self.create_image("green")
                     elif not has_internet:
                         self.icon.icon = self.create_image("red")
                     else:
                         self.icon.icon = self.create_image("orange")
                else:
                     self.status_message = "Not Connected"
                     self.icon.icon = self.create_image("gray")

                # TEST MODE OVERRIDE
                if config.TEST_MODE:
                     current_signal = 10
                
                # 2. Logic Decision Tree
                
                if has_internet and current_signal >= config.SIGNAL_QUALITY_GOOD:
                    time.sleep(config.CHECK_INTERVAL_IDLE)
                    continue

                # --- NEW: Captive Portal Check ---
                # If we are connected but have no internet, maybe we just need to login?
                if connected_ssid and not has_internet:
                     self.logger.info("Connected but no internet. Checking for captive portal...")
                     if self.portal.attempt_login(connected_ssid):
                         self.icon.notify(f"Attempted login for {connected_ssid}", "Captive Portal")
                         time.sleep(5) # Wait for login to propagate
                         if utils.check_internet():
                             self.logger.info("Internet restored after portal login!")
                             self.icon.notify("Login Successful! Internet restored.", "Wi-Fi Switcher")
                             continue # Go back to idle check
                     else:
                         self.logger.info("No portal config or login failed.")
                # ---------------------------------

                # Active Scan
                scan_results = self.manager.scan_networks()
                available_networks = self.manager.get_available_saved_networks(scan_results)

                if config.TEST_MODE and connected_ssid:
                     available_networks = [n for n in available_networks if n['ssid'] != connected_ssid]

                if available_networks:
                    best_network = available_networks[0]
                    should_switch = False
                    
                    if not connected_ssid: should_switch = True
                    elif not has_internet: should_switch = True
                    elif best_network['ssid'] != connected_ssid:
                        if best_network['signal'] > (current_signal + config.SWITCH_THRESHOLD_PERCENT):
                            should_switch = True
                    
                    if should_switch:
                        if best_network['ssid'] != connected_ssid:
                            self.logger.info(f"Switching to {best_network['ssid']}")
                            self.manager.connect_to_network(best_network['profile'])
                            self.icon.notify(f"Switched to {best_network['ssid']}", "Wi-Fi Switcher")

                time.sleep(config.CHECK_INTERVAL_ACTIVE)

            except Exception as e:
                self.logger.error(f"Error in loop: {e}")
                time.sleep(10)

    def on_exit(self, icon, item):
        """Stops the app."""
        self.running = False
        icon.stop()

    def get_status(self, icon, item):
        """Returns the current status for the menu."""
        # This function returns a string to be displayed, but pystray Item doesn't support dynamic text easily in all versions.
        # Instead, we just rely on Tooltip updates.
        pass

    def run(self):
        """Starts the tray icon."""
        menu = (
             item(lambda text: self.status_message, lambda icon, item: None, enabled=False),
             item('Open Log', lambda: os.startfile(config.LOG_FILE) if os.path.exists(config.LOG_FILE) else None),
             item('Exit', self.on_exit)
        )
        
        self.icon = pystray.Icon("name", self.create_image("gray"), "Wi-Fi Switcher", menu)
        
        # Start monitoring thread
        t = threading.Thread(target=self.run_scheduler, daemon=True)
        t.start()
        
        self.icon.run()

if __name__ == "__main__":
    app = WifiSwitcherApp()
    app.run()
