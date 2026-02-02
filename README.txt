================================================================================
CS 305 – PROCESS SCHEDULING SIMULATOR
================================================================================

OVERVIEW
--------
This project implements a CPU Process Scheduling Simulator for the
Operating Systems course. It compares four scheduling algorithms
using both Command Line (CLI) and Graphical User Interface (GUI).

ALGORITHMS
----------
1. FCFS (First-Come, First-Served) – Non-preemptive
2. SJF (Shortest Job First) – Non-preemptive
3. Priority Scheduling – Non-preemptive
4. Round Robin – Preemptive (Time Quantum)

REQUIREMENTS
------------
• Python 3.6+
• Tkinter (included with Python)

USAGE
-----
GUI Mode:
    python scheduler_gui.py

CLI Mode:
    python scheduler.py processes.txt
    python scheduler.py processes.txt 4
    python scheduler.py processes.txt -tq 4
    python scheduler.py starvation.txt

INPUT FILE FORMAT
-----------------
ProcessID, ArrivalTime, BurstTime, Priority

Example:
P1, 0, 8, 3
P2, 1, 4, 1
P3, 2, 9, 4
P4, 3, 5, 2

NOTES
-----
• Lower priority number means higher priority
• Default time quantum = 3
• Tie-breaking is done using FCFS
• Context switch overhead is ignored
• Lines starting with # are ignored

STARVATION
----------
Starvation may occur in:
• SJF
• Priority Scheduling

Starvation is avoided in:
• FCFS
• Round Robin

FILES
-----
scheduler.py        – CLI scheduler
scheduler_gui.py    – GUI application
processes.txt       – Sample input
starvation.txt      – Starvation example
README.txt          – Documentation

ASSIGNMENT COMPLIANCE
--------------------
✓ All required algorithms implemented
✓ Gantt charts generated
✓ Waiting & turnaround times calculated
✓ CPU utilization calculated
✓ Starvation demonstrated
✓ CLI + GUI supported

================================================================================
