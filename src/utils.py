"""
Utility functions for the Wi-Fi Auto Switcher.
"""
import subprocess
import logging
import platform
import config

def setup_logging():
    """Configures and returns the logger."""
    logging.basicConfig(
        level=logging.INFO,
        format=config.LOG_FORMAT,
        handlers=[
            logging.FileHandler(config.LOG_FILE),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger("WifiSwitcher")

def check_internet(host=config.PING_TARGET, timeout=config.PING_TIMEOUT):
    """
    Checks internet connectivity by pinging a host.
    Returns True if reachable, False otherwise.
    """
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    command = ['ping', param, '1', '-w', str(timeout), host]
    
    try:
        # subprocess.call returns 0 for success
        creation_flags = 0x08000000 if platform.system().lower() == 'windows' else 0
        return subprocess.call(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=creation_flags) == 0
    except Exception:
        return False
