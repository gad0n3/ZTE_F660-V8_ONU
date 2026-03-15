# ZTE F660 ONU Reverse Engineering Wiki

Welcome to the technical wiki for the ZTE F660 ONU project. This wiki contains exhaustive details about the discovery process, internal system architecture, and technical implementation of the Proxy API.

## 📖 Navigation

### [1. Web Crawling & Reconnaissance](file:///home/nigma/reverse-engineering/ZTE_F660-V8_ONU/wiki/web_recon.md)
Detailed methodology on how the web interface was mapped, how version info was extracted, and how hidden endpoints were probed.

### [2. Database Internals & Command Mastery](file:///home/nigma/reverse-engineering/ZTE_F660-V8_ONU/wiki/database_internals.md)
Deep dive into the `sendcmd` system, the `cspd` management daemon, and the complete list of database tables and properties.

### [3. Implementation & Parsing Logic](file:///home/nigma/reverse-engineering/ZTE_F660-V8_ONU/wiki/implementation.md)
Technical breakdown of the `OnuClient` Python implementation, including XML parsing, Telnet buffer management, and echo stripping.

### [4. Credentials & Security Bypass](file:///home/nigma/reverse-engineering/ZTE_F660-V8_ONU/wiki/security.md)
How the password masking was analyzed and the NVRAM fallback mechanism used to recover factory credentials.

---

## 🛠 Project Purpose
The goal of this project is to provide a programmatic "Proxy API" that allows users to manage their ONU without using the visual web interface, enabling automation and remote management via CLI.
