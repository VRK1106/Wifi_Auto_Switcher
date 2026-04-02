"""
Configuration constants for the Windows Smart Wi-Fi Auto Switcher.
"""

# Connection Monitoring
PING_TARGET = "8.8.8.8"  # Google DNS
PING_TIMEOUT = 2000      # Milliseconds
CHECK_INTERVAL_ACTIVE = 5  # Seconds to wait between checks when in active monitoring mode
CHECK_INTERVAL_IDLE = 30   # Seconds to wait between checks when connection is stable

# Signal Thresholds (in percentage)
SIGNAL_QUALITY_GOOD = 65     # Above this, we consider the connection good/idle
SIGNAL_QUALITY_CRITICAL = 30 # Below this, we actively look for alternatives

# Hysteresis (Anti-Flapping)
# A new network must be at least this much better than the current one to switch
SWITCH_THRESHOLD_PERCENT = 15 

# Logging
LOG_FILE = "wifi_switcher.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Debugging / Testing
# Set to True to simulate a weak signal (10%) on the current connection
# and force the script to switch to any other available network.
TEST_MODE = False

# Captive Portal Automation
# Captive Portal Automation
# Dictionary mapping SSID to Login Configuration
PORTAL_CONFIG = {
    "TV Hostel-1": {
        "url": "http://10.10.32.1", 
        "method": "POST",
        "payload": {
            "username_field": "username",  # Assumed standard field name
            "password_field": "password",  # Assumed standard field name
            "terms_field": "terms",        # Assumed standard field name
            "username": "24cs162",
            "password": "123456",
            "terms_value": "1"
        },
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
    },
    "TVHOSTEL": {
        "url": "http://10.10.32.1",
        "method": "POST",
        "payload": {
            "username_field": "username",
            "password_field": "password",
            "terms_field": "terms",
            "username": "24cs162",
            "password": "123456",
            "terms_value": "1"
        },
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
    },
    "TV Guest": {
        "url": "http://10.10.32.1",
        "method": "POST",
        "payload": {
            "username_field": "username",
            "password_field": "password",
            "terms_field": "terms",
            "username": "kic",
            "password": "123456",
            "terms_value": "1"
        },
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
    }
}
