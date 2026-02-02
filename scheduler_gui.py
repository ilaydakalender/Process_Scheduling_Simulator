import sys
import argparse
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from collections import deque
from copy import deepcopy



# PROCESS CLASS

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
        self.start_time = -1
        
    def __str__(self):
        return f"{self.pid}: AT={self.arrival}, BT={self.burst}, P={self.priority}"
    
    def __repr__(self):
        return self.__str__()



def read_processes(filename):
    processes = []
    with open(filename, "r") as f:
        for line in f:
            line = line.strip()

            # boş veya yorum satırıysa geç
            if not line or line.startswith("#"):
                continue

            parts = [p.strip() for p in line.split(",")]

            if len(parts) != 4:
                raise ValueError(f"Invalid line format: {line}")

            pid = parts[0]
            arrival = int(parts[1])
            burst = int(parts[2])
            priority = int(parts[3])

            processes.append(Process(pid, arrival, burst, priority))

    return processes




# METRICS CALCULATION

def calculate_metrics(processes, total_time, idle_time):
    """Calculate and return metrics for all processes"""
    for p in processes:
        p.turnaround = p.finish - p.arrival
        p.waiting = p.turnaround - p.burst
    
    total_burst = sum(p.burst for p in processes)
    cpu_utilization = (total_burst / total_time) * 100 if total_time > 0 else 0
    avg_turnaround = sum(p.turnaround for p in processes) / len(processes)
    avg_waiting = sum(p.waiting for p in processes) / len(processes)
    
    return {
        'avg_turnaround': avg_turnaround,
        'avg_waiting': avg_waiting,
        'cpu_utilization': cpu_utilization,
        'total_time': total_time,
        'idle_time': idle_time
    }


def format_output(algorithm_name, gantt_chart, processes, metrics):
    """Format output as required in assignment"""
    output = f"\n{'='*60}\n"
    output += f"Scheduling Algorithm: {algorithm_name}\n"
    output += f"{'='*60}\n"
    output += f"Gantt Chart: {gantt_chart}\n\n"
    
    output += "Process   | Finish Time | Turnaround Time | Waiting Time\n"
    output += "-" * 55 + "\n"
    
    for p in sorted(processes, key=lambda x: x.pid):
        output += f"{p.pid:<9} | {p.finish:<11} | {p.turnaround:<15} | {p.waiting:<11}\n"
    
    output += f"\nAverage Turnaround Time: {metrics['avg_turnaround']:.2f}\n"
    output += f"Average Waiting Time: {metrics['avg_waiting']:.2f}\n"
    output += f"CPU Utilization: {metrics['cpu_utilization']:.1f}%\n"
    output += f"Total Simulation Time: {metrics['total_time']}\n"
    
    return output


# SCHEDULING ALGORITHMS

def fcfs(processes):
    """First-Come, First-Served (Non-preemptive)"""
    procs = deepcopy(processes)
    procs.sort(key=lambda x: x.arrival)
    
    current_time = 0
    idle_time = 0
    gantt_events = []
    
    for p in procs:
        if current_time < p.arrival:
            idle_time += p.arrival - current_time
            current_time = p.arrival
        
        p.start_time = current_time
        current_time += p.burst
        p.finish = current_time
        gantt_events.append((p.start_time, p.finish, p.pid))
    
    # Create Gantt chart string
    gantt_chart = f"[{gantt_events[0][0]}]" if gantt_events else "[0]"
    for start, end, pid in gantt_events:
        gantt_chart += f"--{pid}--[{end}]"
    
    metrics = calculate_metrics(procs, current_time, idle_time)
    output = format_output("FCFS (First-Come, First-Served)", gantt_chart, procs, metrics)
    
    return output, procs, metrics, gantt_events


def sjf(processes):
    """Shortest Job First (Non-preemptive)"""
    procs = deepcopy(processes)
    remaining = sorted(procs, key=lambda x: x.arrival)
    ready_queue = []
    current_time = 0
    idle_time = 0
    gantt_events = []
    completed = []
    
    while remaining or ready_queue:
        # Add arrived processes to ready queue
        for p in remaining[:]:
            if p.arrival <= current_time:
                ready_queue.append(p)
                remaining.remove(p)
        
        if not ready_queue:
            # CPU idle
            next_arrival = min(p.arrival for p in remaining)
            idle_time += next_arrival - current_time
            current_time = next_arrival
            continue
        
        # Select process with shortest burst time (FCFS tie-breaker)
        ready_queue.sort(key=lambda x: (x.burst, x.arrival))
        p = ready_queue.pop(0)
        
        p.start_time = current_time
        current_time += p.burst
        p.finish = current_time
        gantt_events.append((p.start_time, p.finish, p.pid))
        completed.append(p)
    
    # Create Gantt chart string
    if gantt_events:
        gantt_chart = f"[{gantt_events[0][0]}]"
        for start, end, pid in gantt_events:
            gantt_chart += f"--{pid}--[{end}]"
    else:
        gantt_chart = "[0]"
    
    metrics = calculate_metrics(completed, current_time, idle_time)
    output = format_output("SJF (Shortest Job First)", gantt_chart, completed, metrics)
    
    return output, completed, metrics, gantt_events


def priority_scheduling(processes):
    """Priority Scheduling (Non-preemptive) - Lower number = Higher priority"""
    procs = deepcopy(processes)
    remaining = sorted(procs, key=lambda x: x.arrival)
    ready_queue = []
    current_time = 0
    idle_time = 0
    gantt_events = []
    completed = []
    
    while remaining or ready_queue:
        
        for p in remaining[:]:
            if p.arrival <= current_time:
                ready_queue.append(p)
                remaining.remove(p)
        
        if not ready_queue:
            # CPU idle
            next_arrival = min(p.arrival for p in remaining)
            idle_time += next_arrival - current_time
            current_time = next_arrival
            continue
        
        
        ready_queue.sort(key=lambda x: (x.priority, x.arrival))
        p = ready_queue.pop(0)
        
        p.start_time = current_time
        current_time += p.burst
        p.finish = current_time
        gantt_events.append((p.start_time, p.finish, p.pid))
        completed.append(p)
    

    if gantt_events:
        gantt_chart = f"[{gantt_events[0][0]}]"
        for start, end, pid in gantt_events:
            gantt_chart += f"--{pid}--[{end}]"
    else:
        gantt_chart = "[0]"
    
    metrics = calculate_metrics(completed, current_time, idle_time)
    output = format_output("Priority Scheduling", gantt_chart, completed, metrics)
    
    return output, completed, metrics, gantt_events


def round_robin(processes, time_quantum):
    """Round Robin Scheduling (Preemptive)"""
    procs = deepcopy(processes)
    for p in procs:
        p.remaining = p.burst
        p.start_time = -1
    
    ready_queue = deque()
    remaining = sorted(procs, key=lambda x: x.arrival)
    current_time = 0
    idle_time = 0
    gantt_events = []
    
    while remaining or ready_queue or any(p.remaining > 0 for p in procs if p not in remaining):
    
        for p in remaining[:]:
            if p.arrival <= current_time:
                ready_queue.append(p)
                remaining.remove(p)
        
        if not ready_queue:
            if remaining:
                next_arrival = min(p.arrival for p in remaining)
                idle_time += next_arrival - current_time
                current_time = next_arrival
                continue
            else:
                break
        
       
        p = ready_queue.popleft()
        
        if p.start_time == -1:
            p.start_time = current_time
        
        exec_time = min(time_quantum, p.remaining)
        gantt_events.append((current_time, current_time + exec_time, p.pid))
        current_time += exec_time
        p.remaining -= exec_time
        
        for new_p in remaining[:]:
            if new_p.arrival <= current_time:
                ready_queue.append(new_p)
                remaining.remove(new_p)
        
        # If process not finished, add back to ready queue
        if p.remaining > 0:
            ready_queue.append(p)
        else:
            p.finish = current_time
    
    
    if gantt_events:
        gantt_chart = f"[{gantt_events[0][0]}]"
        for start, end, pid in gantt_events:
            gantt_chart += f"--{pid}--[{end}]"
    else:
        gantt_chart = "[0]"
    
    completed = [p for p in procs if p.finish > 0]
    metrics = calculate_metrics(completed, current_time, idle_time)
    output = format_output(f"Round Robin (Time Quantum={time_quantum})", gantt_chart, completed, metrics)
    
    return output, completed, metrics, gantt_events


# COMPARISON FUNCTIONS

def compare_algorithms(processes, time_quantum=3):
    """Run all algorithms and compare results"""
    results = {}
    
    results['FCFS'] = fcfs(processes)
    results['SJF'] = sjf(processes)
    results['Priority'] = priority_scheduling(processes)
    results['Round Robin'] = round_robin(processes, time_quantum)
    
    comparison = "\n" + "="*80 + "\n"
    comparison += "COMPARISON OF ALL SCHEDULING ALGORITHMS\n"
    comparison += "="*80 + "\n"
    comparison += f"{'Algorithm':<20} {'Avg Turnaround':<15} {'Avg Waiting':<15} {'CPU Util (%)':<12}\n"
    comparison += "-"*80 + "\n"
    
    for algo_name, (output, procs, metrics, gantt) in results.items():
        comparison += f"{algo_name:<20} {metrics['avg_turnaround']:<15.2f} "
        comparison += f"{metrics['avg_waiting']:<15.2f} {metrics['cpu_utilization']:<12.1f}\n"
    
    comparison += "="*80 + "\n"
    
    return comparison, results


# GUI FUNCTIONS

class SchedulingSimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Process Scheduling Simulator")
        self.root.geometry("1000x680")
        self.root.configure(bg="#2b0f3f")
        
        self.processes = []
        self.current_results = None
        
        self.setup_ui()
        
    def setup_ui(self):
        
        header_frame = tk.Frame(self.root, bg="#2b0f3f")
        header_frame.pack(fill="x", padx=20, pady=5)
        
        title_label = tk.Label(header_frame, 
                              text="Process Scheduling Simulator",
                              font=("Segoe UI", 20, "bold"),
                              bg="#2b0f3f", 
                              fg="#e0b3ff")
        title_label.pack(pady=5)
        
       
        control_frame = tk.Frame(self.root, bg="#3d155f", relief=tk.RAISED, borderwidth=2)
        control_frame.pack(fill="x", padx=20, pady=10)
        
        
        file_frame = tk.Frame(control_frame, bg="#3d155f")
        file_frame.pack(fill="x", padx=15, pady=8)
        
        tk.Label(file_frame, 
                text="Input File:",
                font=("Segoe UI", 10, "bold"),
                bg="#3d155f",
                fg="white").pack(side="left", padx=5)
        
        self.file_entry = tk.Entry(file_frame, width=50, font=("Segoe UI", 10))
        self.file_entry.pack(side="left", padx=5)
        
        tk.Button(file_frame,
                 text="Browse",
                 command=self.browse_file,
                 bg="#9333ea",
                 fg="white",
                 font=("Segoe UI", 10),
                 activebackground="#a855f7",
                 activeforeground="white",
                 relief=tk.RAISED).pack(side="left", padx=5)
        
      
        quantum_frame = tk.Frame(control_frame, bg="#3d155f")
        quantum_frame.pack(fill="x", padx=15, pady=5)
        
        tk.Label(quantum_frame,
                text="Time Quantum (for RR):",
                font=("Segoe UI", 10, "bold"),
                bg="#3d155f",
                fg="white").pack(side="left", padx=5)
        
        self.quantum_entry = tk.Entry(quantum_frame, width=10, font=("Segoe UI", 10))
        self.quantum_entry.insert(0, "3")
        self.quantum_entry.pack(side="left", padx=5)
        
        
        button_frame = tk.Frame(control_frame, bg="#3d155f")
        button_frame.pack(fill="x", padx=15, pady=10)
        
        algorithms = [
            ("FCFS", "#8b5cf6", self.run_fcfs),
            ("SJF", "#7c3aed", self.run_sjf),
            ("Priority", "#6d28d9", self.run_priority),
            ("Round Robin", "#5b21b6", self.run_rr),
            ("Compare All", "#a855f7", self.compare_all),
            ("Clear", "#d4d4d8", self.clear_output)
        ]
        
        for text, color, command in algorithms:
            btn = tk.Button(button_frame,
                           text=text,
                           command=command,
                           bg=color,
                           fg="white",
                           font=("Segoe UI", 10, "bold"),
                           width=12,
                           height=1,
                           activebackground=f"#{min(255, int(color[1:3], 16) + 40):02x}{min(255, int(color[3:5], 16) + 40):02x}{min(255, int(color[5:7], 16) + 40):02x}",
                           activeforeground="white",
                           relief=tk.RAISED,
                           bd=2)
            btn.pack(side="left", padx=5)
        
       
        list_frame = tk.Frame(self.root, bg="#4c1d95", relief=tk.SUNKEN, borderwidth=1)
        list_frame.pack(fill="x", padx=20, pady=5)
        
        tk.Label(list_frame,
                text="Loaded Processes:",
                font=("Segoe UI", 10, "bold"),
                bg="#4c1d95",
                fg="white").pack(anchor="w", padx=10, pady=5)
        
        self.process_list_text = scrolledtext.ScrolledText(list_frame,
                                                          height=4,
                                                          font=("Consolas", 9),
                                                          bg="#f5f3ff",
                                                          fg="#2b0f3f")
        self.process_list_text.pack(fill="x", padx=10, pady=5)
        
        output_frame = tk.Frame(self.root, bg="#2b0f3f")
        output_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tk.Label(output_frame,
                text="Simulation Output:",
                font=("Segoe UI", 10, "bold"),
                bg="#2b0f3f",
                fg="#e0b3ff").pack(anchor="w", padx=5, pady=2)
        
        self.output_text = scrolledtext.ScrolledText(output_frame,
                                                    wrap=tk.WORD,
                                                    font=("Consolas", 10),
                                                    bg="#f5f3ff",
                                                    fg="#2b0f3f",
                                                    width=100,
                                                    height=20)
        self.output_text.pack(fill="both", expand=True, padx=5, pady=5)
        
        
        self.status_bar = tk.Label(self.root,
                                  text="Ready - Load an input file to start simulation",
                                  bd=1,
                                  relief=tk.SUNKEN,
                                  anchor=tk.W,
                                  bg="#3d155f",
                                  fg="white",
                                  font=("Segoe UI", 9))
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def browse_file(self):
        filename = filedialog.askopenfilename(
            title="Select Input File",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if filename:
            self.file_entry.delete(0, tk.END)
            self.file_entry.insert(0, filename)
            self.load_processes(filename)
    
    def load_processes(self, filename):
        try:
            self.processes = read_processes(filename)
            self.process_list_text.delete(1.0, tk.END)
            
            
            self.process_list_text.insert(tk.END, "PID\tArrival\tBurst\tPriority\n")
            self.process_list_text.insert(tk.END, "-"*40 + "\n")
            for p in self.processes:
                self.process_list_text.insert(tk.END, 
                    f"{p.pid}\t{p.arrival}\t{p.burst}\t{p.priority}\n")
            
            self.status_bar.config(text=f"✓ Loaded {len(self.processes)} processes from {filename}", fg="#a7f3d0")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load processes:\n{str(e)}")
            self.status_bar.config(text=f"✗ Error loading file: {str(e)}", fg="#fca5a5")
    
    def run_algorithm(self, algorithm_func, algorithm_name):
        if not self.processes:
            messagebox.showwarning("No Processes", "Please load a process file first.")
            self.status_bar.config(text="✗ No processes loaded", fg="#fca5a5")
            return
        
        try:
            time_quantum = int(self.quantum_entry.get())
            if time_quantum <= 0:
                raise ValueError("Time quantum must be positive")
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid positive integer for time quantum.")
            self.status_bar.config(text="✗ Invalid time quantum", fg="#fca5a5")
            return
        
        try:
            if algorithm_name == "Round Robin":
                output, procs, metrics, gantt = algorithm_func(self.processes, time_quantum)
            else:
                output, procs, metrics, gantt = algorithm_func(self.processes)
            
            self.display_output(output)
            self.current_results = (procs, metrics, gantt)
            self.status_bar.config(text=f"✓ {algorithm_name} simulation completed successfully", fg="#a7f3d0")
            
        except Exception as e:
            messagebox.showerror("Simulation Error", f"An error occurred:\n{str(e)}")
            self.status_bar.config(text=f"✗ {algorithm_name} simulation failed", fg="#fca5a5")
    
    def run_fcfs(self):
        self.run_algorithm(fcfs, "FCFS")
    
    def run_sjf(self):
        self.run_algorithm(sjf, "SJF")
    
    def run_priority(self):
        self.run_algorithm(priority_scheduling, "Priority Scheduling")
    
    def run_rr(self):
        self.run_algorithm(round_robin, "Round Robin")
    
    def compare_all(self):
        if not self.processes:
            messagebox.showwarning("No Processes", "Please load a process file first.")
            self.status_bar.config(text="✗ No processes loaded", fg="#fca5a5")
            return
        
        try:
            time_quantum = int(self.quantum_entry.get())
            if time_quantum <= 0:
                raise ValueError("Time quantum must be positive")
        except ValueError:
            messagebox.showerror("Invalid Input", "Please enter a valid positive integer for time quantum.")
            self.status_bar.config(text="✗ Invalid time quantum", fg="#fca5a5")
            return
        
        try:
            comparison, results = compare_algorithms(self.processes, time_quantum)
            
            # Clear and display comparison
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, comparison)
            
            # Also show individual results
            for algo_name, (output, procs, metrics, gantt) in results.items():
                self.output_text.insert(tk.END, "\n" + output)
            
            self.status_bar.config(text="✓ All algorithms compared successfully", fg="#a7f3d0")
            
        except Exception as e:
            messagebox.showerror("Comparison Error", f"An error occurred:\n{str(e)}")
            self.status_bar.config(text="✗ Comparison failed", fg="#fca5a5")
    
    def display_output(self, text):
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(1.0, text)
    
    def clear_output(self):
        self.output_text.delete(1.0, tk.END)
        self.process_list_text.delete(1.0, tk.END)
        self.status_bar.config(text="Ready - Load an input file to start simulation", fg="white")



# COMMAND LINE INTERFACE

def run_cli_mode(input_file, time_quantum=3):
    """Run simulator in command line mode"""
    try:
        print(f"\n{'='*80}")
        print("PROCESS SCHEDULING SIMULATOR")
        print(f"{'='*80}")
        
        # Read processe ss
        processes = read_processes(input_file)
        print(f"\nLoaded {len(processes)} processes from '{input_file}':")
        print("PID\tArrival\tBurst\tPriority")
        print("-"*40)
        for p in processes:
            print(f"{p.pid}\t{p.arrival}\t{p.burst}\t{p.priority}")
        
        # Run all algortihms
        comparison, results = compare_algorithms(processes, time_quantum)
        
        print("\n" + comparison)
        
        # Show individual results
        for algo_name, (output, procs, metrics, gantt) in results.items():
            print(output)
        
        # Generate summary report
        generate_report(results, processes, input_file, time_quantum)
        
    except Exception as e:
        print(f"\nError: {str(e)}")
        sys.exit(1)


def generate_report(results, processes, input_file, time_quantum):
    """Generate a summary report for the assignment"""
    print(f"\n{'='*80}")
    print("SUMMARY REPORT")
    print(f"{'='*80}")
    
    print("\n1. ALGORITHM PERFORMANCE ANALYSIS:")
    print("-"*50)
    
    best_turnaround = min(results.items(), key=lambda x: x[1][2]['avg_turnaround'])
    best_waiting = min(results.items(), key=lambda x: x[1][2]['avg_waiting'])
    best_utilization = max(results.items(), key=lambda x: x[1][2]['cpu_utilization'])
    
    print(f"Best for Turnaround Time: {best_turnaround[0]} ({best_turnaround[1][2]['avg_turnaround']:.2f})")
    print(f"Best for Waiting Time: {best_waiting[0]} ({best_waiting[1][2]['avg_waiting']:.2f})")
    print(f"Best for CPU Utilization: {best_utilization[0]} ({best_utilization[1][2]['cpu_utilization']:.1f}%)")
    
    print("\n2. STARVATION ANALYSIS:")
    print("-"*50)
    print("Starvation possible in:")
    print("  • SJF: Long jobs may wait indefinitely if shorter jobs keep arriving")
    print("  • Priority: Low-priority processes may starve")
    print("Starvation NOT possible in:")
    print("  • FCFS: Every process gets its turn")
    print("  • Round Robin: Time slicing ensures fairness")
    
    print("\n3. SAMPLE STARVATION INPUT (starvation.txt):")
    print("-"*50)
    print("P1, 0, 5, 1    # High priority")
    print("P2, 0, 5, 1    # High priority")  
    print("P3, 0, 20, 5   # Low priority - may starve!")
    print("P4, 10, 5, 1   # More high priority processes")
    
    print("\n4. I/O BURST IMPACT:")
    print("-"*50)
    print("With I/O bursts:")
    print("  • SJF: Performance degrades")
    print("  • RR: Remains fair and responsive")
    print("  • Real systems: Often use RR or MLFQ")
    
    print(f"\nReport generated for: {input_file}")
    print(f"Time Quantum: {time_quantum}")



def main():
    parser = argparse.ArgumentParser(description="Process Scheduling Simulator")
    parser.add_argument("input_file", nargs="?", help="Input file containing processes")
    parser.add_argument("-tq", "--time_quantum", type=int, default=3, 
                       help="Time quantum for Round Robin (default: 3)")
    parser.add_argument("--gui", action="store_true", help="Launch GUI mode")
    
    args = parser.parse_args()
    
    if args.gui or not args.input_file:
        # Launch GUI
        root = tk.Tk()
        app = SchedulingSimulatorGUI(root)
        
        # Center the window
        root.update_idletasks()
        width = root.winfo_width()
        height = root.winfo_height()
        x = (root.winfo_screenwidth() // 2) - (width // 2)
        y = (root.winfo_screenheight() // 2) - (height // 2)
        root.geometry(f'{width}x{height}+{x}+{y}')
        
        root.mainloop()
    else:
        
        run_cli_mode(args.input_file, args.time_quantum)



# ENTRY POINT

if __name__ == "__main__":
    # Create sample input files if they don't exist
    try:
        with open("processes.txt", "w") as f:
            f.write("# Sample input file\n")
            f.write("# Format: Process_ID, Arrival_Time, Burst_Time, Priority\n")
            f.write("P1, 0, 8, 3\n")
            f.write("P2, 1, 4, 1\n")
            f.write("P3, 2, 9, 4\n")
            f.write("P4, 3, 5, 2\n")
        
        with open("starvation.txt", "w") as f:
            f.write("# Starvation demonstration\n")
            f.write("P1, 0, 5, 1\n")
            f.write("P2, 0, 5, 1\n")
            f.write("P3, 0, 20, 5\n")
            f.write("P4, 10, 5, 1\n")
    except:
        pass
    
    if len(sys.argv) > 1 and sys.argv[1] in ["--help", "-h", "help"]:
        print("""
Process Scheduling Simulator
============================

USAGE:
    GUI Mode:     python scheduler.py
                  python scheduler.py --gui
    
    CLI Mode:     python scheduler.py input.txt
                  python scheduler.py input.txt -tq 4

EXAMPLES:
    python scheduler.py processes.txt
    python scheduler.py processes.txt -tq 3
    python scheduler.py --gui

INPUT FILE FORMAT:
    Process_ID, Arrival_Time, Burst_Time, Priority
    Example (processes.txt):
    P1, 0, 8, 3
    P2, 1, 4, 1
    P3, 2, 9, 4
    P4, 3, 5, 2

ALGORITHMS:
    • FCFS (First-Come, First-Served) - Non-preemptive
    • SJF (Shortest Job First) - Non-preemptive
    • Priority Scheduling - Non-preemptive
    • Round Robin - Preemptive

NOTES:
    • Priority: Lower number = Higher priority
    • Time Quantum: Required for Round Robin algorithm
    """)
        sys.exit(0)
    
    main() 