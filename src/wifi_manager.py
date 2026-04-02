"""
WifiManager module for handling Wi-Fi operations using pywifi.
"""
import time
import logging
import subprocess
import pywifi
from pywifi import const
import config

class WifiManager:
    def __init__(self):
        self.logger = logging.getLogger("WifiManager")
        self.wifi = pywifi.PyWiFi()
        self.iface = self._get_interface()

    def _get_interface(self):
        """Gets the first available wireless interface."""
        interfaces = self.wifi.interfaces()
        if not interfaces:
            self.logger.error("No Wi-Fi interface found!")
            return None
        return interfaces[0]

    def scan_networks(self):
        """Scans for available networks and returns specific results."""
        if not self.iface:
            return []
        
        self.logger.info("Scanning for networks...")
        self.iface.scan()
        time.sleep(2) # Give it time to scan
        results = self.iface.scan_results()
        return results

    def get_saved_profiles(self):
        """Returns a list of saved Wi-Fi profiles."""
        if not self.iface:
            return []
        return self.iface.network_profiles()

    def get_connected_ssid(self):
        """
        Gets the SSID of the currently connected network using netsh.
        Returns SSID string or None if not connected.
        """
        try:
            # Run netsh wlan show interfaces
            creation_flags = 0x08000000 # CREATE_NO_WINDOW
            result = subprocess.check_output(['netsh', 'wlan', 'show', 'interfaces'], encoding='utf-8', errors='ignore', creationflags=creation_flags)
            for line in result.split('\n'):
                if "SSID" in line and "BSSID" not in line:
                    # Line looks like: "    SSID                   : MyNetwork"
                    parts = line.split(':')
                    if len(parts) > 1:
                        return parts[1].strip()
        except Exception as e:
            self.logger.error(f"Error getting connected SSID: {e}")
        return None

    def get_current_connection_info(self):
        """
        Returns (ssid, signal_strength_percent) of the current connection.
        Returns (None, 0) if not connected.
        """
        ssid = self.get_connected_ssid()
        if not ssid:
            return None, 0
            
        # We have the SSID, now we need its signal. 
        # We can either parse it from netsh output (which has "Signal : 99%") or wait for a scan.
        # netsh is faster than a full scan.
        try:
            creation_flags = 0x08000000 # CREATE_NO_WINDOW
            result = subprocess.check_output(['netsh', 'wlan', 'show', 'interfaces'], encoding='utf-8', errors='ignore', creationflags=creation_flags)
            signal = 0
            for line in result.split('\n'):
                if "Signal" in line:
                    # Line looks like: "    Signal                 : 99%"
                    parts = line.split(':')
                    if len(parts) > 1:
                        signal_str = parts[1].strip().replace('%', '')
                        if signal_str.isdigit():
                            signal = int(signal_str)
            return ssid, signal
        except Exception:
            return ssid, 0

    def get_available_saved_networks(self, scan_results):
        """
        Filters scan results for networks that are in saved profiles.
        Returns a list of dicts: {'ssid': ssid, 'signal': signal_percent, 'profile': profile_obj}
        """
        saved_profiles = {p.ssid: p for p in self.get_saved_profiles()}
        available = []
        
        seen_ssids = set()

        for network in scan_results:
            ssid = network.ssid
            if not ssid or ssid in seen_ssids:
                continue
            
            if ssid in saved_profiles:
                # Convert RSSI to percentage (approximate)
                # Simple mapping: -50 or better = 100%, -100 = 0%
                rssi = network.signal
                quality = 0
                if rssi <= -100:
                    quality = 0
                elif rssi >= -50:
                    quality = 100
                else:
                    quality = 2 * (rssi + 100)
                
                available.append({
                    'ssid': ssid,
                    'signal': quality,
                    'profile': saved_profiles[ssid],
                    'bssid': network.bssid
                })
                seen_ssids.add(ssid)
        
        # Sort by signal strength descending
        available.sort(key=lambda x: x['signal'], reverse=True)
        return available

    def connect_to_network(self, profile):
        """Connects to the specified profile."""
        if not self.iface:
            return False
        
        self.logger.info(f"Attempting to connect to {profile.ssid}...")
        self.iface.disconnect()
        time.sleep(1)
        
        try:
            self.iface.connect(profile)
            # Wait for connection
            for _ in range(10):
                if self.iface.status() == const.IFACE_CONNECTED:
                    self.logger.info(f"Successfully connected to {profile.ssid}")
                    return True
                time.sleep(1)
        except Exception as e:
            self.logger.error(f"Failed to connect: {e}")
            
        return False
