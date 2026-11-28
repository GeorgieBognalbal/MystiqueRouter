import subprocess

def is_wifi_on_windows():
    try:
        # Run netsh command to check wireless interface status
        output = subprocess.check_output(["netsh", "interface", "show", "interface"], text=True)
        # Check if Wi-Fi interface is listed and enabled
        if "Wi-Fi" in output or "Wireless" in output:
            # Deep check to see if the radio status is explicitly disabled
            radio_output = subprocess.check_output(["netsh", "wlan", "show", "interfaces"], text=True)
            if "Software Off" in radio_output:
                return False  # Wi-Fi is toggled off
            return True
        return False
    except Exception:
        return False
