# Professional Network Scanner

*by AOUF* 

A desktop network scanning tool built with Python and [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter), featuring a modern dark-themed GUI, threaded TCP port scanning, scan history tracking, and result export.

> Built for learning purposes — a hands-on look at network fundamentals, GUI architecture, and multithreaded Python applications.

## Features

- 🔍 **TCP Connect Port Scanning** — scan a target IP, hostname, or CIDR range across single ports, comma-separated lists, or ranges (e.g. `22,80,443` or `1-1024`)
- ⚡ **Non-blocking UI** — scans run on a background thread with a live progress bar and per-port results streaming in, so the app never freezes
- 🛑 **Cancel anytime** — stop a running scan mid-way
- 📊 **Dashboard** — summary stats (total scans, open ports found) and a recent-scans list, persisted across restarts
- 📤 **Export Results** — export a single scan or your full scan history to CSV, JSON, or plain text
- ⚙️ **Settings** — configurable theme (Dark/Light/System), default timeout, and default ports, saved to disk
- 🧱 **Clean architecture** — scanning logic (`scanner/`) is fully decoupled from the UI (`ui/`), making it easy to extend or reuse

## Screenshots

### Network Scan
![Network Scan](docs/screenshot-scan.png)

### Dashboard
![Dashboard](docs/screenshot-dashboard.png)

### Export Results
![Export Results](docs/screenshot-export.png)

### Settings
![Settings](docs/screenshot-settings.png)

## Getting Started

### Prerequisites

- Python 3.11+

### Installation

```bash
git clone https://github.com/<your-username>/professional-network-scanner.git
cd professional-network-scanner
pip install -r requirements.txt
```

### Run

```bash
python main.py
```

## Project Structure

```
Professional-Network-Scanner/
├── main.py                  # Entry point
├── config.py                 # App-wide constants
├── scanner/                   # Core scanning engine (no UI dependencies)
│   ├── engine.py               # Orchestrates validation + scanning
│   ├── port_scanner.py         # TCP connect port scanner
│   ├── validation.py           # Target/port input validation
│   ├── result.py                # Typed result models
│   └── discovery/                # Host discovery strategies (ICMP, etc.)
├── ui/                        # CustomTkinter GUI
│   ├── main_window.py
│   ├── network_scan.py         # Scan page (threaded scanning)
│   ├── dashboard.py             # Scan history & stats
│   ├── export_results.py       # CSV/JSON/TXT export
│   └── settings.py               # User preferences
├── utils/                     # Logging, settings & history persistence
└── tests/                     # Unit tests
```

## Roadmap

- [ ] Concurrent (multi-threaded) port scanning for faster large-range scans
- [ ] Full CIDR / subnet sweep support
- [ ] ICMP host discovery (ping sweep)
- [ ] Basic service/banner detection

## Author

**AOUF**
GitHub: [@your-username](https://github.com/aouftajir05)

## License

Distributed under the MIT License. See `LICENSE` for details.
