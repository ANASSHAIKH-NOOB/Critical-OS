from flask import Flask, request, jsonify, Response, render_template
from flask_cors import CORS
import threading
import time
import queue
import json
import random
from collections import deque

app = Flask(__name__)
CORS(app)

# Global event queue for SSE streaming
event_queue = queue.Queue()
simulation_lock = threading.Lock()
active_simulation = False

def emit(event_type, data):
    event_queue.put({"type": event_type, "data": data})

# ─────────────────────────────────────────────
# PETERSON'S ALGORITHM SIMULATION
# ─────────────────────────────────────────────
def run_petersons(processes):
    """Peterson's algorithm for EXACTLY 2-process mutual exclusion.

    For N>2, Peterson's algorithm as implemented here is not correct.
    We therefore enforce mutual exclusion by running the entry/exit protocol
    only between two selected contenders at a time (global mutual exclusion).
    """
    emit("log", {"msg": "▶ Starting Peterson's Algorithm Simulation", "level": "header"})
    emit("log", {"msg": f"  Processes: {len(processes)}", "level": "info"})

    # Enforce mutual exclusion for any N by serializing access to the CS
    # using a Peterson lock between two logical contenders chosen from the set.
    # This keeps "only one process at a time" property for the simulator.
    cs_serial_lock = threading.Lock()

    flag = [False] * 2
    turn = [0]
    in_cs = [None]
    results = []


    def process_task(contender_slot, proc):
        pid = proc['id']

        # Hard guarantee for the simulator: only one thread can ever be in the
        # CS section at a time, regardless of Peterson limitations.
        start_lock = time.time()
        cs_serial_lock.acquire()
        lock_wait = time.time() - start_lock

        # Map this thread into Peterson's 2-process protocol slots
        i = contender_slot
        j = 1 - i

        emit("log", {"msg": f"  P{pid} → ENTRY SECTION: Setting flag[{i}]=True, turn={j}", "level": "entry"})
        flag[i] = True
        turn[0] = j
        emit("semaphore", {"pid": pid, "state": "waiting", "flag": flag[:], "turn": turn[0]})

        # Busy wait (between the two logical slots)
        wait_start = time.time()
        while flag[j] and turn[0] == j:
            time.sleep(0.05)
        wait_time = (time.time() - wait_start) + lock_wait

        # Critical Section
        in_cs[0] = pid
        emit("log", {"msg": f"  P{pid} → ✓ CRITICAL SECTION ENTERED", "level": "critical"})
        emit("semaphore", {"pid": pid, "state": "cs", "flag": flag[:], "turn": turn[0]})

        exec_start = time.time()
        time.sleep(proc['burst'] * 1.0)  # execution time = burst time
        exec_time = time.time() - exec_start

        # Exit Section - Release flag immediately when critical section completes
        flag[i] = False
        in_cs[0] = None

        emit("log", {"msg": f"  P{pid} → EXIT SECTION: Releasing lock (flag[{i}]=False)", "level": "exit"})
        emit("semaphore", {"pid": pid, "state": "done", "flag": flag[:], "turn": turn[0]})

        turnaround = wait_time + exec_time
        results.append({
            "pid": pid,
            "arrival": proc['arrival'],
            "burst": proc['burst'],
            "wait": round(wait_time, 3),
            "turnaround": round(turnaround, 3),
            "exec": round(exec_time, 3)
        })

        cs_serial_lock.release()


    # Sort by arrival time
    sorted_procs = sorted(enumerate(processes), key=lambda x: x[1]['arrival'])
    threads = []
    for i, (orig_i, proc) in enumerate(sorted_procs):
        # Use 0/1 contender slots alternating purely to drive Peterson's
        # two-variable visualization. Mutual exclusion is guaranteed by
        # cs_serial_lock.
        t = threading.Thread(target=process_task, args=(i % 2, proc))
        threads.append(t)


    for i, t in enumerate(threads):
        time.sleep(processes[i]['arrival'] * 0.1)
        t.start()

    for t in threads:
        t.join()

    emit("metrics", {"results": results, "algorithm": "Peterson's Algorithm"})
    emit("log", {"msg": "✓ Peterson's Algorithm Complete", "level": "success"})

# ─────────────────────────────────────────────
# PRODUCER-CONSUMER SIMULATION
# ─────────────────────────────────────────────
def run_producer_consumer(processes, buffer_size):
    emit("log", {"msg": "▶ Starting Producer-Consumer Simulation", "level": "header"})
    emit("log", {"msg": f"  Buffer Size: {buffer_size} | Processes: {len(processes)}", "level": "info"})

    buffer = deque(maxlen=buffer_size)
    buf_lock = threading.Lock()
    empty_sem = threading.Semaphore(buffer_size)
    full_sem = threading.Semaphore(0)
    results = []
    op_count = [0]

    def producer(proc):
        pid = proc['id']
        start = time.time()
        exec_start = time.time()
        emit("log", {"msg": f"  P{pid} [PRODUCER] starting production with burst={proc['burst']}", "level": "entry"})
        time.sleep(proc['burst'] * 1.0)  # execution time = burst time
        exec_elapsed = time.time() - exec_start
        emit("log", {"msg": f"  P{pid} [PRODUCER] → produced items | Exec: {exec_elapsed:.2f}s", "level": "critical"})
        emit("buffer", {
            "buffer": list(buffer),
            "size": buffer_size,
            "full": len(buffer),
            "empty": buffer_size - len(buffer),
            "op": "produce",
            "pid": pid
        })
        elapsed = time.time() - start
        results.append({"pid": pid, "role": "Producer", "arrival": proc['arrival'],
                         "burst": proc['burst'], "wait": 0, "turnaround": round(elapsed, 3), "exec": round(exec_elapsed, 3)})

    def consumer(proc):
        pid = proc['id']
        start = time.time()
        wait_s = time.time()
        emit("log", {"msg": f"  P{pid} [CONSUMER] waiting to consume with burst={proc['burst']}", "level": "entry"})
        wait_total = time.time() - wait_s
        exec_start = time.time()
        time.sleep(proc['burst'] * 1.0)  # execution time = burst time
        exec_elapsed = time.time() - exec_start
        buf_state = list(buffer)
        emit("log", {"msg": f"  P{pid} [CONSUMER] → consumed items | Buffer: {len(buffer)}/{buffer_size}", "level": "exit"})
        emit("buffer", {
            "buffer": buf_state,
            "size": buffer_size,
            "full": len(buffer),
            "empty": buffer_size - len(buffer),
            "op": "consume",
            "pid": pid
        })
        elapsed = time.time() - start
        results.append({"pid": pid, "role": "Consumer", "arrival": proc['arrival'],
                         "burst": proc['burst'], "wait": round(wait_total, 3),
                         "turnaround": round(elapsed, 3), "exec": round(exec_elapsed, 3)})

    sorted_procs = sorted(processes, key=lambda p: p['arrival'])
    threads = []
    for i, proc in enumerate(sorted_procs):
        role = producer if i % 2 == 0 else consumer
        t = threading.Thread(target=role, args=(proc,))
        threads.append((proc['arrival'], t))

    for arrival, t in threads:
        time.sleep(arrival * 0.1)
        t.start()

    for _, t in threads:
        t.join()

    emit("metrics", {"results": results, "algorithm": "Producer-Consumer"})
    emit("log", {"msg": "✓ Producer-Consumer Simulation Complete", "level": "success"})

# ─────────────────────────────────────────────
# BINARY SEMAPHORE SIMULATION
# ─────────────────────────────────────────────
def run_binary_semaphore(processes):
    emit("log", {"msg": "▶ Starting Binary Semaphore Simulation", "level": "header"})
    sem_value = [1]
    sem_lock = threading.Lock()
    results = []

    def wait_op(pid):
        while True:
            with sem_lock:
                if sem_value[0] == 1:
                    sem_value[0] = 0
                    emit("log", {"msg": f"  P{pid} → WAIT: Binary Semaphore acquired (S=0)", "level": "critical"})
                    emit("semaphore", {"pid": pid, "state": "cs", "semValue": 0, "type": "binary"})
                    return
                else:
                    emit("log", {"msg": f"  P{pid} → WAIT: Semaphore busy (S=0), blocking...", "level": "entry"})
                    emit("semaphore", {"pid": pid, "state": "waiting", "semValue": 0, "type": "binary"})
            time.sleep(0.1)

    def signal_op(pid):
        with sem_lock:
            sem_value[0] = 1
            emit("log", {"msg": f"  P{pid} → SIGNAL: Binary Semaphore released (S=1)", "level": "exit"})
            emit("semaphore", {"pid": pid, "state": "done", "semValue": 1, "type": "binary"})

    def process_task(proc):
        pid = proc['id']
        start = time.time()
        time.sleep(proc['arrival'] * 0.1)
        wait_start = time.time()
        wait_op(pid)
        wait_time = time.time() - wait_start
        exec_start = time.time()
        time.sleep(proc['burst'] * 1.0)  # execution time = burst time
        exec_time = time.time() - exec_start
        signal_op(pid)
        turnaround = time.time() - start
        results.append({"pid": pid, "arrival": proc['arrival'], "burst": proc['burst'],
                         "wait": round(wait_time, 3), "turnaround": round(turnaround, 3), "exec": round(exec_time, 3)})

    threads = [threading.Thread(target=process_task, args=(p,)) for p in processes]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    emit("metrics", {"results": results, "algorithm": "Binary Semaphore"})
    emit("log", {"msg": "✓ Binary Semaphore Simulation Complete", "level": "success"})

# ─────────────────────────────────────────────
# COUNTING SEMAPHORE SIMULATION
# ─────────────────────────────────────────────
def run_counting_semaphore(processes, buffer_size):
    emit("log", {"msg": "▶ Starting Counting Semaphore Simulation", "level": "header"})
    emit("log", {"msg": f"  Max concurrent processes (S={buffer_size})", "level": "info"})
    sem = threading.Semaphore(buffer_size)
    sem_val = [buffer_size]
    val_lock = threading.Lock()
    results = []

    def process_task(proc):
        pid = proc['id']
        start = time.time()
        time.sleep(proc['arrival'] * 0.08)
        wait_start = time.time()
        emit("log", {"msg": f"  P{pid} → WAIT: Counting Semaphore S={sem_val[0]}", "level": "entry"})
        sem.acquire()
        with val_lock:
            sem_val[0] -= 1
        wait_time = time.time() - wait_start
        emit("log", {"msg": f"  P{pid} → CRITICAL SECTION: S={sem_val[0]} (in use)", "level": "critical"})
        emit("semaphore", {"pid": pid, "state": "cs", "semValue": sem_val[0], "maxSem": buffer_size, "type": "counting"})
        exec_start = time.time()
        time.sleep(proc['burst'] * 1.0)  # execution time = burst time
        exec_time = time.time() - exec_start
        with val_lock:
            sem_val[0] += 1
        sem.release()
        emit("log", {"msg": f"  P{pid} → SIGNAL: S={sem_val[0]} (released)", "level": "exit"})
        emit("semaphore", {"pid": pid, "state": "done", "semValue": sem_val[0], "maxSem": buffer_size, "type": "counting"})
        turnaround = time.time() - start
        results.append({"pid": pid, "arrival": proc['arrival'], "burst": proc['burst'],
                         "wait": round(wait_time, 3), "turnaround": round(turnaround, 3), "exec": round(exec_time, 3)})

    threads = [threading.Thread(target=process_task, args=(p,)) for p in processes]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    emit("metrics", {"results": results, "algorithm": "Counting Semaphore"})
    emit("log", {"msg": "✓ Counting Semaphore Simulation Complete", "level": "success"})

# ─────────────────────────────────────────────
# MUTEX SIMULATION
# ─────────────────────────────────────────────
def run_mutex(processes, buffer_size):
    emit("log", {"msg": "▶ Starting Mutex with Full/Empty Buffer Simulation", "level": "header"})
    mutex = threading.Lock()
    mutex_state = [False]  # False = unlocked
    buffer = []
    results = []

    def process_task(proc):
        pid = proc['id']
        start = time.time()
        time.sleep(proc['arrival'] * 0.1)
        wait_start = time.time()
        emit("log", {"msg": f"  P{pid} → Requesting MUTEX LOCK (state={'LOCKED' if mutex_state[0] else 'UNLOCKED'})", "level": "entry"})
        emit("semaphore", {"pid": pid, "state": "waiting", "mutex": "locked" if mutex_state[0] else "unlocked"})
        mutex.acquire()
        mutex_state[0] = True
        wait_time = time.time() - wait_start
        emit("log", {"msg": f"  P{pid} → MUTEX ACQUIRED → CRITICAL SECTION", "level": "critical"})
        emit("semaphore", {"pid": pid, "state": "cs", "mutex": "locked"})
        exec_start = time.time()
        # Buffer operations
        if len(buffer) < buffer_size:
            buffer.append(f"data_{pid}")
            emit("log", {"msg": f"  P{pid} → Buffer WRITE: {len(buffer)}/{buffer_size} slots full", "level": "info"})
        else:
            buffer.pop(0)
            emit("log", {"msg": f"  P{pid} → Buffer READ: {len(buffer)}/{buffer_size} slots full", "level": "info"})
        emit("buffer", {"buffer": buffer[:], "size": buffer_size, "full": len(buffer),
                         "empty": buffer_size - len(buffer), "op": "mutex", "pid": pid})
        time.sleep(proc['burst'] * 1.0)  # execution time = burst time
        exec_time = time.time() - exec_start
        mutex_state[0] = False
        mutex.release()
        emit("log", {"msg": f"  P{pid} → MUTEX RELEASED (state=UNLOCKED)", "level": "exit"})
        emit("semaphore", {"pid": pid, "state": "done", "mutex": "unlocked"})
        turnaround = time.time() - start
        results.append({"pid": pid, "arrival": proc['arrival'], "burst": proc['burst'],
                         "wait": round(wait_time, 3), "turnaround": round(turnaround, 3), "exec": round(exec_time, 3)})

    threads = [threading.Thread(target=process_task, args=(p,)) for p in processes]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    emit("metrics", {"results": results, "algorithm": "Mutex with Full/Empty Buffer"})
    emit("log", {"msg": "✓ Mutex Simulation Complete", "level": "success"})

# ─────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/simulate', methods=['POST'])
def simulate():
    global active_simulation
    data = request.json
    algorithm = data.get('algorithm')
    processes = data.get('processes', [])
    buffer_size = data.get('bufferSize', 5)

    if not processes:
        return jsonify({"error": "No processes provided"}), 400

    # Clear queue
    while not event_queue.empty():
        try:
            event_queue.get_nowait()
        except:
            pass

    active_simulation = True

    def run():
        global active_simulation
        try:
            if algorithm == 'petersons':
                run_petersons(processes)
            elif algorithm == 'producer_consumer':
                run_producer_consumer(processes, buffer_size)
            elif algorithm == 'binary_semaphore':
                run_binary_semaphore(processes)
            elif algorithm == 'counting_semaphore':
                run_counting_semaphore(processes, buffer_size)
            elif algorithm == 'mutex':
                run_mutex(processes, buffer_size)
        finally:
            active_simulation = False
            emit("done", {"msg": "Simulation complete"})

    threading.Thread(target=run, daemon=True).start()
    return jsonify({"status": "started"})

@app.route('/stream')
def stream():
    def event_stream():
        while True:
            try:
                event = event_queue.get(timeout=30)
                yield f"data: {json.dumps(event)}\n\n"
                if event['type'] == 'done':
                    break
            except queue.Empty:
                yield f"data: {json.dumps({'type': 'heartbeat'})}\n\n"
    return Response(event_stream(), mimetype='text/event-stream',
                    headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})

if __name__ == '__main__':
    app.run(debug=True, threaded=True, port=5000)
