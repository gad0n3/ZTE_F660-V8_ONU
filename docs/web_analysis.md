# ZTE F660 Web Interface Analysis

This document analyzes the web management interface of the ZTE F660 ONU (HTTP/HTTPS).

## 🔐 Login Mechanism & Security
The login page (`http://192.168.1.1/`) uses a challenge-response system to secure credentials over unencrypted HTTP.

### MD5 Challenge-Response
1. **Challenge**: The server provides a random number/token when the login page loads.
2. **Hashing**: The client-side JavaScript (`js/MD5.js`) hashes the password using MD5, combined with the challenge token.
3. **Transmission**: Only the hash is sent to the router, preventing simple password sniffing.

### Form Identities
- **Username Field**: `Frm_Username`
- **Password Field**: `Frm_Password`
- **Login Trigger**: `LoginId`

## 🔍 Metadata & Version Discovery
Even before logging in, browser-level reconnaissance reveals critical system information.

### JavaScript Version Indicators
Inspection of the global JavaScript scope on the landing page revealed:
- `CurrentVerion` (Internal Version): `198`
- `Model`: `F660`

### HTTP Header Fingerprinting
The server identifies itself as:
```http
Server: Mini web server 1.0 ZTE corp 2005.
```
This indicates a legacy embedded web server, common in ZTE ONU devices from this era.

## 📂 Web Directory Structure
The following paths were probed during reconnaissance:

- **`/`**: Main login and landing page.
- **`/js/`**: Client-side logic (MD5 handling, form validation).
- **`/img/`**: UI assets.
- **`/webpages/html/`**: The root for the HTML interface files (accessible as root via Telnet).

> [!WARNING]
> Many typical "backdoor" paths (like `/telnet.html` or `/debug.php`) are disabled or redirect to 404 in newer firmware versions like V8.0. Discovery of management ports must be done via network scanning (e.g., Nmap).
