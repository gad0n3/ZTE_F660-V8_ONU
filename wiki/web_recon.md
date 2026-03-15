# Wiki: Web Crawling & Reconnaissance

This document details the first phase of the ZTE F660 reverse engineering project: mapping the external surface and the structure of the web interface.

## 🔍 Phase 1: Port Discovery & Fingerprinting

The initial scan was performed to identify the operating system and services.

- **Command**: `nmap -sV -O 192.168.1.1`
- **Results**:
    - **Port 23 (Telnet)**: Open (BusyBox login).
    - **Port 80 (HTTP)**: Open (ZTE Login Page).
    - **Port 443 (HTTPS)**: Open (SSL/TLS support).
    - **OS Fingerprint**: Linux 3.4.11 (Broadcom MIPS).

---

## 🕸 Phase 2: Structural Crawling of the Web UI

We analyzed the administrative interface (`admin/admin`) to understand the device's feature set and configuration logic.

### 1. Navigation Mapping
The interface is structured into five primary functional categories:
1.  **Status**: Device info, Network status (WAN/LAN/WLAN/USB).
2.  **Network**: Configuration for WAN connections, WLAN SSIDs, LAN IP/DHCP.
3.  **Security**: Firewall levels, IP/MAC/URL Filtering, Service Control (ACL).
4.  **Application**: DDNS, DMZ, UPnP, Port Forwarding, VoIP (SIP).
5.  **Administration**: User management, configuration backups, firmware upgrades.

### 2. Identifying Configuration Endpoints
By monitoring network traffic during navigation, we identified that the UI relies on `.gch` files (General Configuration Handler).
- **Key Files**:
    - `status_dev_info_t.gch`: Device model and serial info.
    - `status_wan_if_t.gch`: WAN connection status.
    - `net_wlan_setting_t.gch`: Wireless SSID management.
    - `net_lan_dynamic_t.gch`: DHCP/LAN settings.

### 3. JavaScript Injection & Reverse Engineering
The web UI uses server-side injected JavaScript and hidden form fields to manage state. We discovered that certain data (like WLAN passwords) are masked in the HTML source but can be "revealed" by manipulating CSS styles or calling internal JS functions like `unmask()`, which confirms the masking is a **display filter**, not encryption.

---

## 🛡 Security Analysis (Pre-Auth)
Before logging in, we probed the device for common ZTE vulnerabilities:
- **telnet.html**: Checked for existence (returned 404). This version of the firmware `V8.0` has removed the legacy "magic" telnet switch present in older F660 variants.
- **config.bin**: Attempted to download unauthorized configuration backups (returned 403).
- **Hardened Shell**: BusyBox was found to be stripped of many interactive commands to prevent exploitation.

## 🎥 Visual Evidence
````carousel
```markdown
Login Page Recon
```
![ZTE Login](file:///home/nigma/.gemini/antigravity/brain/492368e2-7fbc-45f9-add6-65a88705d818/zte_onu_landing_page_1773528721928.png)
<!-- slide -->
```markdown
Network Interface Matrix
```
![Status Overview](file:///home/nigma/.gemini/antigravity/brain/492368e2-7fbc-45f9-add6-65a88705d818/status_page_1773531027482.png)
````
