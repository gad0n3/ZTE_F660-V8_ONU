import re
from core.parser import parse_zte_xml, extract_nvram_val

class TelnetDbDriver:
    """Handles high-level ONU management via Telnet sendcmd interface."""
    def __init__(self, session):
        self.session = session

    def get_device_info(self):
        output = self.session.execute("sendcmd 1 DB p DevInfo")
        rows = parse_zte_xml(output)
        if not rows:
            return {}
        
        info = rows[0]
        if info.get("SerialNumber") == "******":
            sn = self.session.execute("nvram get serial_number")
            val = extract_nvram_val(sn, "serial_number")
            if val:
                info["SerialNumber"] = val
        return info

    def get_wlan_config(self):
        wlan_cfg = parse_zte_xml(self.session.execute("sendcmd 1 DB p WLANCfg"))
        wlan_psk = parse_zte_xml(self.session.execute("sendcmd 1 DB p WLANPSK"))
        
        primary_cfg = wlan_cfg[0] if wlan_cfg else {}
        primary_psk = wlan_psk[0] if wlan_psk else {}
        
        nvram_out = self.session.execute("/sbin/nvram show | grep wl0_wpa_psk")
        primary_psk["_factory_hint"] = extract_nvram_val(nvram_out, "wl0_wpa_psk") or "Unknown"
        
        return {"ssid_settings": primary_cfg, "security": primary_psk}

    def get_wan_status(self):
        candidates = ["WANInfo", "WancIP", "WancPPP", "WancBridge", "WANIPConnection", "WANPPPConnection", "WANC"]
        all_wan = []
        for table in candidates:
            output = self.session.execute(f"sendcmd 1 DB p {table}")
            if "<Tbl" in output:
                all_wan.extend(parse_zte_xml(output))
        
        active_wan = []
        seen_names = set()
        for conn in all_wan:
            name = conn.get("WANCName") or conn.get("Name")
            if name in seen_names: continue
            if conn.get("Enable") == "1" or (conn.get("IPAddress") and conn.get("IPAddress") != "0.0.0.0"):
                active_wan.append(conn)
                if name: seen_names.add(name)
        return active_wan

    def get_lan_status(self):
        candidates = ["LANIP", "DHCPSHostCfg", "DHCPS", "EthCfg"]
        all_lan = []
        for table in candidates:
            output = self.session.execute(f"sendcmd 1 DB p {table}")
            if "<Tbl" in output:
                all_lan.extend(parse_zte_xml(output))
        return all_lan

    def get_hosts(self):
        return parse_zte_xml(self.session.execute("sendcmd 1 DB p DHCPSHostInfo"))

    def get_optical_stats(self):
        rows = parse_zte_xml(self.session.execute("sendcmd 1 DB p OPTICAL"))
        if not rows: return {}
        data = rows[0]
        try:
            rx = int(data.get("RxPower", 0))
            tx = int(data.get("TxPower", 0))
            data["_rx_scaled"] = rx / 100.0 if rx != 0 else 0
            data["_tx_scaled"] = tx / 100.0 if tx != 0 else 0
        except: pass
        return data

    def get_advanced_stats(self):
        return {
            "LAN": parse_zte_xml(self.session.execute("sendcmd 1 DB p HLTLanStatInfo")),
            "VOIP": parse_zte_xml(self.session.execute("sendcmd 1 DB p VOIPPhyInterface"))
        }

    def set_wlan_ssid(self, ssid, row=0):
        self.session.execute(f'sendcmd 1 DB set WLANCfg {row} ESSID "{ssid}"')
        self.session.execute("sendcmd 1 DB save")

    def set_wlan_password(self, password, row=0):
        self.session.execute(f'sendcmd 1 DB set WLANPSK {row} KeyPassphrase "{password}"')
        self.session.execute("sendcmd 1 DB save")
