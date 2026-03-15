from core.communication import TelnetSession, WebSession
from drivers.telnet_db import TelnetDbDriver
from drivers.web_gch import WebGchDriver

class OnuClient:
    """
    Unified Facade for ZTE F660 ONU Management.
    Aggregates functionality from Telnet and Web-based drivers.
    """
    def __init__(self, host="192.168.1.1", user="root", password="Zte521"):
        # Initialize communication sessions
        self.telnet_session = TelnetSession(host, user, password)
        self.web_session = WebSession(host, "admin", "admin") # Known admin creds
        
        # Initialize specialized drivers
        self.db = TelnetDbDriver(self.telnet_session)
        self.web = WebGchDriver(self.web_session)

    # Delegation to Telnet DB Driver
    def execute(self, cmd, timeout=None):
        return self.telnet_session.execute(cmd, timeout)

    def get_device_info(self):
        return self.db.get_device_info()

    def get_wlan_config(self):
        return self.db.get_wlan_config()

    def get_wan_status(self):
        return self.db.get_wan_status()

    def get_lan_status(self):
        return self.db.get_lan_status()

    def get_hosts(self):
        return self.db.get_hosts()

    def get_optical_stats(self):
        return self.db.get_optical_stats()

    def get_advanced_stats(self):
        return self.db.get_advanced_stats()

    def set_wlan_ssid(self, ssid, row=0):
        return self.db.set_wlan_ssid(ssid, row)

    def set_wlan_password(self, password, row=0):
        return self.db.set_wlan_password(password, row)

    def close(self):
        self.telnet_session.close()

if __name__ == "__main__":
    # Self-test the modular structure
    client = OnuClient()
    try:
        print("Modular Scan - Device Info:", client.get_device_info())
    finally:
        client.close()
