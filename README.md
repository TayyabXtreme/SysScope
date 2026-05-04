# SysScope

SysScope is a desktop system monitor built with Python and Tkinter. It provides a clean, card-based dashboard for CPU/RAM/Disk usage, a live process list with sorting and search, and performance graphs backed by matplotlib.

Repo: https://github.com/TayyabXtreme/SysScope

## Highlights
- Dashboard gauges for CPU, RAM, and Disk usage
- System summary, memory, and network cards
- Process list with search, sorting, and kill action
- Live performance graphs for CPU and RAM history
- Dark theme with consistent typography and spacing

## Screenshots
![Dashboard](assets/dashboard.png)
![Processes](assets/process.png)
![Performance](assets/performance.png)

## Tech Stack
- UI: Tkinter
- System metrics: psutil
- Charts: matplotlib (TkAgg)
- Data handling: numpy (via matplotlib), standard library

## Requirements
- A Python version compatible with the pinned requirements in requirements.txt
- Tkinter (ships with most Python distributions)

## Quick Start
Clone the repo:

```bash
git clone https://github.com/TayyabXtreme/SysScope.git
cd SysScope
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the app:

```bash
python main.py
```

## Usage Overview
- Dashboard tab: live CPU/RAM/Disk gauges plus system, memory, and network cards.
- Processes tab: filter by name, sort by CPU/Memory/Name/PID, and terminate selected processes.
- Performance tab: 60-sample rolling charts for CPU and RAM usage.

## Project Structure
```
main.py
requirements.txt
app/
    main_window.py
    theme.py
    utils/
        system_info.py
    widgets/
        dashboard.py
        gauge.py
        graphs.py
        process_list.py
assets/
```

### Key Modules
- main.py: Entry point. Creates and runs the Tkinter app.
- app/main_window.py: Main window, layout, sidebar navigation, refresh loop.
- app/theme.py: Centralized colors and font definitions.
- app/utils/system_info.py: System data collection and process utilities using psutil.
- app/widgets/dashboard.py: Dashboard tab and info cards.
- app/widgets/gauge.py: Circular gauge widget and reusable info card widget.
- app/widgets/graphs.py: Matplotlib-based CPU/RAM history graphs.
- app/widgets/process_list.py: Process table, sorting, search, and kill action.

## How It Works
- The app refreshes every 1000 ms (REFRESH_MS in app/main_window.py).
- Each tab exposes a refresh() method that pulls new system data.
- System data comes from psutil and is normalized for display.
- Graphs keep a fixed 60-sample history window.

## Configuration
- Refresh rate: change REFRESH_MS in app/main_window.py.
- Theme: edit colors and fonts in app/theme.py.

## Notes and Limitations
- Process termination depends on OS permissions; admin/root may be required.
- Disk gauge uses the first available partition only.
- Network counters show totals since boot (not per-second throughput).

## Troubleshooting
- If matplotlib fails to render, ensure Tkinter is installed and working.
- If process list is empty, check OS permissions and psutil installation.

## License
No license file is included. Add a LICENSE file if you plan to distribute or reuse the project.
