import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
from datetime import datetime
import heapq

class PCB:
    def __init__(self, pid, name, priority, state="Ready", memory=0, cpu_burst=0):
        self.pid = pid
        self.name = name
        self.priority = priority
        self.state = state
        self.memory = memory
        self.cpu_burst = cpu_burst
        self.remaining_burst = cpu_burst  # Track remaining burst time for SJF
        self.arrival_time = time.time()
        self.program_counter = 0
        self.cpu_registers = {"AX": 0, "BX": 0, "CX": 0, "DX": 0}
        self.io_info = {"files": [], "devices": []}
        self.state_history = [("Created", time.time())]
    
    def to_dict(self):
        return {
            "PID": self.pid,
            "Name": self.name,
            "Priority": self.priority,
            "State": self.state,
            "Memory": self.memory,
            "CPU Burst": self.cpu_burst,
            "Remaining Burst": self.remaining_burst,
            "Arrival Time": round(self.arrival_time, 2),
            "Program Counter": self.program_counter
        }
    
    def change_state(self, new_state):
        self.state = new_state
        self.state_history.append((new_state, time.time()))

class PCBSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("OS Process Control Block (PCB) Simulator - SJF Scheduling")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f0f0")
        
        # Process storage
        self.processes = []
        self.next_pid = 1
        self.current_running_pid = None
        
        # SJF scheduling queue (min-heap based on remaining burst time)
        self.ready_queue = []
        
        # State colors
        self.state_colors = {
            "Ready": "#4CAF50",      # Green
            "Running": "#2196F3",     # Blue
            "Suspended": "#FF9800",   # Orange
            "Terminated": "#F44336"   # Red
        }
        
        # Create GUI
        self.create_widgets()
        
        # Start process scheduler simulation
        self.simulate_scheduler()
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, text="OS Process Control Block (PCB) Simulator - SJF Scheduling", 
                              font=("Arial", 16, "bold"), bg="#f0f0f0", fg="#333333")
        title_label.pack(pady=10)
        
        # Create main frame
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left frame - Process creation and controls
        left_frame = tk.Frame(main_frame, bg="#e8e8e8", relief=tk.RAISED, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # Center frame - Process display and visualization
        center_frame = tk.Frame(main_frame, bg="#f0f0f0")
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Right frame - State legend and details
        right_frame = tk.Frame(main_frame, bg="#e8e8e8", relief=tk.RAISED, bd=2, width=250)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 0))
        right_frame.pack_propagate(False)
        
        # === LEFT FRAME - Controls ===
        # Process creation form
        form_frame = tk.Frame(left_frame, bg="#e8e8e8")
        form_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(form_frame, text="Create New Process", font=("Arial", 12, "bold"), 
                bg="#e8e8e0").pack(anchor=tk.W, pady=(0, 10))
        
        # Process name
        name_frame = tk.Frame(form_frame, bg="#e8e8e8")
        name_frame.pack(fill=tk.X, pady=5)
        tk.Label(name_frame, text="Process Name:", bg="#e8e8e8").pack(side=tk.LEFT)
        self.name_entry = tk.Entry(name_frame)
        self.name_entry.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        self.name_entry.insert(0, f"Process_{self.next_pid}")
        
        # Priority
        priority_frame = tk.Frame(form_frame, bg="#e8e8e8")
        priority_frame.pack(fill=tk.X, pady=5)
        tk.Label(priority_frame, text="Priority (1-10):", bg="#e8e8e8").pack(side=tk.LEFT)
        self.priority_var = tk.IntVar(value=5)
        tk.Scale(priority_frame, from_=1, to=10, orient=tk.HORIZONTAL, 
                variable=self.priority_var, bg="#e8e8e8").pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Memory
        memory_frame = tk.Frame(form_frame, bg="#e8e8e8")
        memory_frame.pack(fill=tk.X, pady=5)
        tk.Label(memory_frame, text="Memory (KB):", bg="#e8e8e8").pack(side=tk.LEFT)
        self.memory_var = tk.IntVar(value=1024)
        tk.Scale(memory_frame, from_=64, to=4096, orient=tk.HORIZONTAL, 
                variable=self.memory_var, bg="#e8e8e8").pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # CPU burst
        burst_frame = tk.Frame(form_frame, bg="#e8e8e8")
        burst_frame.pack(fill=tk.X, pady=5)
        tk.Label(burst_frame, text="CPU Burst:", bg="#e8e8e8").pack(side=tk.LEFT)
        self.burst_var = tk.IntVar(value=5)
        tk.Scale(burst_frame, from_=1, to=20, orient=tk.HORIZONTAL, 
                variable=self.burst_var, bg="#e8e8e8").pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        # Buttons
        button_frame = tk.Frame(form_frame, bg="#e8e8e8")
        button_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(button_frame, text="Create Process", command=self.create_process,
                 bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), height=2).pack(fill=tk.X, pady=2)
        
        tk.Button(button_frame, text="Terminate Selected", command=self.terminate_process,
                 bg="#f44336", fg="white", font=("Arial", 10, "bold")).pack(fill=tk.X, pady=2)
        
        tk.Button(button_frame, text="Suspend Selected", command=self.suspend_process,
                 bg="#FF9800", fg="white", font=("Arial", 10, "bold")).pack(fill=tk.X, pady=2)
        
        tk.Button(button_frame, text="Resume Selected", command=self.resume_process,
                 bg="#2196F3", fg="white", font=("Arial", 10, "bold")).pack(fill=tk.X, pady=2)
        
        # Auto process generation
        auto_frame = tk.Frame(form_frame, bg="#e8e8e8")
        auto_frame.pack(fill=tk.X, pady=10)
        
        self.auto_gen_var = tk.BooleanVar()
        tk.Checkbutton(auto_frame, text="Auto-generate processes", 
                      variable=self.auto_gen_var, bg="#e8e8e8").pack(anchor=tk.W)
        
        # Scheduling info
        scheduler_frame = tk.Frame(left_frame, bg="#e8e8e8", relief=tk.RAISED, bd=1)
        scheduler_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(scheduler_frame, text="SJF Scheduling Info", font=("Arial", 12, "bold"), 
                bg="#e8e8e8").pack(anchor=tk.W, pady=(0, 10))
        
        scheduler_info = """SJF (Shortest Job First):
• Selects process with shortest remaining burst
• Non-preemptive scheduling
• Processes move Ready ↔ Running
• Auto-suspended for I/O operations"""
        
        scheduler_text = tk.Text(scheduler_frame, height=6, width=30, font=("Courier", 9), bg="#ffffff")
        scheduler_text.pack(fill=tk.BOTH, expand=True)
        scheduler_text.insert(1.0, scheduler_info)
        scheduler_text.config(state=tk.DISABLED)
        
        # Process statistics
        stats_frame = tk.Frame(left_frame, bg="#e8e8e8", relief=tk.RAISED, bd=1)
        stats_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(stats_frame, text="System Statistics", font=("Arial", 12, "bold"), 
                bg="#e8e8e8").pack(anchor=tk.W, pady=(0, 10))
        
        self.stats_text = tk.Text(stats_frame, height=8, width=30, font=("Courier", 10), bg="#ffffff")
        self.stats_text.pack(fill=tk.BOTH, expand=True)
        
        # === CENTER FRAME - Visualization ===
        # State visualization frame
        viz_frame = tk.Frame(center_frame, bg="#f0f0f0", relief=tk.RAISED, bd=1, height=200)
        viz_frame.pack(fill=tk.X, pady=(0, 10))
        viz_frame.pack_propagate(False)
        
        tk.Label(viz_frame, text="Process State Visualization", font=("Arial", 12, "bold"), 
                bg="#f0f0f0").pack(anchor=tk.W, pady=5)
        
        # Create state containers
        self.state_containers = {}
        states_container = tk.Frame(viz_frame, bg="#f0f0f0")
        states_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        for i, state in enumerate(["Ready", "Running", "Suspended", "Terminated"]):
            state_frame = tk.Frame(states_container, bg=self.state_colors[state], relief=tk.RAISED, bd=2, width=150)
            state_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
            state_frame.pack_propagate(False)
            
            # State label
            tk.Label(state_frame, text=state, font=("Arial", 10, "bold"), 
                    bg=self.state_colors[state], fg="white").pack(pady=5)
            
            # Container for processes in this state
            process_container = tk.Frame(state_frame, bg="#ffffff")
            process_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            
            self.state_containers[state] = process_container
        
        # Process table
        table_frame = tk.Frame(center_frame, bg="#f0f0f0")
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(table_frame, text="Process Table", font=("Arial", 12, "bold"), 
                bg="#f0f0f0").pack(anchor=tk.W, pady=(0, 5))
        
        # Create treeview for process table
        columns = ("PID", "Name", "Priority", "State", "Memory", "CPU Burst", "Remaining", "Arrival Time")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        
        # Define headings
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=90)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # PCB details frame
        details_frame = tk.Frame(center_frame, bg="#f0f0f0")
        details_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        tk.Label(details_frame, text="PCB Details", font=("Arial", 12, "bold"), 
                bg="#f0f0f0").pack(anchor=tk.W, pady=(0, 5))
        
        # Create text widget for PCB details
        self.details_text = tk.Text(details_frame, height=8, font=("Courier", 10), bg="#ffffff")
        self.details_text.pack(fill=tk.BOTH, expand=True)
        
        # === RIGHT FRAME - Legend and Info ===
        # State legend
        legend_frame = tk.Frame(right_frame, bg="#e8e8e8")
        legend_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(legend_frame, text="State Legend", font=("Arial", 12, "bold"), 
                bg="#e8e8e8").pack(anchor=tk.W, pady=(0, 10))
        
        for state, color in self.state_colors.items():
            state_legend = tk.Frame(legend_frame, bg="#e8e8e8")
            state_legend.pack(fill=tk.X, pady=2)
            
            color_box = tk.Frame(state_legend, bg=color, width=20, height=20)
            color_box.pack(side=tk.LEFT, padx=(0, 5))
            color_box.pack_propagate(False)
            
            tk.Label(state_legend, text=state, bg="#e8e8e8", font=("Arial", 10)).pack(side=tk.LEFT)
        
        # State explanations
        explanation_frame = tk.Frame(right_frame, bg="#e8e8e8")
        explanation_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(explanation_frame, text="State Explanations", font=("Arial", 12, "bold"), 
                bg="#e8e8e8").pack(anchor=tk.W, pady=(0, 10))
        
        explanations = {
            "Ready": "Process is waiting for CPU time",
            "Running": "Process is currently executing",
            "Suspended": "Process paused for I/O or resources",
            "Terminated": "Process has finished execution"
        }
        
        for state, explanation in explanations.items():
            exp_frame = tk.Frame(explanation_frame, bg="#e8e8e8")
            exp_frame.pack(fill=tk.X, pady=3)
            
            tk.Label(exp_frame, text=f"{state}:", font=("Arial", 9, "bold"), 
                    bg="#e8e8e8", fg=self.state_colors[state]).pack(anchor=tk.W)
            tk.Label(exp_frame, text=explanation, font=("Arial", 8), 
                    bg="#e8e8e8", wraplength=200).pack(anchor=tk.W)
        
        # Current running process
        running_frame = tk.Frame(right_frame, bg="#e8e8e8")
        running_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(running_frame, text="Currently Running", font=("Arial", 12, "bold"), 
                bg="#e8e8e8").pack(anchor=tk.W, pady=(0, 10))
        
        self.running_label = tk.Label(running_frame, text="None", font=("Arial", 10, "bold"), 
                                     bg="#2196F3", fg="white", relief=tk.RAISED, bd=1, width=20, height=3)
        self.running_label.pack(fill=tk.X, pady=5)
        
        # Ready queue display
        queue_frame = tk.Frame(right_frame, bg="#e8e8e8")
        queue_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(queue_frame, text="SJF Ready Queue", font=("Arial", 12, "bold"), 
                bg="#e8e8e8").pack(anchor=tk.W, pady=(0, 10))
        
        self.queue_label = tk.Label(queue_frame, text="Empty", font=("Arial", 9), 
                                   bg="#ffffff", relief=tk.SUNKEN, bd=1, width=20, height=4, justify=tk.LEFT)
        self.queue_label.pack(fill=tk.X, pady=5)
        
        # Bind selection event
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
    
    def create_process(self):
        name = self.name_entry.get()
        if not name:
            messagebox.showerror("Error", "Process name cannot be empty!")
            return
        
        pid = self.next_pid
        self.next_pid += 1
        
        process = PCB(
            pid=pid,
            name=name,
            priority=self.priority_var.get(),
            memory=self.memory_var.get(),
            cpu_burst=self.burst_var.get()
        )
        
        self.processes.append(process)
        # Add to SJF ready queue (min-heap based on remaining burst time)
        heapq.heappush(self.ready_queue, (process.remaining_burst, process.pid, process))
        
        self.update_process_table()
        self.update_visualization()
        self.update_queue_display()
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, f"Process_{self.next_pid}")
    
    def terminate_process(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No process selected!")
            return
        
        item = selected[0]
        pid = int(self.tree.item(item, "values")[0])
        
        for process in self.processes:
            if process.pid == pid:
                process.change_state("Terminated")
                if self.current_running_pid == pid:
                    self.current_running_pid = None
                # Remove from ready queue if present
                self.ready_queue = [(burst, p_pid, p) for burst, p_pid, p in self.ready_queue if p_pid != pid]
                heapq.heapify(self.ready_queue)
                break
        
        self.update_process_table()
        self.update_visualization()
        self.update_queue_display()
        self.details_text.delete(1.0, tk.END)
    
    def suspend_process(self):
        self.change_process_state("Suspended")
    
    def resume_process(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No process selected!")
            return
        
        item = selected[0]
        pid = int(self.tree.item(item, "values")[0])
        
        for process in self.processes:
            if process.pid == pid and process.state == "Suspended":
                process.change_state("Ready")
                # Add back to ready queue
                heapq.heappush(self.ready_queue, (process.remaining_burst, process.pid, process))
                break
        
        self.update_process_table()
        self.update_visualization()
        self.update_queue_display()
        self.on_tree_select(None)
    
    def change_process_state(self, new_state):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "No process selected!")
            return
        
        item = selected[0]
        pid = int(self.tree.item(item, "values")[0])
        
        for process in self.processes:
            if process.pid == pid:
                old_state = process.state
                process.change_state(new_state)
                
                if new_state == "Suspended":
                    # Remove from ready queue if suspended
                    self.ready_queue = [(burst, p_pid, p) for burst, p_pid, p in self.ready_queue if p_pid != pid]
                    heapq.heapify(self.ready_queue)
                    if self.current_running_pid == pid:
                        self.current_running_pid = None
                elif new_state == "Ready" and old_state == "Suspended":
                    # Add back to ready queue when resuming
                    heapq.heappush(self.ready_queue, (process.remaining_burst, process.pid, process))
                
                if new_state != "Running" and self.current_running_pid == pid:
                    self.current_running_pid = None
                break
        
        self.update_process_table()
        self.update_visualization()
        self.update_queue_display()
        self.on_tree_select(None)
    
    def update_process_table(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add processes to table
        for process in self.processes:
            self.tree.insert("", tk.END, values=(
                process.pid,
                process.name,
                process.priority,
                process.state,
                f"{process.memory} KB",
                process.cpu_burst,
                process.remaining_burst,
                round(process.arrival_time, 2)
            ))
        
        self.update_statistics()
    
    def update_visualization(self):
        # Clear all state containers
        for container in self.state_containers.values():
            for widget in container.winfo_children():
                widget.destroy()
        
        # Add processes to their respective state containers
        for process in self.processes:
            if process.state in self.state_containers:
                container = self.state_containers[process.state]
                
                process_frame = tk.Frame(container, bg=self.state_colors[process.state], 
                                       relief=tk.RAISED, bd=1, height=30)
                process_frame.pack(fill=tk.X, padx=2, pady=1)
                process_frame.pack_propagate(False)
                
                label_text = f"PID: {process.pid}\n{process.name}\nBurst: {process.remaining_burst}"
                tk.Label(process_frame, text=label_text, bg=self.state_colors[process.state], 
                        fg="white", font=("Arial", 7), justify=tk.LEFT).pack(anchor=tk.W, padx=2, pady=1)
        
        # Update running process display
        if self.current_running_pid:
            running_process = next((p for p in self.processes if p.pid == self.current_running_pid), None)
            if running_process:
                self.running_label.config(text=f"PID: {running_process.pid}\n{running_process.name}\nRemaining: {running_process.remaining_burst}")
            else:
                self.running_label.config(text="None")
                self.current_running_pid = None
        else:
            self.running_label.config(text="None")
    
    def update_queue_display(self):
        if self.ready_queue:
            queue_info = "SJF Ready Queue:\n"
            # Show top 5 processes in queue
            temp_queue = self.ready_queue.copy()
            for i in range(min(5, len(temp_queue))):
                burst, pid, process = heapq.heappop(temp_queue)
                queue_info += f"PID {pid}: {burst} units\n"
            self.queue_label.config(text=queue_info)
        else:
            self.queue_label.config(text="Ready Queue:\nEmpty")
    
    def update_statistics(self):
        total_processes = len(self.processes)
        ready_processes = len([p for p in self.processes if p.state == "Ready"])
        running_processes = len([p for p in self.processes if p.state == "Running"])
        suspended_processes = len([p for p in self.processes if p.state == "Suspended"])
        terminated_processes = len([p for p in self.processes if p.state == "Terminated"])
        
        total_memory = sum(p.memory for p in self.processes)
        avg_priority = sum(p.priority for p in self.processes) / total_processes if total_processes > 0 else 0
        
        # SJF specific stats
        avg_remaining_burst = sum(p.remaining_burst for p in self.processes if p.state != "Terminated") 
        avg_remaining_burst = avg_remaining_burst / (total_processes - terminated_processes) if (total_processes - terminated_processes) > 0 else 0
        
        stats = f"""Total Processes: {total_processes}
Ready: {ready_processes}
Running: {running_processes}
Suspended: {suspended_processes}
Terminated: {terminated_processes}
Total Memory: {total_memory} KB
Avg Priority: {avg_priority:.2f}
Avg Remaining Burst: {avg_remaining_burst:.2f}"""

        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(1.0, stats)
    
    def on_tree_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        
        item = selected[0]
        pid = int(self.tree.item(item, "values")[0])
        
        for process in self.processes:
            if process.pid == pid:
                self.display_pcb_details(process)
                break
    
    def display_pcb_details(self, process):
        state_history = "\n".join([f"{state[0]} at {datetime.fromtimestamp(state[1]).strftime('%H:%M:%S')}" 
                                 for state in process.state_history[-5:]])  # Show last 5 states
        
        details = f"""Process ID: {process.pid}
Process Name: {process.name}
Priority: {process.priority}
State: {process.state}
Memory: {process.memory} KB
CPU Burst: {process.cpu_burst}
Remaining Burst: {process.remaining_burst}
Arrival Time: {datetime.fromtimestamp(process.arrival_time).strftime('%H:%M:%S')}
Program Counter: {process.program_counter}

Recent State History:
{state_history}

CPU Registers:
  AX: {process.cpu_registers['AX']}
  BX: {process.cpu_registers['BX']}
  CX: {process.cpu_registers['CX']}
  DX: {process.cpu_registers['DX']}
  
I/O Information:
  Files: {', '.join(process.io_info['files'])}
  Devices: {', '.join(process.io_info['devices'])}"""
        
        self.details_text.delete(1.0, tk.END)
        self.details_text.insert(1.0, details)
    
    def simulate_scheduler(self):
        # SJF (Shortest Job First) Scheduler Simulation
        if self.processes:
            # Check if current running process should continue or complete
            if self.current_running_pid:
                running_process = next((p for p in self.processes if p.pid == self.current_running_pid), None)
                if running_process:
                    # Process completed
                    if running_process.remaining_burst <= 0:
                        running_process.change_state("Terminated")
                        self.current_running_pid = None
                        messagebox.showinfo("Process Completed", 
                                          f"Process {running_process.name} (PID: {running_process.pid}) has completed execution!")
                    # Process suspended for I/O (randomly)
                    elif random.random() < 0.15:  # 15% chance of I/O suspension
                        running_process.change_state("Suspended")
                        self.current_running_pid = None
                        # Don't add back to ready queue - will be added when resumed
                    # Continue execution
                    else:
                        running_process.program_counter += 1
                        running_process.remaining_burst -= 1
                        
                        # Update CPU registers randomly
                        for reg in running_process.cpu_registers:
                            running_process.cpu_registers[reg] = random.randint(0, 100)
                        
                        # Randomly add I/O operations
                        if random.random() < 0.1:
                            if random.random() < 0.5:
                                if f"file_{random.randint(1, 10)}" not in running_process.io_info["files"]:
                                    running_process.io_info["files"].append(f"file_{random.randint(1, 10)}")
                            else:
                                if f"device_{random.randint(1, 5)}" not in running_process.io_info["devices"]:
                                    running_process.io_info["devices"].append(f"device_{random.randint(1, 5)}")
            
            # Select new process to run using SJF
            if not self.current_running_pid and self.ready_queue:
                # Get process with shortest remaining burst time
                remaining_burst, pid, process = heapq.heappop(self.ready_queue)
                
                # Verify process is still ready and not terminated/suspended
                if process.state == "Ready" and process.remaining_burst > 0:
                    process.change_state("Running")
                    self.current_running_pid = process.pid
                else:
                    # If process is not ready, put it back and try next
                    if process.state == "Ready":
                        heapq.heappush(self.ready_queue, (process.remaining_burst, process.pid, process))
            
            self.update_process_table()
            self.update_visualization()
            self.update_queue_display()
            
            # Auto-generate processes if enabled
            if self.auto_gen_var.get() and random.random() < 0.1 and len(self.processes) < 15:
                self.auto_generate_process()
        
        # Schedule next simulation step
        self.root.after(2000, self.simulate_scheduler)
    
    def auto_generate_process(self):
        process = PCB(
            pid=self.next_pid,
            name=f"AutoProcess_{self.next_pid}",
            priority=random.randint(1, 10),
            memory=random.choice([64, 128, 256, 512, 1024]),
            cpu_burst=random.randint(1, 15)
        )
        
        self.next_pid += 1
        self.processes.append(process)
        heapq.heappush(self.ready_queue, (process.remaining_burst, process.pid, process))
        self.update_process_table()
        self.update_visualization()
        self.update_queue_display()

if __name__ == "__main__":
    root = tk.Tk()
    app = PCBSimulator(root)
    root.mainloop()