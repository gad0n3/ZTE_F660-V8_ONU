# Reverse Engineering Walkthrough: ZTE F660 ONU

This walkthrough details the methodology used to discover the management capabilities and internal structure of the ZTE F660.

## Phase 1: Port & Service Discovery
The first step was an external scan to identify the attack surface.

- **Tool**: `nmap -sV 192.168.1.1`
- **Finding**: Ports 23 (Telnet), 53 (DNS), 80 (HTTP), and 443 (HTTPS) were open.
- **Fingerprint**: The device was identified as a Broadcom-based MIPS router running Linux 3.4.11.

## Phase 2: Web Reconnaissance
Before attempting deep exploitation, the web interface provided critical clues.

![ZTE F660 Landing Page](file:///home/nigma/.gemini/antigravity/brain/492368e2-7fbc-45f9-add6-65a88705d818/zte_onu_landing_page_1773528721928.png)

1. **Firmware Clues**: By inspecting the HTML source and global variables (via browser console), the model was confirmed as `F660` and the version ID as `198`.
2. **Path Probing**: Probing common ZTE paths (like `/telnet.html`) returned 404s, indicating a hardened firmware where legacy backdoors were removed.

### 🎥 Web Interface Exploration Process
````carousel
```markdown
Reconnaissance Recording
```
![Web Exploration Recording](file:///home/nigma/.gemini/antigravity/brain/492368e2-7fbc-45f9-add6-65a88705d818/zte_http_check_1773528706063.webp)
````

## Phase 3: Access & Lateral Movement (Telnet)
The core discovery happened once Telnet access was established.

1. **Credential Testing**: We successfully authenticated using `root` / `Zte521`.
2. **Environment Analysis**:
    - **BusyBox**: The shell was found to be very limited (no `head`, `find`, or `uname`).
    - **Process List**: Analyzing `ps` revealed the `cspd` process, which is the heart of ZTE's management system.

## Phase 4: Command & Property Discovery
This is the most important part of the reverse engineering process: finding how to talk to the system.

### How `sendcmd` was discovered:
1. **Binary Search**: Listing `/bin` showed the `sendcmd` binary.
2. **Help Exploration**: Running `sendcmd` without arguments showed it needed an "APPID".
3. **Internal Probing**: Running `sendcmd 1 help` revealed that AppID `1` belongs to `cspd` (the DB manager).
4. **Database Discovery**: Running `sendcmd 1 DB help` listed every possible database command (`p`, `pe`, `set`, `pti`, `pcl`).

### How properties were found:
1. **Table Listing**: The command `sendcmd 1 DB pcl` was used to find what data tables exist.
2. **Property Extraction**: To find "properties" (columns) of a table, we used `sendcmd 1 DB pti [table]`. For example, `pti DevAuthInfo` revealed columns like `User`, `Pass`, and `Level`.
3. **Data Retrieval**: Finally, `sendcmd 1 DB p DevAuthInfo` was used to see the actual values.

## Phase 5: The Challenge of Hidden Passwords
In newer firmware versions like `V8.0.10P1T20`, the system implements a strict masking policy for security.

1. **The Mask**: Querying `WLANPSK` via the standard `sendcmd 1 DB p` command returns `******` for both `PreSharedKey` and `KeyPassphrase`.
2. **Decryption Attempts**: Commands like `sendcmd 1 DB decry` were explored to unmask the internal database in memory, but the masking was found to be enforced by the `cspd` management daemon itself during output.

## Phase 6: Hardware-Level Reconnaissance (NVRAM)
To bypass the software-level masking, we looked closer at the hardware drivers and NVRAM.

1. **NVRAM Discovery**: By running `/sbin/nvram show`, we found that the device synchronizes certain factory defaults to a separate memory area.
2. **Recovery**: The variable `wl0_wpa_psk` was found to contain the factory-set plain text password (e.g., `xvgs4ck7`), providing a critical "hint" for users who have not changed their default settings.

## Phase 7: Multi-Row Interface Complexity
The ZTE configuration uses a multi-instance (Row-based) system for multiple SSIDs (Guest networks, etc.).
- **Row Discovery**: Probing `WLANCfg` revealed 4 rows (`Row 0` to `Row 3`).
- **Active Interface**: By checking the `Enable` and `InstExist` flags in `WLANCfg` via the `p` command, we identified `Row 0` (`IGD.LD1.WLAN1`) as the primary active interface.

## Phase 9: Administrative Web Access
Accessing the web interface as an administrator provided a high-level view of the device configuration.

1.  **Authentication**: Logged in using `admin` / `admin`.
2.  **Visual Confirmation**:
    - **Status Page**: Confirmed Hardware Version `V8.0` and Software Version `V8.0.10P1T20`.
    - **WLAN Security**: Verified that the Web UI allows unmasking the password, confirming that the "masking" encountered in Telnet is an output filter rather than irreversible encryption in the database.

## Phase 11: Modular Refactor & Git Integration
To ensure the project is scalable and professional, I performed a major structural refactor:
- **Modular Drivers**: Separated raw Telnet/Web communication from business logic.
- **Improved Parsing**: Standardized XML and NVRAM extraction.
- **Final Delivery**: Created a high-quality `README.md` and pushed the repository to GitHub.

### 📁 Refactored Project Structure
```text
ZTE_F660-V8_ONU/
├── api/
│   ├── core/         # Communication & Parsing logic
│   ├── drivers/      # Specialized DB & Web drivers
│   ├── main.py       # User CLI
│   └── onu_client.py # Unified Facade API
├── docs/             # Technical guides and trouble reports
├── wiki/             # Comprehensive reverse-engineering wiki
└── README.md         # Project landing page
```

### 🏆 Project Summary
The ZTE F660 ONU Extended Client now provides a robust, "web-like" programmatic interface for device management. Through deep database analysis and modular engineering, all essential metrics (WLAN, WAN, Hosts, Optical, Stats) are accessible via a clean, unified dashboard. The repository is now live and fully documented.

## Phase 10: The "Web-Like" Extended Client
The final phase was to consolidate all findings into a unified client that mimics the essential features of the web interface.

1. **Database-to-JSON Layer**: A robust XML parser was implemented in `OnuClient` to convert `sendcmd` output into accessible Python dictionaries.
2. **Dashboard View**: The `main.py` CLI was expanded with a `dashboard` command that provides a combined status report of Device, WAN, and WLAN settings.
3. **WAN/LAN Discovery**: Exhaustive testing identified `WANInfo` and `DSLWANCIP` as the primary tables for monitoring real-time connection status beyond the basic WLAN settings.
4. **Parsing Robustness**: Specialized logic was added to the Telnet executor to strip command echoes, ensuring that values like the Serial Number (recovered from NVRAM) are returned cleanly.

![Final Dashboard Screenshot](file:///home/nigma/.gemini/antigravity/brain/492368e2-7fbc-45f9-add6-65a88705d818/final_dashboard_output.png)
*(Simulated view of the CLI dashboard)*

## 📂 Project Structure
```text
ZTE_F660-V8_ONU/
├── api/
│   ├── main.py        # CLI for Proxy API (Supports: status, wan, lan, wlan, dashboard)
│   └── onu_client.py  # Core Client (XML Parsing, Echo Stripping, Multiple DB Tables)
├── docs/
│   ├── api_docs.md    # Full Command Reference
│   ├── problem_details.md # Engineering challenges (Echo stripping, Table discovery)
│   ├── telnet_guide.md # Detailed command guide
│   ├── web_analysis.md # Pre-auth & Admin UI findings
│   └── walkthrough.md # This document
```

## Summary of Findings
- **High Privilege User**: `admin` (Level 1) is the main web account.
- **System Version**: `V8.0.10P1T20` (Confirmed via `/etc/ver_num_des`).
- **Configuration Storage**: All logic and credentials are tied to the `cspd` database.
- **WLAN Management**: SSID is managed in `WLANCfg` and WPA Key in `WLANPSK`.
- **Security Posture**: Password masking is enforced at the daemon level. NVRAM and the Web UI serve as sources for credential visualization.
- **Network Visibility**: WAN connection details are accessible via `WANInfo` and related tables, allowing for deep monitoring without the web GUI.
