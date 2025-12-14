import copy

# --- Helper Functions for List/Tuple Operations (Replacing numpy) ---

def list_subtract(list1, list2):
    """Subtracts two lists element-wise."""
    return [a - b for a, b in zip(list1, list2)]

def list_add(list1, list2):
    """Adds two lists element-wise."""
    return [a + b for a, b in zip(list1, list2)]

def list_le(list1, list2):
    """Checks if list1 <= list2 element-wise."""
    return all(a <= b for a, b in zip(list1, list2))

def calculate_need(max_matrix, allocation_matrix):
    """Calculates the Need matrix: Need = Max - Allocation"""
    need_matrix = []
    for i in range(len(max_matrix)):
        need_matrix.append(list_subtract(max_matrix[i], allocation_matrix[i]))
    return need_matrix

def is_safe(available, max_matrix, allocation_matrix):
    """
    Safety Algorithm: Checks if the system is in a safe state.
    Returns True and the safe sequence if safe, otherwise False and None.
    """
    num_processes = len(allocation_matrix)
    
    # 1. Initialize Work and Finish
    work = available[:] # Copy the list
    finish = [False] * num_processes
    safe_sequence = []
    
    need_matrix = calculate_need(max_matrix, allocation_matrix)
    
    print("\n--- Safety Algorithm Execution ---")
    print("Initial Available (Work):", work)
    print("Need Matrix:")
    for i, need in enumerate(need_matrix):
        print(f"  P{i}: {need}")
    
    # 2. Find a process i such that:
    #    a) Finish[i] == False
    #    b) Need[i] <= Work
    
    count = 0
    while len(safe_sequence) < num_processes and count < num_processes * num_processes: # Safety break
        found = False
        for i in range(num_processes):
            if not finish[i] and list_le(need_matrix[i], work):
                # 3. Work = Work + Allocation[i]
                work = list_add(work, allocation_matrix[i])
                # 4. Finish[i] = True
                finish[i] = True
                safe_sequence.append(f"P{i}")
                found = True
                
                print(f"  -> Process P{i} executed. New Work: {work}")
                break # Restart search from the beginning of the process list
        
        if not found and len(safe_sequence) < num_processes:
            # No process satisfied the condition in this iteration
            break
        count += 1
            
    # 5. If Finish[i] == True for all i, then the system is in a safe state.
    if all(finish):
        return True, safe_sequence
    else:
        return False, None

def request_resources(process_id, request, available, max_matrix, allocation_matrix):
    """
    Resource-Request Algorithm: Checks if a request can be granted.
    """
    
    need_matrix = calculate_need(max_matrix, allocation_matrix)
    i = process_id
    
    print(f"\n--- Resource Request for P{i} ({request}) ---")
    
    # 1. Check if Request[i] <= Need[i]
    if not list_le(request, need_matrix[i]):
        print(f"Request for P{i} denied: Request ({request}) exceeds its maximum Need ({need_matrix[i]}).")
        return False
    
    # 2. Check if Request[i] <= Available
    if not list_le(request, available):
        print(f"Request for P{i} postponed: Request ({request}) exceeds Available resources ({available}).")
        return False
    
    # 3. Pretend to allocate the resources and check for safety
    
    # a) State change
    temp_available = list_subtract(available, request)
    temp_allocation = copy.deepcopy(allocation_matrix)
    temp_allocation[i] = list_add(temp_allocation[i], request)
    
    print("  -> Tentatively granting request and checking safety...")
    
    # b) Run Safety Algorithm on the new state
    safe, sequence = is_safe(temp_available, max_matrix, temp_allocation)
    
    if safe:
        print(f"Request for P{i} granted: System remains in a safe state with sequence: {sequence}")
        # Return the new state for permanent update
        return True, temp_available, temp_allocation
    else:
        print(f"Request for P{i} denied: Granting the request leads to an unsafe state.")
        return False

# --- User Input Function ---

def get_banker_input():
    """Prompts the user for Banker's Algorithm initial state details."""
    print("--- Banker's Algorithm Input ---")
    
    while True:
        try:
            num_processes = int(input("Enter the number of processes (N): "))
            num_resources = int(input("Enter the number of resource types (M): "))
            if num_processes > 0 and num_resources > 0:
                break
            else:
                print("Both numbers must be positive.")
        except ValueError:
            print("Invalid input. Please enter integers.")

    # Get Available Vector
    while True:
        try:
            available_str = input(f"Enter Available resources (M={num_resources} values, separated by space): ")
            available = [int(x) for x in available_str.split()]
            if len(available) == num_resources:
                break
            else:
                print(f"Error: Expected {num_resources} values, got {len(available)}.")
        except ValueError:
            print("Invalid input. Please enter space-separated integers.")

    # Get Max Matrix
    max_matrix = []
    print("\nEnter Max Matrix (Maximum demand for each process):")
    for i in range(num_processes):
        while True:
            try:
                row_str = input(f"  Enter Max for P{i} ({num_resources} values, separated by space): ")
                row = [int(x) for x in row_str.split()]
                if len(row) == num_resources:
                    max_matrix.append(row)
                    break
                else:
                    print(f"Error: Expected {num_resources} values, got {len(row)}.")
            except ValueError:
                print("Invalid input. Please enter space-separated integers.")

    # Get Allocation Matrix
    allocation_matrix = []
    print("\nEnter Allocation Matrix (Resources currently allocated):")
    for i in range(num_processes):
        while True:
            try:
                row_str = input(f"  Enter Allocation for P{i} ({num_resources} values, separated by space): ")
                row = [int(x) for x in row_str.split()]
                if len(row) == num_resources:
                    allocation_matrix.append(row)
                    break
                else:
                    print(f"Error: Expected {num_resources} values, got {len(row)}.")
            except ValueError:
                print("Invalid input. Please enter space-separated integers.")
                
    return available, max_matrix, allocation_matrix

# --- Main Execution ---

if __name__ == "__main__":
    
    # Get user input for initial state
    available, max_matrix, allocation_matrix = get_banker_input()
    
    # 1. Initial Safety Check
    print("\n=====================================================")
    print("1. Initial System State Safety Check")
    print("=====================================================")
    
    safe, sequence = is_safe(available, max_matrix, allocation_matrix)
    
    if safe:
        print(f"\nInitial State is SAFE. Safe Sequence: {sequence}")
    else:
        print("\nInitial State is UNSAFE.")
        
    # 2. Resource Request Simulation
    print("\n=====================================================")
    print("2. Resource Request Simulation")
    print("=====================================================")
    
    while True:
        try:
            process_id = int(input("\nEnter Process ID requesting resources (e.g., 0 for P0, 1 for P1): "))
            if 0 <= process_id < len(allocation_matrix):
                break
            else:
                print(f"Invalid Process ID. Must be between 0 and {len(allocation_matrix) - 1}.")
        except ValueError:
            print("Invalid input. Please enter an integer.")

    num_resources = len(available)
    while True:
        try:
            request_str = input(f"Enter the Request vector for P{process_id} ({num_resources} values, separated by space): ")
            request = [int(x) for x in request_str.split()]
            if len(request) == num_resources:
                break
            else:
                print(f"Error: Expected {num_resources} values, got {len(request)}.")
        except ValueError:
            print("Invalid input. Please enter space-separated integers.")
            
    # Convert to list for compatibility with the functions
    request = list(request)
    
    result = request_resources(process_id, request, available, max_matrix, allocation_matrix)
    
    if result and result[0]:
        # Update the state for the next request simulation (if needed)
        available, allocation_matrix = result[1], result[2]
        print(f"\nSystem state updated. New Available: {available}")
    else:
        print("\nSystem state remains unchanged.")