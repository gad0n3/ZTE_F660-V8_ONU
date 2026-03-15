# Wiki: Security Analysis & Password Recovery

This document explains the security mechanisms of the ZTE F660 ONU and the methodology used to recover human-readable credentials despite system-level masking.

## 🚩 The Password Masking Challenge

In modern ZTE firmware (V8+), the management daemon `cspd` implements a display-level mask. When you query the `WLANPSK` or `DevAuthInfo` tables via Telnet:
-   The value returned for passwords is always `******`.
-   This is **not** encryption; it is an output filter applied by the daemon before returning results to the shell.

---

## 🛠 Methodology: Bypassing the Software Mask

We identified two primary "holes" in the masking logic that allow for credential visualization.

### 1. The NVRAM Fallback (Telnet Level)
The device maintains a separate memory area called **NVRAM** (Non-Volatile RAM) which stores factory default configurations. These values are often not masked.
-   **Command**: `/sbin/nvram show`
-   **Discovery**: Searching this output revealed `wl0_wpa_psk=xvgs4ck7`.
-   **Significance**: While this may not be the *current* password if a user changed it, it provides the definitive factory credential.

### 2. Web UI Administrative View
We confirmed that logged-in administrators (`admin`) can view the plain text password in the web interface using the "Reveal" button.
-   **Discovery**: Comparing the Web UI value with the Telnet `******` confirmed that the underlying database stores the key in a reversible or plain format, but only the Web-side CGI scripts have the logic to bypass the `cspd` display filter.

---

## 🔒 System hardening Observations

-   **Level 1 vs Level 2 Accounts**:
    -   Level 1 (`admin`): Full management access.
    -   Level 2 (`user`): Limited view, restricted settings.
-   **Telnet Access**: Requires AppID `1` (`cspd`) authentication to perform most meaningful actions. Standard Linux shell commands are extremely restricted.
-   **DB Decryption**: We explored the `sendcmd 1 DB decry` command. It is intended for internal system recovery and requires specific hashes to execute, making it an ineffective path for simple configuration management.

## 💡 Recommendation for Future Research
Integration of a simple web-scraping utility within the `OnuClient` could allow the API to retrieve the *current* WPA key by logging in as `admin` and parsing the `net_wlan_security_t.gch` file, which is the only reliable way to get the active unmasked key if NVRAM defaults have been changed.
