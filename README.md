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
- Right panel shows **⚙️ spinning** with "Simulation running..." in metrics area

#### 5. Review Results
After simulation completes:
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

## 7. Running Tests

The project includes **29 automated tests** using pytest:

```powershell
# Run all tests
.venv\Scripts\pytest test_app.py -v

# Run a specific test class
.venv\Scripts\pytest test_app.py::TestEndpoints -v
.venv\Scripts\pytest test_app.py::TestPetersonsAlgorithm -v
.venv\Scripts\pytest test_app.py::TestBinarySemaphore -v
.venv\Scripts\pytest test_app.py::TestCountingSemaphore -v
.venv\Scripts\pytest test_app.py::TestMutex -v
.venv\Scripts\pytest test_app.py::TestMetrics -v
.venv\Scripts\pytest test_app.py::TestEdgeCases -v

# Run a single test
.venv\Scripts\pytest test_app.py -k "test_petersons_two_processes" -v

# Skip the slow large-burst test
.venv\Scripts\pytest test_app.py -v -k "not test_large_burst"
```

### Test Categories

| Test Class | Tests | What It Covers |
|---|---|---|
| `TestEndpoints` | 8 | Flask API routes (GET /, POST /simulate, GET /stream) |
| `TestPetersonsAlgorithm` | 3 | Peterson's execution, N-processes, event emission |
| `TestProducerConsumer` | 3 | Buffer operations, produce/consume events |
| `TestBinarySemaphore` | 2 | Mutual exclusion, state transitions |
| `TestCountingSemaphore` | 2 | Concurrency limit, all processes complete |
| `TestMutex` | 2 | Mutual exclusion, CS state transitions |
| `TestMetrics` | 3 | Results structure, timing info, turnaround ≥ wait |
| `TestEdgeCases` | 6 | Single process, zero arrival, many processes |

---

## 8. Generating the Report

To regenerate the project report in both **DOCX** and **PDF** formats:

```powershell
.venv\Scripts\python generate_report.py
```

This creates/overwrites:
- `Project_Report_CriticalOS.docx` — Microsoft Word format
- `Project_Report_CriticalOS.pdf` — PDF format

Both documents are ~10–12 pages covering: Title, Problem Statement, Applied OS Concepts, Methodology, Code Explanation, Architecture Diagrams, Challenges, Conclusion, and References.

---

## 9. Algorithm Descriptions

### Peterson's Algorithm
Software-only mutual exclusion for two processes using `flag[]` (intent) and `turn` (priority) variables. Processes are sorted by arrival time and started as threads. A busy-wait loop blocks until the other process releases its flag.

**Guarantees:** Mutual Exclusion ✅ | Progress ✅ | Bounded Waiting ✅

### Producer-Consumer (Bounded Buffer)
Classic IPC pattern with a shared bounded buffer (`deque`). Processes alternate as Producers (even index) or Consumers (odd index) by arrival order. Semaphores coordinate buffer capacity.

**Prevents:** Buffer overflow ✅ | Buffer underflow ✅

### Binary Semaphore
S ∈ {0, 1}. WAIT (P) acquires if S=1, blocks if S=0. SIGNAL (V) releases. All threads start concurrently and arrive based on their arrival time. Busy-wait polling every 100ms.

**Use case:** Strict mutual exclusion, one resource

### Counting Semaphore
S ∈ {0..N}. Up to N processes can hold the semaphore simultaneously. Uses Python's `threading.Semaphore(N)` — blocking (no busy-wait). Processes are unblocked FIFO.

**Use case:** Resource pools (connection pools, thread pools)

### Mutex with Full/Empty Buffer
`threading.Lock()` serializes buffer access. One process at a time writes (if buffer not full) or reads (if full). Pure FIFO blocking — no busy-wait.

**Use case:** Concurrent shared-memory buffer management

---

## 10. Troubleshooting

### ❌ `python` command not found
Use the full venv path:
```powershell
.venv\Scripts\python app.py
```

### ❌ `Address already in use` on port 5000
Another process is using port 5000. Either stop it, or change the port in `app.py`:
```python
app.run(debug=True, threaded=True, port=5001)  # change port here
```

### ❌ Browser shows "Cannot reach backend" in terminal
The Flask server is not running. Make sure you started it with:
```powershell
.venv\Scripts\python app.py
```

### ❌ Simulation takes too long
Large burst times (e.g., burst=10) cause 10-second execution delays. Use burst values of **1–5** for quick simulations.

### ❌ PowerShell script execution policy error
Run this once to allow local scripts:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### ❌ `ModuleNotFoundError: No module named 'flask'`
The venv isn't activated. Reinstall:
```powershell
.venv\Scripts\pip install flask flask-cors
```

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Serves the main UI (index.html) |
| `POST` | `/simulate` | Starts a simulation. Body: `{algorithm, processes, bufferSize}` |
| `GET` | `/stream` | SSE stream of simulation events |

### POST /simulate — Request Body

```json
{
  "algorithm": "petersons",
  "processes": [
    { "id": 1, "arrival": 0, "burst": 3 },
    { "id": 2, "arrival": 1, "burst": 2 }
  ],
  "bufferSize": 5
}
```

**Algorithm values:** `petersons` | `producer_consumer` | `binary_semaphore` | `counting_semaphore` | `mutex`

### SSE Event Types

| Event Type | Data |
|---|---|
| `log` | `{ msg, level }` — terminal log entry |
| `semaphore` | `{ pid, state, semValue, type, flag, turn, mutex }` |
| `buffer` | `{ buffer, size, full, empty, op, pid }` |
| `metrics` | `{ results[], algorithm }` — final performance data |
| `done` | `{ msg }` — simulation complete signal |
| `heartbeat` | `{}` — keepalive every 30s |

---

## Author

**Project:** CriticalOS — Concurrency Simulator  
**Course:** Operating Systems  
**Year:** 2025–2026

---

*Built with Python · Flask · Server-Sent Events · HTML5/CSS3/JavaScript*
