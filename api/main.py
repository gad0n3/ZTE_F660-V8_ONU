import argparse
import sys
import json
from onu_client import OnuClient

def print_table(title, data):
    """Simple helper to print a dict or list of dicts as a formatted table."""
    print(f"\n--- {title} ---")
    if not data:
        print("No data available.")
        return

    if isinstance(data, dict):
        for k, v in data.items():
            if not k.startswith("_"):
                print(f"{k:<20}: {v}")
    elif isinstance(data, list):
        for idx, row in enumerate(data):
            print(f"[Item {idx}]")
            for k, v in row.items():
                if not k.startswith("_"):
                    print(f"  {k:<20}: {v}")
            print("-" * 30)
    print("=" * (len(title) + 8) + "\n")

def show_dashboard(client):
    """Displays a combined view of the most important metrics."""
    print("\n" + "="*50)
    print(" ZTE F660 ONU ADMINISTRATIVE DASHBOARD ".center(50, "="))
    print("="*50)
    
    dev = client.get_device_info()
    wlan = client.get_wlan_config()
    wan = client.get_wan_status()
    
    print(f"\n[ DEVICE STATUS ]")
    print(f"Model: {dev.get('ModelName', 'N/A')} | SN: {dev.get('SerialNumber', 'N/A')}")
    print(f"Software: {dev.get('SoftwareVer', 'N/A')} | Hardware: {dev.get('HardwareVer', 'N/A')}")
    
    print(f"\n[ WIRELESS NETWORK ]")
    print(f"SSID: {wlan['ssid_settings'].get('ESSID', 'N/A')} (Row {wlan['ssid_settings'].get('_row_no', '0')})")
    pwd = wlan['security'].get('KeyPassphrase', 'N/A')
    if pwd == "******":
        print(f"Pass: {wlan['security'].get('_factory_hint', 'N/A')} (Factory Hint)")
    else:
        print(f"Pass: {pwd}")
    
    print(f"\n[ ACTIVE WAN INTERFACES ]")
    if not wan:
        print("None detected.")
    for w in wan:
        print(f"Interface: {w.get('WANCName', 'N/A')} | IP: {w.get('IPAddress', 'N/A')} | Status: {w.get('ConnStatus', 'N/A')}")
    
    hosts = client.get_hosts()
    print(f"\n[ CONNECTED DEVICES ({len(hosts)}) ]")
    for h in hosts:
        print(f"Host: {h.get('HostName', 'Unknown'):<15} | IP: {h.get('IpAddr', 'N/A'):<15} | MAC: {h.get('MacAddr', 'N/A')}")

    print("\n" + "="*50 + "\n")

def main():
    parser = argparse.ArgumentParser(description="ZTE F660 ONU Proxy API CLI")
    parser.add_argument("--host", default="192.168.1.1", help="ONU IP Address")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Dashboard command
    subparsers.add_parser("dashboard", help="Show overview dashboard")

    # Status command
    subparsers.add_parser("status", help="Get device information")

    # WAN command
    subparsers.add_parser("wan", help="Get WAN interface status")

    # LAN command
    subparsers.add_parser("lan", help="Get LAN/DHCP status")

    # Hosts command
    subparsers.add_parser("hosts", help="List connected user devices")

    # Optical command
    subparsers.add_parser("optical", help="Get PON optical transceiver status")

    # Stats command
    subparsers.add_parser("stats", help="Get advanced traffic stats")

    # WLAN command
    wlan_parser = subparsers.add_parser("wlan", help="WLAN management")
    wlan_sub = wlan_parser.add_subparsers(dest="action", help="WLAN actions")
    
    wlan_get = wlan_sub.add_parser("get", help="Get WLAN config")
    
    wlan_set = wlan_sub.add_parser("set", help="Update WLAN config")
    wlan_set.add_argument("--ssid", help="New SSID name")
    wlan_set.add_argument("--password", help="New WPA Password")
    wlan_set.add_argument("--row", type=int, default=0, help="Row index (default 0)")

    args = parser.parse_args()

    client = OnuClient(host=args.host)
    try:
        if args.command == "dashboard":
            show_dashboard(client)
        
        elif args.command == "status":
            print_table("Device Information", client.get_device_info())
            
        elif args.command == "wan":
            print_table("WAN Interfaces", client.get_wan_status())
            
        elif args.command == "lan":
            print_table("LAN Configuration", client.get_lan_status())
            
        elif args.command == "hosts":
            print_table("Connected Devices", client.get_hosts())

        elif args.command == "optical":
            print_table("Optical Power Status", client.get_optical_stats())

        elif args.command == "stats":
            stats = client.get_advanced_stats()
            print_table("LAN Packet Statistics", stats["LAN"])
            print_table("VOIP Interface Status", stats["VOIP"])

        elif args.command == "wlan":
            if args.action == "get":
                config = client.get_wlan_config()
                print_table("WLAN SSID Settings", config['ssid_settings'])
                print_table("WLAN Security Settings", config['security'])
            elif args.action == "set":
                if args.ssid:
                    client.set_wlan_ssid(args.ssid, args.row)
                if args.password:
                    client.set_wlan_password(args.password, args.row)
                print("WLAN configuration updated.")
            else:
                wlan_parser.print_help()
                
        else:
            parser.print_help()

    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()
