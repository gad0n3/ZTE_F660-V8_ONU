# Wiki: Database Internals & `sendcmd` Mastery

This document provides a deep dive into the internal configuration management system of the ZTE F660, primarily controlled by the `cspd` daemon via the `sendcmd` utility.

## 🛠 The `sendcmd` Infrastructure

The F660 uses a proprietary command-line utility to interact with its management daemons. 

### 1. Discovery of the Command
- **Location**: `/bin/sendcmd`
- **Application Identification**: Running `sendcmd 1 help` identifies that AppID `1` is the **Config Service Management Daemon (cspd)**. This daemon handles the XML-based configuration database.

### 2. Primary Database Commands
| Command | Action | Description |
| :--- | :--- | :--- |
| `sendcmd 1 DB p [table]` | **P**rint | Lists all rows and DM (Data Model) properties in a table. |
| `sendcmd 1 DB pcl` | **P**rint **C**fg **L**ist | Lists all valid table names in the database. |
| `sendcmd 1 DB pti [table]` | **P**rint **T**able **I**nfo | Shows the schema (Data Model names and levels) for a table. |
| `sendcmd 1 DB set [tbl][row][dm][val]` | **Set** | Updates a specific property. |
| `sendcmd 1 DB save` | **Save** | Commits memory changes to the permanent flash storage. |

---

## 📂 Mapping the Database Tables

Through exhaustive research, we mapped the following critical tables used in the Proxy API:

### 1. Device Information (`DevInfo`)
Contains hardware and software identifiers.
- **Key DMs**: `ModelName`, `SerialNumber`, `SoftwareVer`, `HardwareVer`, `HostName`.

### 2. Wireless Management (`WLANCfg` & `WLANPSK`)
Manages the SSID settings and security keys.
- **Table `WLANCfg`**: `ESSID`, `IsHideSSID`, `IsIsolated`.
- **Table `WLANPSK`**: `KeyPassphrase` (Masked as `******` in Telnet).

### 3. Network Status (`WANInfo` & `DSLWANCIP`)
Used to monitor real-time internet connectivity.
- **Table `WANInfo`**: `ConnStatus`, `IPAddress`, `DNS1`, `DNS2`.
- **Table `DSLWANCIP`**: `Enable`, `Addressingtype`.

### 4. User Devices & DHCP (`DHCPSHostInfo`)
Lists all currently connected devices.
- **Key DMs**: `HostName`, `IpAddr`, `MacAddr`, `PhyPort` (e.g. `wlan0`, `eth0`).

### 5. Hardware Diagnostics (`OPTICAL` & `PhyLinkInfo`)
Real-time physical layer monitoring.
- **Table `OPTICAL`**: `TxPower`, `RxPower`, `BiasCurrent`, `Temperature`.
- **Table `PhyLinkInfo`**: Link status for PON and Ethernet ports (0=Disconnected, 1=Connected).

### 6. Service Status (`VOIPPhyInterface` & `HLTLanStatInfo`)
Monitoring specific application health.
- **Table `VOIPPhyInterface`**: `IsOnline`, `IsBusy`, `CurrentCodec`.
- **Table `HLTLanStatInfo`**: `LanSendPkts`, `LanRecvPkts`, `LanErrorPkts`.

---

## 🔑 Property Discovery Methodology

How did we find what properties existed for each feature?

1.  **Table Identification**: Listed all tables using `sendcmd 1 DB pcl`.
2.  **Schema Inspection**: Ran `sendcmd 1 DB pti [table]` to see the data model.
    - *Example*: `pti DevAuthInfo` revealed `User`, `Pass`, and `Level`.
3.  **Data Extraction**: Viewed live values with `sendcmd 1 DB p [table]`.
4.  **Web Alignment**: Compared database values with visual information in the Web UI to confirm property functions.

## ⚠️ Important Note on Persistence
Changes made with `sendcmd 1 DB set` reside only in RAM until `sendcmd 1 DB save` is executed. Failure to save will result in configuration loss after a device reboot.
