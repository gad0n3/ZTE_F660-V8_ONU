# ZTE F660 Telnet Command & Structure Guide

This document details the internal management system of the ZTE F660 ONU (V8.0) accessible via Telnet.

## 🛠 Management Interface: `sendcmd`
The primary tool for interacting with the router's internal state is `sendcmd`. It interfaces with the `cspd` (Cluster System Process Daemon).

### `sendcmd 1 DB` (Database Management)
This is the most critical subsystem for configuration and credential recovery.

| Command | Usage | Description |
| :--- | :--- | :--- |
| `p [table]` | `sendcmd 1 DB p DevAuthInfo` | Prints all rows and columns in a table. |
| `pe [table] [salt]` | `sendcmd 1 DB pe DevAuthInfo 1` | Prints an "encrypted" version (obfuscated) of the table. |
| `pti [table]` | `sendcmd 1 DB pti DevAuthInfo` | Prints detailed table information including column names. |
| `pcl` | `sendcmd 1 DB pcl` | Prints the configuration table list. |
| `set` | `sendcmd 1 DB set [tab] [row] [col] [val]` | Modifies a specific value in the database. |
| `save` | `sendcmd 1 DB save` | Commits changes to the permanent storage. |

## 📊 Database Schema (Key Tables)
Through reconnaissance, the following tables were identified as highly relevant:

- **`DevAuthInfo`**: Stores credentials for Web Admin, User, and Root interfaces.
- **`WLANAppCfg`**: Contains Wi-Fi configuration, including SSIDs and Security keys (WPA).
- **`UserInfo`**: Supplementary user data.
- **`FTPUser`**: Credentials for internal FTP services.

> [!TIP]
> Use `sendcmd 1 DB pcl` to discover new tables if the firmware version differs.

## 📁 Filesystem Architecture
The ZTE F660 uses a standard MIPS Linux layout with specific ZTE partitions:

- **/userconfig/**: Persistent storage for user settings.
    - `/userconfig/cfg/db_user_cfg.xml`: The active configuration database.
    - `/userconfig/flag_type`: Stores the "Region Code" or Internal Version ID.
- **/etc/**: System defaults and scripts.
    - `/etc/db_default_cfg.xml`: Factory default settings.
- **/webpages/**: Source files for the HTTP/HTTPS management interface.

## 🚀 Native Utilities
Beyond BusyBox, several ZTE-specific binaries are present in `/bin`:
- `arun`: The main application runner/watchdog.
- `cspd`: The central service process daemon.
- `setmac`: Utility for viewing/setting MAC addresses and hardware metadata.
- `fw_flashing`: Firmware update utility.
