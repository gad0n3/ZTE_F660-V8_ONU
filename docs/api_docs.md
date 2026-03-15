# ZTE F660 Proxy API Documentation

This API provides a programmatic interface to manage the ZTE F660 ONU via Telnet, mirroring the essential features of the administrative web interface.

## 🚀 Getting Started

### Prerequisites
- Python 3.x
- `pexpect` library (`pip install pexpect`)

### Directory Structure
```text
ZTE_F660-V8_ONU/
├── api/
│   ├── main.py        # Expanded CLI Wrapper
│   └── onu_client.py  # Core Client (XML Parsing & DB Retrieval)
└── docs/
    └── api_docs.md    # This file
```

## 💻 CLI Usage (`api/main.py`)

The CLI now supports multiple subcommands for a comprehensive "web-like" management experience.

### 📊 Dashboard
Displays a combined overview of Device Status, Wireless Network, and Active WAN interfaces.
```bash
python3 api/main.py dashboard
```

### 📱 Status & Info
Retrieve detailed hardware, software, and optical power information.
```bash
python3 api/main.py status
python3 api/main.py optical
```

### 🌐 Network Interfaces (WAN, LAN & Hosts)
List active WAN connections, LAN/DHCP configurations, or currently connected user devices.
```bash
python3 api/main.py wan
python3 api/main.py lan
python3 api/main.py hosts
```

### 📶 WLAN Management & Stats
Retrieve/update Wireless settings or view traffic statistics. 
```bash
# View all SSID and Security settings
python3 api/main.py wlan get

# View packet counters and VOIP status
python3 api/main.py stats

# Update SSID or Password
python3 api/main.py wlan set --ssid "MyHomeWiFi" --password "secure123" --row 0
```

## 🐍 Python API Reference (`OnuClient`)

### Core Methods

#### `get_device_info()`
Returns a dictionary containing `ModelName`, `SerialNumber` (unmasked if possible), `SoftwareVer`, etc.

#### `get_hosts()`
Returns a list of dictionaries with `HostName`, `IpAddr`, and `MacAddr` for all connected devices.

#### `get_optical_stats()`
Returns PON transceiver power levels and temperature.

#### `get_advanced_stats()`
Returns a nested dictionary containing LAN packet counters and VOIP line status.

#### `execute(cmd)`
Sends a raw command to the ONU shell and returns the output, automatically stripping command echoes and trailing prompts.

## 🛠 Features & Workarounds
- **Echo Stripping**: Automatically cleans up Telnet output for robust parsing.
- **XML Parsing**: Uses `xml.etree.ElementTree` to parse the `sendcmd` XML output into standard Python dictionaries.
- **Credential Fallback**: Automatically attempts to recover the factory WPA key from NVRAM (`/sbin/nvram`) if the database returns a masked value (`******`).
