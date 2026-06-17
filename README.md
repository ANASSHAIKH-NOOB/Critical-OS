# CriticalOS — Concurrency Simulator

> **A real-time, web-based simulator for classical Operating System process synchronization algorithms.**

[![Python](https://img.shields.io/badge/Python-3.13-blue)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.1-teal)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Features](#2-features)
3. [Software Dependencies](#3-software-dependencies)
4. [Project Structure](#4-project-structure)
5. [How to Run the Project](#5-how-to-run-the-project)
   - [Quick Start (Recommended)](#quick-start-recommended)
   - [Manual Setup](#manual-setup)
6. [Usage Instructions](#6-usage-instructions)
7. [Running Tests](#7-running-tests)
8. [Generating the Report](#8-generating-the-report)
9. [Algorithm Descriptions](#9-algorithm-descriptions)
10. [Troubleshooting](#10-troubleshooting)

---

## 1. Project Overview

**CriticalOS** is an interactive web application that simulates and visualizes five classical OS process synchronization mechanisms in real time:

| Algorithm | Category |
|---|---|
| Peterson's Algorithm | Software Mutual Exclusion |
| Producer-Consumer Problem | Bounded Buffer / Semaphores |
| Binary Semaphore | S ∈ {0, 1} |
| Counting Semaphore | S ∈ {0..N} |
| Mutex with Full/Empty Buffer | Lock-based Buffer Management |

The backend runs simulations using Python threads and streams execution events to the browser using **Server-Sent Events (SSE)**. The frontend visualizes process states, semaphore values, buffer contents, and performance metrics in real time.

---

## 2. Features

- ✅ **5 synchronization algorithms** fully simulated with real OS threading primitives
- ✅ **Real-time terminal logs** streaming timestamped, color-coded execution steps
- ✅ **CPU Tracker** — live chips showing processes in Queued / Critical Section / Completed states
- ✅ **Status Bar** — live semaphore value, mutex lock state, and buffer slot visualization
- ✅ **Algorithm Info Panel** — always-visible descriptions with detailed scheduling explanations
- ✅ **Performance Metrics** — per-process Wait, Exec, Turnaround, CPU Utilization table
- ✅ **Three-column responsive layout** — control panel, live simulation, and docs side by side
- ✅ **29 automated tests** covering all endpoints and algorithm correctness

---

## 3. Software Dependencies

### Runtime Requirements

| Package | Version | Purpose |
|---|---|---|
| **Python** | 3.10+ (3.13 recommended) | Runtime environment |
| **Flask** | 3.1.x | Web server & API |
| **flask-cors** | 6.0.x | Cross-Origin Resource Sharing |
| **Werkzeug** | 3.1.x | WSGI utilities (Flask dependency) |

### Standard Library Modules Used (no install needed)

| Module | Usage |
|---|---|
| `threading` | Simulating concurrent processes |
| `queue` | Thread-safe SSE event bus |
| `time` | Arrival delay & burst time simulation |
| `json` | SSE event serialization |
| `collections.deque` | Bounded buffer for Producer-Consumer |

### Development / Report Generation (optional)

| Package | Version | Purpose |
|---|---|---|
| **pytest** | 9.0.x | Running automated tests |
| **python-docx** | 1.2.x | Generating `.docx` report |
| **reportlab** | 4.5.x | Generating `.pdf` report |
| **pillow** | 12.x | Image support for ReportLab |

> All packages above are already installed in the project's `.venv` virtual environment.

---

## 4. Project Structure

```
OS PROJECT/
│
├── app.py                          # Flask backend — all simulation logic
├── templates/
│   └── index.html                  # Frontend UI (HTML + CSS + JavaScript)
│
├── test_app.py                     # 29 pytest unit & integration tests
├── generate_report.py              # Script to generate DOCX & PDF report
│
├── Project_Report_CriticalOS.docx  # Generated project report (Word)
├── Project_Report_CriticalOS.pdf   # Generated project report (PDF)
├── README.md                       # This file
│
├── .venv/                          # Python virtual environment
│   └── Scripts/
│       ├── python.exe
│       ├── pip.exe
│       └── pytest.exe
│
└── index (1).html                  # Original standalone HTML (backup)
```

---

## 5. How to Run the Project

### Quick Start (Recommended)

The project uses a pre-configured virtual environment. No additional installation is required.

**Step 1** — Open a terminal / PowerShell in the project folder:

```powershell
cd "c:\Users\navee\Downloads\OS PROJECT"
```

**Step 2** — Start the Flask server:

```powershell
.venv\Scripts\python app.py
```

**Step 3** — Open your browser and navigate to:

```
http://127.0.0.1:5000
```

That's it! The simulator is now running.

---

### Manual Setup

If the `.venv` is missing or you want to set up from scratch:

**Step 1** — Ensure Python 3.10+ is installed:

```powershell
python --version
```

**Step 2** — Create a virtual environment:

```powershell
python -m venv .venv
```

**Step 3** — Activate the virtual environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows Command Prompt
.venv\Scripts\activate.bat
```

**Step 4** — Install dependencies:

```powershell
.venv\Scripts\pip install flask flask-cors pytest python-docx reportlab pillow
```

**Step 5** — Run the server:

```powershell
.venv\Scripts\python app.py
```

**Step 6** — Open browser at `http://127.0.0.1:5000`

---

## 6. Usage Instructions

### Interface Overview

The UI is divided into **three columns**:

```
┌─────────────────┬──────────────────────────┬───────────────────┐
│  LEFT SIDEBAR   │      CENTER PANEL         │   RIGHT SIDEBAR   │
│                 │                           │                   │
│ • Algorithm     │ • CPU Process Tracker     │ • Algorithm Info  │
│   Selection     │   (Queued/CS/Completed)   │   (always shown)  │
│                 │                           │                   │
│ • Process Queue │ • Status Bar              │ • Performance     │
│   (PID/Arrival/ │   (Semaphore / Mutex /    │   Metrics Table   │
│    Burst table) │    Buffer state)          │   (after sim)     │
│                 │                           │                   │
│ • Add Process   │ • Terminal Log Stream     │                   │
│ • Buffer Config │   (real-time events)      │                   │
│ • Execute Btn   │                           │                   │
└─────────────────┴──────────────────────────┴───────────────────┘
```

### Step-by-Step Usage

#### 1. Select an Algorithm
Click any algorithm button in the left panel:
- **Peterson's Algorithm** — 2-process software mutual exclusion
- **Producer-Consumer** — bounded buffer with semaphores
- **Binary Semaphore** — S ∈ {0, 1} strict exclusion
- **Counting Semaphore** — up to N concurrent processes
- **Mutex + Buffer** — lock-based buffer management

> The **Algorithm Info** panel on the right updates immediately with a full description and scheduling mechanism.

#### 2. Configure Processes
Default processes are pre-loaded (P1–P4 with varied arrival/burst times).

To add a custom process:
- Set **Arrival Time** (when the process arrives, in simulation units)
- Set **Burst Time** (how long the process executes in the critical section)
- Click **`+ ADD PROCESS`** or press **Enter**

To remove a process: click the `x` button in the process table row.

#### 3. Configure Buffer Size (if applicable)
For **Producer-Consumer**, **Counting Semaphore**, and **Mutex + Buffer**:
- A **Buffer Config** section appears in the sidebar
- Set the buffer/resource pool size (default: 5, range: 1–20)

#### 4. Run the Simulation
Click the **`EXECUTE SIMULATION`** button.

During execution:
- Terminal streams **color-coded log entries** in real time
- CPU Tracker shows process **state chips** moving through states
- Status Bar shows live **semaphore value**, **mutex state**, and **buffer occupancy**
- The right panel shows **⚙️ spinning** with "Simulation running..." in the metrics area

#### 5. Review Results
After the simulation completes:
- **Performance Metrics table** populates with per-process data:
  - PID, Role, Arrival, Burst
  - **Wait Time** (orange) — time spent waiting for access
  - **Exec Time** — actual CPU execution duration
  - **Turnaround Time** (green) — total time from arrival to completion
  - **CPU Utilization %** — exec / turnaround × 100
- **Average statistics** shown below: Avg Wait, Avg Turnaround, Avg CPU Util

#### 6. Switch Algorithms
Click a different algorithm at any time to:
- Update the Algorithm Info panel instantly
- Reset the metrics placeholder
- Run a new simulation with the same or different processes

---

### State Color Legend

| Color | State |
|---|---|
| 🟢 **Green** | In Critical Section / CS acquired |
| 🟠 **Orange** | Entry Section / Waiting for access |
| 🟣 **Purple** | Exit Section / Released |
| ⚫ **Gray** | Completed / Done |
| 🔵 **Teal** | Queued / Not yet started |

---
