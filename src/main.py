"""
Main execution service for Windows Smart Wi-Fi Auto Switcher.
"""
import time
import sys
import os

# Ensure src directory is in path if running from root
sys.path.append(os.path.join(os.path.dirname(__file__)))

import config
import utils
from wifi_manager import WifiManager

def main():
    # Immediate feedback
    print("Initializing Windows Smart Wi-Fi Auto Switcher...", flush=True)
    
    try:
        logger = utils.setup_logging()
        logger.info("Service started.")
    except Exception as e:
        print(f"Failed to setup logging: {e}")
        return

    print("Checking for Wi-Fi interface...", flush=True)
    try:
        manager = WifiManager()
    except Exception as e:
        logger.error(f"Failed to initialize WifiManager: {e}")
        print(f"Critical Error: {e}")
        time.sleep(10)
        return

    if not manager.iface:
        logger.error("No Wi-Fi interface detected. Exiting.")
        print("No Wi-Fi interface detected!", flush=True)
        time.sleep(5)
        return
    
    print("Wi-Fi Interface found. Starting monitoring loop...", flush=True)

    while True:
        try:
            # 1. Check Connectivity and Signal
            connected_ssid, current_signal = manager.get_current_connection_info()
            has_internet = utils.check_internet()

            # --- TEST MODE OVERRIDE ---
            if config.TEST_MODE:
                print(f"[TEST MODE] Simulating weak signal (10%) for {connected_ssid}...", flush=True)
                current_signal = 10
            # --------------------------
            
            logger.debug(f"Status: SSID={connected_ssid}, Signal={current_signal}%, Internet={has_internet}")

            # 2. Logic Decision Tree
            
            # CASE A: Good Connection & Internet -> IDLE
            if has_internet and current_signal >= config.SIGNAL_QUALITY_GOOD:
                logger.debug("Connection good. Sleeping...")
                print(f"[{time.strftime('%H:%M:%S')}] Connected: {connected_ssid} ({current_signal}%) - OK. Sleeping {config.CHECK_INTERVAL_IDLE}s...", flush=True)
                time.sleep(config.CHECK_INTERVAL_IDLE)
                continue

            # CASE B: Degraded Connection OR No Internet -> ACTIVE SCAN
            logger.info("Connection degraded or no internet. Initiating scan...")
            print(f"[{time.strftime('%H:%M:%S')}] Issues detected (Net={has_internet}, Signal={current_signal}%). Scanning...", flush=True)
            
            scan_results = manager.scan_networks()
            available_networks = manager.get_available_saved_networks(scan_results)

            # --- TEST MODE FILTER ---
            if config.TEST_MODE and connected_ssid:
                # Exclude current network so we pick the NEXT best one
                available_networks = [n for n in available_networks if n['ssid'] != connected_ssid]
                print(f"[TEST MODE] Excluding current network '{connected_ssid}' from candidates to force switch.", flush=True)
            # ------------------------
            
            if not available_networks:
                logger.info("No saved networks found in range.")
                print("No suitable networks found (other than current).", flush=True)
                time.sleep(config.CHECK_INTERVAL_ACTIVE)
                continue

            # Find the best candidate
            best_network = available_networks[0] # List is sorted by signal desc
            
            # Check if we should switch
            should_switch = False
            switch_reason = ""

            if not connected_ssid:
                should_switch = True
                switch_reason = "Not connected"
            elif not has_internet:
                 # If we have no internet, we should probably switch to anything else that might work,
                 # but we don't know if they have internet. But we assume a different network is better than a broken one.
                 # Let's switch if the signal is decent.
                 should_switch = True
                 switch_reason = "No Internet access"
            elif best_network['ssid'] != connected_ssid:
                # We are connected, but maybe signal is bad.
                # Anti-flapping: switch only if significantly better
                if best_network['signal'] > (current_signal + config.SWITCH_THRESHOLD_PERCENT):
                    should_switch = True
                    switch_reason = f"Better signal found (Current: {current_signal}%, New: {best_network['signal']}%)"
            
            if should_switch:
                if best_network['ssid'] == connected_ssid:
                    logger.info("Already connected to the best available network.")
                else:
                    logger.info(f"Switching to {best_network['ssid']} (Signal: {best_network['signal']}%) - Reason: {switch_reason}")
                    manager.connect_to_network(best_network['profile'])
            else:
                logger.debug("No better network found or threshold not met.")

            time.sleep(config.CHECK_INTERVAL_ACTIVE)

        except KeyboardInterrupt:
            logger.info("Stopping service...")
            break
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            time.sleep(config.CHECK_INTERVAL_ACTIVE)

if __name__ == "__main__":
    main()
