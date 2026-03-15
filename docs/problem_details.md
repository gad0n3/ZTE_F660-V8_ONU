# Problem Details & Technical Hurdles: ZTE F660

This document records the specific technical challenges, failures, and "problems" encountered during the reverse engineering and automation of the ZTE F660 ONU.

## 1. Web Interface Authentication Blocker
**Problem**: Traditional ZTE backdoors (like `/telnet.html` or `/hidden_version_switch.gch`) were either removed or patched.
- **Symptom**: 404 Not Found on all known legacy paths.
- **Root Cause**: The firmware `V8.0.10P1T20` is a hardened version where common entry points are disabled.
- **Resolution**: Pivoted to Telnet reconnaissance which, fortunately, remained accessible with default `root` credentials.

## 2. Shell Environment Restrictions
**Problem**: The Telnet shell (BusyBox v1.01) is extremely stripped down.
- **Symptom**: Commands like `head`, `find`, `strings`, and `view` are missing. Using `grep` on large XML configuration files caused a **Segmentation Fault**.
- **Impact**: Made file searching and binary analysis very difficult.
- **Resolution**: Used `ls -R` for discovery and `cat` with manual scrolling. For large files, we used `dd` to read specific blocks to avoid crashing the shell environment.

## 3. Persistent Password Masking (The "******" Issue)
**Problem**: The most significant blocker for the Proxy API was the masking of active credentials.
- **Symptom**: `sendcmd 1 DB p WLANPSK` returned `******` instead of plain text.
- **Discovery**: We explored `sendcmd 1 DB decry` and table metadata (`pti`), but both were also masked.
- **Analysis**: By inspecting `/home/httpd/wlan_psk_gch.gch`, we confirmed the firmware uses `cover_hidden()` and `filter_cover_hidden()` functions to mask passwords even at the system application level.
- **Resolution**: Implemented an **NVRAM Fallback**. While the live database is masked, the hardware NVRAM (`/sbin/nvram show`) often retains the factory-shipped password in plain text (`wl0_wpa_psk`), providing a useful reference for the user.

## 4. Configuration Persistence Logic
**Problem**: Initial SSID changes did not survive a reboot.
- **Symptom**: Using `sendcmd 1 DB set` updated the value in memory but reverted on restart.
- **Root Cause**: The `cspd` database requires an explicit commit to flash.
- **Resolution**: Added `sendcmd 1 DB save` to every write operation in the Proxy API.

## 5. Driver Command Incompatibility
**Problem**: The `wlctl` (Broadcom Wireless Tool) was inconsistent.
- **Symptom**: Running `wlctl wpa_psk` returned "Unsupported".
- **Root Cause**: The driver interface used by ZTE often ignores standard Broadcom tool queries in favor of its own `cspd` database management.
- **Resolution**: Relied on `nvram` as the source of truth for hardware-level strings rather than querying the driver directly.

## 6. Multi-Instance (Row) Ambiguity
**Problem**: Modifying "Row 0" didn't change the WiFi settings as expected.
- **Symptom**: API reported success, but the router's SSID remained unchanged.
- **Root Cause**: The router supports multiple SSIDs (Guest, Multi-SSID). The "active" SSID isn't always at Row 0.
- **Resolution**: Updated the reconnaissance to check the `Enable` flag across all Rows to dynamically identify the active WiFi profile.
