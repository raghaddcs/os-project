import copy

class Process:
    def __init__(self, pid, arrival_time, burst_time, priority=0):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.priority = priority
        self.remaining_time = burst_time
        self.completion_time = 0
        self.turnaround_time = 0
        self.waiting_time = 0
        self.response_time = -1  # -1 indicates not yet started

    def calculate_metrics(self):
        self.turnaround_time = self.completion_time - self.arrival_time
        self.waiting_time = self.turnaround_time - self.burst_time

    def __repr__(self):
        return f"P{self.pid}(AT:{self.arrival_time}, BT:{self.burst_time}, P:{self.priority}, CT:{self.completion_time}, TAT:{self.turnaround_time}, WT:{self.waiting_time}, RT:{self.response_time})"

def calculate_averages(processes):
    total_tat = sum(p.turnaround_time for p in processes)
    total_wt = sum(p.waiting_time for p in processes)
    total_rt = sum(p.response_time for p in processes)
    n = len(processes)
    return {
        "Avg TAT": total_tat / n,
        "Avg WT": total_wt / n,
        "Avg RT": total_rt / n
    }

def print_results(algorithm_name, processes, gantt_chart):
    print(f"\n--- {algorithm_name} Results ---")
    
    # Format Gantt Chart for better readability in console
    gantt_str = " | ".join(gantt_chart)
    print(f"Gantt Chart (Execution Order): {gantt_str}")
    
    print("{:<5} {:<5} {:<5} {:<5} {:<5} {:<5} {:<5} {:<5}".format(
        "PID", "AT", "BT", "P", "CT", "TAT", "WT", "RT"))
    for p in sorted(processes, key=lambda x: x.pid):
        print("{:<5} {:<5} {:<5} {:<5} {:<5} {:<5} {:<5} {:<5}".format(
            p.pid, p.arrival_time, p.burst_time, p.priority,
            p.completion_time, p.turnaround_time, p.waiting_time, p.response_time))

    averages = calculate_averages(processes)
    print(f"\nAverage Turnaround Time: {averages['Avg TAT']:.2f}")
    print(f"Average Waiting Time: {averages['Avg WT']:.2f}")
    print(f"Average Response Time: {averages['Avg RT']:.2f}")
    return averages

def fcfs_scheduling(processes):
    """First-Come, First-Served (FCFS) Scheduling (Non-preemptive)"""
    processes.sort(key=lambda x: x.arrival_time)
    current_time = 0
    gantt_chart = []
    
    for p in processes:
        if current_time < p.arrival_time:
            if current_time > 0:
                gantt_chart.append(f"Idle({p.arrival_time - current_time})")
            current_time = p.arrival_time
        
        p.response_time = current_time - p.arrival_time
        current_time += p.burst_time
        p.completion_time = current_time
        p.calculate_metrics()
        gantt_chart.append(f"P{p.pid}({p.burst_time})")
        
    return processes, gantt_chart

def sjf_scheduling(processes):
    """Shortest Job First (SJF) Scheduling (Non-preemptive)"""
    processes.sort(key=lambda x: x.arrival_time)
    n = len(processes)
    current_time = 0
    completed = 0
    gantt_chart = []
    is_completed = [False] * n
    
    while completed != n:
        min_burst = float('inf')
        best_process_index = -1
        
        for i in range(n):
            if processes[i].arrival_time <= current_time and not is_completed[i]:
                if processes[i].burst_time < min_burst:
                    min_burst = processes[i].burst_time
                    best_process_index = i
                elif processes[i].burst_time == min_burst and best_process_index != -1:
                    if processes[i].arrival_time < processes[best_process_index].arrival_time:
                        best_process_index = i

        if best_process_index != -1:
            p = processes[best_process_index]
            
            p.response_time = current_time - p.arrival_time
            current_time += p.burst_time
            p.completion_time = current_time
            p.calculate_metrics()
            is_completed[best_process_index] = True
            completed += 1
            gantt_chart.append(f"P{p.pid}({p.burst_time})")
        else:
            # CPU is idle, advance time to the arrival of the next process
            uncompleted_processes = [p for i, p in enumerate(processes) if not is_completed[i]]
            if uncompleted_processes:
                next_arrival_time = min(p.arrival_time for p in uncompleted_processes)
                if current_time < next_arrival_time:
                    gantt_chart.append(f"Idle({next_arrival_time - current_time})")
                    current_time = next_arrival_time
                else:
                    current_time += 1
            else:
                break
                
    return processes, gantt_chart

def priority_scheduling(processes):
    """Priority Scheduling (Non-preemptive) - Lower number means higher priority"""
    processes.sort(key=lambda x: x.arrival_time)
    n = len(processes)
    current_time = 0
    completed = 0
    gantt_chart = []
    is_completed = [False] * n
    
    while completed != n:
        min_priority = float('inf')
        best_process_index = -1
        
        for i in range(n):
            if processes[i].arrival_time <= current_time and not is_completed[i]:
                if processes[i].priority < min_priority:
                    min_priority = processes[i].priority
                    best_process_index = i
                elif processes[i].priority == min_priority and best_process_index != -1:
                    if processes[i].arrival_time < processes[best_process_index].arrival_time:
                        best_process_index = i

        if best_process_index != -1:
            p = processes[best_process_index]
            
            p.response_time = current_time - p.arrival_time
            current_time += p.burst_time
            p.completion_time = current_time
            p.calculate_metrics()
            is_completed[best_process_index] = True
            completed += 1
            gantt_chart.append(f"P{p.pid}({p.burst_time})")
        else:
            uncompleted_processes = [p for i, p in enumerate(processes) if not is_completed[i]]
            if uncompleted_processes:
                next_arrival_time = min(p.arrival_time for p in uncompleted_processes)
                if current_time < next_arrival_time:
                    gantt_chart.append(f"Idle({next_arrival_time - current_time})")
                    current_time = next_arrival_time
                else:
                    current_time += 1
            else:
                break
                
    return processes, gantt_chart

def round_robin_scheduling(processes, time_quantum):
    """Round Robin (RR) Scheduling (Preemptive)"""
    processes.sort(key=lambda x: x.arrival_time)
    rr_processes = copy.deepcopy(processes)
    
    current_time = 0
    queue = []
    gantt_chart = []
    n = len(rr_processes)
    completed_count = 0
    
    # Keep track of which processes have arrived but not yet completed
    arrived_but_not_completed = [True] * n
    
    # Initialize queue with the first arriving process
    if rr_processes:
        queue.append(rr_processes[0])
        arrived_but_not_completed[0] = False
    
    while completed_count < n:
        if not queue:
            # CPU is idle, advance time to the next arrival
            next_arrival_time = float('inf')
            next_process_index = -1
            
            for i in range(n):
                if arrived_but_not_completed[i] and rr_processes[i].arrival_time < next_arrival_time:
                    next_arrival_time = rr_processes[i].arrival_time
                    next_process_index = i
            
            if next_process_index != -1:
                if current_time < next_arrival_time:
                    gantt_chart.append(f"Idle({next_arrival_time - current_time})")
                    current_time = next_arrival_time
                    queue.append(rr_processes[next_process_index])
                    arrived_but_not_completed[next_process_index] = False
            else:
                break  # All processes handled

        p = queue.pop(0)
        
        if p.response_time == -1:
            p.response_time = current_time - p.arrival_time
        
        exec_time = min(time_quantum, p.remaining_time)
        current_time += exec_time
        p.remaining_time -= exec_time
        gantt_chart.append(f"P{p.pid}({exec_time})")
        
        # Check for new arrivals during this execution slice
        for i in range(n):
            if arrived_but_not_completed[i] and rr_processes[i].arrival_time <= current_time:
                queue.append(rr_processes[i])
                arrived_but_not_completed[i] = False
        
        if p.remaining_time == 0:
            p.completion_time = current_time
            p.calculate_metrics()
            completed_count += 1
            # Update the original process list with the calculated metrics
            original_p = next(op for op in processes if op.pid == p.pid)
            original_p.completion_time = p.completion_time
            original_p.turnaround_time = p.turnaround_time
            original_p.waiting_time = p.waiting_time
            original_p.response_time = p.response_time
        else:
            # Process preempted, add back to the end of the queue
            queue.append(p)
            
    return processes, gantt_chart

def get_process_input():
    """Prompts the user for process details."""
    process_data = []
    print("Enter the number of processes: ")
    num_processes = int(input())
    
    for i in range(num_processes):
        print(f"Enter Arrival Time, Burst Time, and Priority for Process P{i+1}: ")
        at, bt, priority = map(int, input().split())
        process_data.append((i + 1, at, bt, priority))
    
    return process_data

def get_time_quantum():
    """Prompts the user for time quantum."""
    print("Enter Time Quantum for Round Robin: ")
    return int(input())

def main():
    while True:
        print("\n" + "="*50)
        print("=== CPU Scheduling Algorithms ===")
        print("="*50)
        print("Choose an option:")
        print("1. Run all four scheduling algorithms")
        print("2. Run a specific algorithm")
        print("3. Exit")
        
        try:
            choice = int(input("Enter your choice (1, 2, or 3): "))
        except ValueError:
            print("Invalid input! Please enter a number.")
            continue
        
        if choice == 1:
            # Case 1: Run all four algorithms
            process_data = get_process_input()
            time_quantum = get_time_quantum()
            
            def create_processes(data):
                return [Process(pid, at, bt, p) for pid, at, bt, p in data]

            # 1. FCFS
            fcfs_procs, fcfs_gantt = fcfs_scheduling(create_processes(process_data))
            fcfs_averages = print_results("FCFS (First-Come, First-Served)", fcfs_procs, fcfs_gantt)

            # 2. SJF (Non-preemptive)
            sjf_procs, sjf_gantt = sjf_scheduling(create_processes(process_data))
            sjf_averages = print_results("SJF (Shortest Job First - Non-preemptive)", sjf_procs, sjf_gantt)

            # 3. Priority (Non-preemptive)
            priority_procs, priority_gantt = priority_scheduling(create_processes(process_data))
            priority_averages = print_results("Priority Scheduling (Non-preemptive)", priority_procs, priority_gantt)

            # 4. Round Robin
            rr_procs, rr_gantt = round_robin_scheduling(create_processes(process_data), time_quantum)
            rr_averages = print_results(f"Round Robin (Time Quantum = {time_quantum})", rr_procs, rr_gantt)

            # Summary Table
            summary = {
                "FCFS": fcfs_averages,
                "SJF": sjf_averages,
                "Priority": priority_averages,
                "Round Robin": rr_averages
            }
            
            print("\n--- Summary of Average Metrics ---")
            print("{:<15} {:<10} {:<10} {:<10}".format("Algorithm", "Avg TAT", "Avg WT", "Avg RT"))
            for algo, avg in summary.items():
                print("{:<15} {:<10.2f} {:<10.2f} {:<10.2f}".format(
                    algo, avg['Avg TAT'], avg['Avg WT'], avg['Avg RT']))
        
        elif choice == 2:
            while True:
                print("\n--- Specific Algorithm Selection ---")
                print("Choose a scheduling algorithm:")
                print("1. First-Come, First-Served (FCFS)")
                print("2. Shortest Job First (SJF)")
                print("3. Priority Scheduling")
                print("4. Round Robin (RR)")
                print("5. Back to Main Menu")
                
                try:
                    algo_choice = int(input("Enter your choice (1-5): "))
                except ValueError:
                    print("Invalid input! Please enter a number.")
                    continue
                
                if algo_choice == 5:
                    break
                
                if algo_choice not in [1, 2, 3, 4]:
                    print("Invalid algorithm choice! Please choose between 1-4.")
                    continue
                
                process_data = get_process_input()
                time_quantum = None
                
                if algo_choice == 4:  # Round Robin
                    time_quantum = get_time_quantum()
                
                def create_processes(data):
                    return [Process(pid, at, bt, p) for pid, at, bt, p in data]
                
                if algo_choice == 1:
                    processes, gantt_chart = fcfs_scheduling(create_processes(process_data))
                    print_results("FCFS (First-Come, First-Served)", processes, gantt_chart)
                elif algo_choice == 2:
                    processes, gantt_chart = sjf_scheduling(create_processes(process_data))
                    print_results("SJF (Shortest Job First - Non-preemptive)", processes, gantt_chart)
                elif algo_choice == 3:
                    processes, gantt_chart = priority_scheduling(create_processes(process_data))
                    print_results("Priority Scheduling (Non-preemptive)", processes, gantt_chart)
                elif algo_choice == 4:
                    processes, gantt_chart = round_robin_scheduling(create_processes(process_data), time_quantum)
                    print_results(f"Round Robin (Time Quantum = {time_quantum})", processes, gantt_chart)
                
                # After completing one algorithm, show options again
                print("\n" + "-"*40)
                print("What would you like to do next?")
                print("1. Run another specific algorithm")
                print("2. Back to Main Menu")
                
                try:
                    next_choice = int(input("Enter your choice (1 or 2): "))
                except ValueError:
                    print("Invalid input! Returning to algorithm menu.")
                    continue
                
                if next_choice == 2:
                    break
        
        elif choice == 3:
            print("Thank you for using CPU Scheduling Simulator. Goodbye!")
            break
        
        else:
            print("Invalid choice! Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()