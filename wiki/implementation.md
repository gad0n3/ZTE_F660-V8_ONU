# Wiki: Implementation & Coding Deep Dive

This document explains the technical architecture of the ZTE F660 Proxy API client and the logic used to interface with the limited device environment.

## Technical Stack
- **Language**: Python 3
- **Automation**: `pexpect` for Telnet session management.
- **Parsing**: `xml.etree.ElementTree` for DB parsing.

## Modular Architecture
The project follows a modular driver-based architecture to separate concerns:

### ⚛️ Core Layer (`api/core/`)
- **`communication.py`**: Manages low-level socket-like sessions (Telnet/Web). Implements robust echo stripping and buffer synchronization.
- **`parser.py`**: Handles cross-protocol data extraction (XTM/DB parsing and NVRAM regex extraction).

### 🛠 Driver Layer (`api/drivers/`)
- **`telnet_db.py`**: High-level commands that wrap `sendcmd 1 DB p` and `nvram` logic. This is the primary driver for most status and configuration tasks.
- **`web_gch.py`**: (Work in Progress) A specialized driver for future administrative web crawling via `.gch` endpoints.

### 🏛 Facade Layer (`api/onu_client.py`)
Provides a unified, simplified entry point for the CLI, delegating hardware specific tasks to the appropriate driver.

## Features & Implementation
- **Control Flow**: `argparse` (CLI subcommand routing).

---

## 🏗 `OnuClient` Architecture

The `OnuClient` class is designed as a stateful wrapper around the Telnet session. 

### 1. Robust Telnet Execution (`execute` method)
Interacting with a BusyBox shell via Telnet is prone to race conditions and "echo noise". We implemented a three-stage execution logic:
1.  **Buffer Flush**: The `execute` method clears the `pexpect` buffer before sending a command to ensure old output doesn't pollute the new response.
2.  **Echo Stripping**: Since Telnet echoes the command sent, the parser identifies the first line and strips it if it matches the command string.
3.  **Prompt Wait**: The system waits specifically for the `/ #` or `#` prompt to ensure the command has fully completed.

### 2. XML Database Parser (`_parse_db_output`)
ZTE's `sendcmd 1 DB p` returns a pseudo-XML format.
- **Example Data**:
  ```xml
  <Tbl name="DevInfo" RowCount="1">
      <Row No="0">
          <DM name="ModelName" val="F660"/>
      </Row>
  </Tbl>
  ```
- **Logic**: The parser uses Regex to isolate the `<Tbl>` block and then uses `ET.fromstring` to iterate through rows and DM tags, converting them into standard Python dictionary lists.

---

## 📊 Feature Implementation Details

### Device Status Dashboard
The `dashboard` command aggregates data from multiple sources:
- **`DevInfo`**: Basic hardware/software versions.
- **`WANInfo` / `WancIP`**: Checks for an `IPAddress` that is not `0.0.0.0`.
- **`DHCPSHostInfo`**: Dynamically counts and lists connected user devices.
- **`WLANCfg`**: Pulls the active SSID name.

### Optical & Traffic Monitoring
- **`get_optical_stats`**: Retrieves transceiver power levels. Note that ZTE values are raw integers and may require vendor-specific scaling for dBm conversion.
- **`get_advanced_stats`**: Combines data from `HLTLanStatInfo` and `VOIPPhyInterface` to give a "health check" of the various device sub-systems.

### WLAN Management logic
- **Multi-Row Support**: The client supports `--row` arguments, mapping to the row indices used by the database (Row 0 = Primary, Row 1 = Guest, etc.).
- **Atomic Operations**: Every `set` operation is followed by an immediate `sendcmd 1 DB save` to ensure the router doesn't revert changes on disconnect.

---

## 🧪 Error Handling Strategy
- **Authentication**: Catches the "incorrect" string from the login process and raises a specific exception.
- **Table Missing**: Gracefully handles the "table not find" message from `sendcmd` by returning empty lists instead of crashing, allowing the CLI to show "N/A" for unsupported features.
