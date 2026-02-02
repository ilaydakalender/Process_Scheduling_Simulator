import sys
from collections import deque
from copy import deepcopy


# =======================
# PROCESS CLASS
# =======================
class Process:
    def __init__(self, pid, arrival, burst, priority):
        self.pid = pid
        self.arrival = arrival
        self.burst = burst
        self.remaining = burst
        self.priority = priority

        self.finish = 0
        self.turnaround = 0
        self.waiting = 0


# =======================
# READ INPUT FILE
# =======================
def read_processes(filename):
    processes = []
    with open(filename, "r") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()

            # boş veya yorum satırı
            if not line or line.startswith("#"):
                continue

            parts = [p.strip() for p in line.split(",")]

            if len(parts) != 4:
                print(f"⚠️ Skipped invalid line {line_no}: {line}")
                continue

            pid, arrival, burst, priority = parts
            processes.append(
                Process(pid, int(arrival), int(burst), int(priority))
            )

    return processes


# =======================
# METRICS PRINT
# =======================
def print_metrics(processes, idle_time, total_time):
    print("\nProcess | Finish | Turnaround | Waiting")
    print("---------------------------------------")
    for p in processes:
        print(f"{p.pid:<7} | {p.finish:<6} | {p.turnaround:<10} | {p.waiting}")

    avg_ta = sum(p.turnaround for p in processes) / len(processes)
    avg_wt = sum(p.waiting for p in processes) / len(processes)
    cpu_util = ((total_time - idle_time) / total_time) * 100

    print(f"\nAverage Turnaround Time: {avg_ta:.2f}")
    print(f"Average Waiting Time: {avg_wt:.2f}")
    print(f"CPU Utilization: {cpu_util:.1f}%")
    print("=======================================")


# =======================
# FCFS
# =======================
def fcfs(process_list):
    processes = deepcopy(process_list)
    processes.sort(key=lambda p: p.arrival)

    current_time = 0
    idle_time = 0

    print("\n--- FCFS ---")
    print("Gantt Chart: [0]", end="")

    for p in processes:
        if current_time < p.arrival:
            print(f"--idle--[{p.arrival}]", end="")
            idle_time += p.arrival - current_time
            current_time = p.arrival

        current_time += p.burst
        print(f"--{p.pid}--[{current_time}]", end="")

        p.finish = current_time
        p.turnaround = p.finish - p.arrival
        p.waiting = p.turnaround - p.burst

    print()
    print_metrics(processes, idle_time, current_time)


# =======================
# SJF (Non-preemptive)
# =======================
def sjf(process_list):
    processes = deepcopy(process_list)
    remaining = processes[:]
    ready = []

    current_time = 0
    idle_time = 0

    print("\n--- SJF (Non-preemptive) ---")
    print("Gantt Chart: [0]", end="")

    while remaining or ready:
        for p in remaining[:]:
            if p.arrival <= current_time:
                ready.append(p)
                remaining.remove(p)

        if not ready:
            next_arrival = min(p.arrival for p in remaining)
            print(f"--idle--[{next_arrival}]", end="")
            idle_time += next_arrival - current_time
            current_time = next_arrival
            continue

        ready.sort(key=lambda p: (p.burst, p.arrival))
        p = ready.pop(0)

        current_time += p.burst
        print(f"--{p.pid}--[{current_time}]", end="")

        p.finish = current_time
        p.turnaround = p.finish - p.arrival
        p.waiting = p.turnaround - p.burst

    print()
    print_metrics(processes, idle_time, current_time)


# =======================
# PRIORITY SCHEDULING
# =======================
def priority_scheduling(process_list):
    processes = deepcopy(process_list)
    remaining = processes[:]
    ready = []

    current_time = 0
    idle_time = 0

    print("\n--- Priority Scheduling ---")
    print("Gantt Chart: [0]", end="")

    while remaining or ready:
        for p in remaining[:]:
            if p.arrival <= current_time:
                ready.append(p)
                remaining.remove(p)

        if not ready:
            next_arrival = min(p.arrival for p in remaining)
            print(f"--idle--[{next_arrival}]", end="")
            idle_time += next_arrival - current_time
            current_time = next_arrival
            continue

        ready.sort(key=lambda p: (p.priority, p.arrival))
        p = ready.pop(0)

        current_time += p.burst
        print(f"--{p.pid}--[{current_time}]", end="")

        p.finish = current_time
        p.turnaround = p.finish - p.arrival
        p.waiting = p.turnaround - p.burst

    print()
    print_metrics(processes, idle_time, current_time)


# =======================
# ROUND ROBIN
# =======================
def round_robin(process_list, tq):
    processes = deepcopy(process_list)
    remaining = processes[:]
    ready = deque()

    current_time = 0
    idle_time = 0

    print(f"\n--- Round Robin (TQ={tq}) ---")
    print("Gantt Chart: [0]", end="")

    while remaining or ready:
        for p in remaining[:]:
            if p.arrival <= current_time:
                ready.append(p)
                remaining.remove(p)

        if not ready:
            next_arrival = min(p.arrival for p in remaining)
            print(f"--idle--[{next_arrival}]", end="")
            idle_time += next_arrival - current_time
            current_time = next_arrival
            continue

        p = ready.popleft()
        exec_time = min(tq, p.remaining)

        current_time += exec_time
        p.remaining -= exec_time
        print(f"--{p.pid}--[{current_time}]", end="")

        for r in remaining[:]:
            if r.arrival <= current_time:
                ready.append(r)
                remaining.remove(r)

        if p.remaining > 0:
            ready.append(p)
        else:
            p.finish = current_time
            p.turnaround = p.finish - p.arrival
            p.waiting = p.turnaround - p.burst

    print()
    print_metrics(processes, idle_time, current_time)


# =======================
# MAIN
# =======================
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python scheduler.py processes.txt")
        print("  python scheduler.py processes.txt 4")
        print("  python scheduler.py processes.txt -tq 4")
        sys.exit(1)

    filename = sys.argv[1]
    time_quantum = 3  # default

    if len(sys.argv) >= 3:
        try:
            if sys.argv[2] in ("-tq", "--time_quantum"):
                time_quantum = int(sys.argv[3])
            else:
                time_quantum = int(sys.argv[2])
        except:
            print("Invalid time quantum")
            sys.exit(1)

    processes = read_processes(filename)

    print("=== Process Scheduling Simulator ===")
    print(f"Input File: {filename}")
    print(f"Time Quantum: {time_quantum}")
    print("===================================")

    fcfs(processes)
    sjf(processes)
    priority_scheduling(processes)
    round_robin(processes, time_quantum)
