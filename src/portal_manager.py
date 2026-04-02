"""
PortalManager module for handling Captive Portal logins.
Uses 'requests' to post login data.
"""
import requests
import logging
import config

class PortalManager:
    def __init__(self):
        self.logger = logging.getLogger("PortalManager")

    def attempt_login(self, ssid):
        """
        Checks if SSID is in configuration and attempts to login.
        Returns True if login was attempted/successful, False if no config found or failed.
        """
        if ssid not in config.PORTAL_CONFIG:
            return False

        conf = config.PORTAL_CONFIG[ssid]
        url = conf.get("url")
        if not url:
            self.logger.warning(f"No URL configured for portal: {ssid}")
            return False

        self.logger.info(f"Attempting portal login for {ssid} at {url}...")

        # Construct payload
        p_conf = conf.get("payload", {})
        data = {
            p_conf.get("username_field", "username"): p_conf.get("username"),
            p_conf.get("password_field", "password"): p_conf.get("password"),
            p_conf.get("terms_field", "terms"): p_conf.get("terms_value", "1")
        }
        
        # Add any extra static keys if defined in payload that aren't the mapping fields
        # (This is a simple implementation, sophisticated portals might need more)

        headers = conf.get("headers", {})

        try:
            with requests.Session() as session:
                # Optional: GET request first to get CSRF tokens if needed (advanced)
                # resp = session.get(url, headers=headers, timeout=5)
                
                # POST Login
                resp = session.post(url, data=data, headers=headers, timeout=10)
                
                self.logger.info(f"Portal Login Response: {resp.status_code}")
                # We assume 200 means we talked to the portal. 
                # Whether it succeeded depends on the portal's specific response text.
                # But usually, if we get redirected or get a 200, we can hope it worked.
                # The ultimate test is check_internet() which happens in the main loop.
                return True

        except Exception as e:
            self.logger.error(f"Portal login failed: {e}")
            return False
