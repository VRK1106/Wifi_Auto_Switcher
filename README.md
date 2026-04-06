# 📡 Windows Smart Wi-Fi Auto Switcher

<p align="center">
  <img src="assets/logo.png" alt="Wi-Fi Auto Switcher Logo" width="200"/>
</p>

<p align="center">
  <strong>Intelligent background service that ensures you are always connected to the strongest Wi-Fi signal.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows" alt="Platform"/>
  <img src="https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python Version"/>
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License"/>
</p>

---

## 🌟 Key Features

*   **⚡ Intelligent Switching**: Automatically scans and connects to the strongest saved Wi-Fi network when your current signal drops below a threshold.
*   **🌐 Connectivity Monitoring**: Beyond just signal strength—it pings global DNS (8.8.8.8) to ensure you actually have internet access.
*   **🚪 Captive Portal Automation**: Pre-configured to automatically handle login for specific hostel and guest portal networks (e.g., *TV Hostel*, *TV Guest*).
*   **🛡️ Anti-Flapping Logic**: Includes a hysteresis threshold (15%) to prevent constant toggling between two networks of similar strength.
*   **🎨 System Tray Integration**: Compact tray icon provides real-time status updates (Green: Healthy, Orange: Weak, Red: No Internet).
*   **🔔 Desktop Notifications**: Get notified when the service switches networks or performs an auto-login.
*   **🚀 Auto-Start**: Easy setup script to register the service as a Windows Scheduled Task.

---

## 🛠️ How It Works

The service operates on a **Priority-Based Decision Tree**:

1.  **Idle Mode**: If your signal is >65% and internet is reachable, the service sleeps for 30s.
2.  **Active Mode**: If the signal drops or internet is lost, it scans for available saved profiles.
3.  **Hysteresis**: It will only switch if another network is at least **15% stronger** than the current one to ensure stability.
4.  **Auto-Login**: If connected to a known portal (like a university hostel), it automatically submits credentials to restore connectivity.

---

## 🚀 Getting Started

### Prerequisites
- Windows 10 or 11
- Python 3.8+ installed and added to PATH

### Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/v-reshekumar/Wifi_Auto_Switcher.git
    cd Wifi_Auto_Switcher
    ```

2.  **Run the Setup Script** (requires Admin privileges):
    Right-click `setup.ps1` and select *Run with PowerShell*, or run in an Admin terminal:
    ```powershell
    .\setup.ps1
    ```
    *This will install dependencies (`pywifi`, `requests`, `pystray`) and create a Scheduled Task to run the app at logon.*

---

## ⚙️ Configuration

You can customize the behavior in `src/config.py`:

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `SIGNAL_QUALITY_GOOD` | `65` | Signal % above which the connection stays idle. |
| `SWITCH_THRESHOLD_PERCENT` | `15` | Minimum % improvement needed to trigger a switch. |
| `CHECK_INTERVAL_ACTIVE` | `5s` | Polling frequency when connection is unstable. |
| `PING_TARGET` | `8.8.8.8` | The host used to verify internet connectivity. |

### Adding New Portals
Add your network's login details to `PORTAL_CONFIG` in `src/config.py` to automate login for other captive portals.

---

## 📈 Monitoring

- **Tray Icon**: Hover over the icon to see current SSID and signal strength.
- **Logs**: Check `wifi_switcher.log` for a detailed history of scans, switches, and portal logins.
- **Notifications**: Look for Windows Toast notifications for immediate feedback on background actions.

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---
<p align="center">Made with ❤️ for seamless connectivity.</p>