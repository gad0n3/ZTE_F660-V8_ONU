# ZTE F660 ONU Proxy API & Extended Client

A professional, modular Python-based management suite for the **ZTE F660 ONU**. This project reverses the device's internal shell commands and database structures to provide a powerful, "web-like" CLI experience.

## 🚀 Key Features

- **📊 Unified Dashboard**: A single overview of device state, network status, wireless config, and connected hosts.
- **📶 Wireless Management**: Read and write SSID and security settings. Includes factory credential recovery from NVRAM.
- **📱 Device Monitoring**: Real-time list of connected user devices (MAC, IP, Hostname).
- **💡 Optical Diagnostics**: Monitor PON transceiver health, including Rx/Tx power levels and temperature.
- **🌐 Network Visibility**: Detailed status for active WAN interfaces and LAN/DHCP configurations.
- **🏗 Modular Architecture**: Driver-based design separating communication (Telnet/Web), parsing, and high-level logic.

## 🛠 Project Structure

- `api/`: Core Python package.
  - `core/`: Base communication (Telnet/Web) and parsing logic.
  - `drivers/`: Specialized drivers for internal database and web crawling.
- `wiki/`: In-depth documentation on reverse-engineering, database internals, and security analysis.
- `docs/`: API reference and development walkthrough.

## 📦 Installation & Setup

1. **Clone the repository**:
   ```bash
   git clone git@github.com:gad0n3/ZTE_F660-V8_ONU.git
   cd ZTE_F660-V8_ONU
   ```

2. **Install dependencies**:
   ```bash
   pip install pexpect
   ```

3. **Configure Access**:
   By default, the client uses `192.168.1.1` and default credentials (`root` / `Zte521`).

## 🖥 Usage

Run the **Administrative Dashboard** for a complete system overview:
```bash
python3 api/main.py dashboard
```

### Common Commands:
- `python3 api/main.py hosts` - List connected devices.
- `python3 api/main.py optical` - Check fiber link health.
- `python3 api/main.py wlan get` - View wireless settings.
- `python3 api/main.py stats` - View packet stats and VOIP status.

## 📖 Documentation
Detailed technical information is available in the `wiki/` directory:
- [Database Internals](wiki/database_internals.md)
- [Implementation Details](wiki/implementation.md)
- [Security Analysis](wiki/security.md)

## ⚖️ Disclaimer
This tool is for educational and administrative purposes only. Ensure you have authorization before performing management tasks on network hardware.
