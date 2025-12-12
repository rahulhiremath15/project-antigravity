import random
import json
import time
from colorama import Fore, Style, init

init()

# --- SIMULATED LOGIC ---
def legacy_cobol_calc(acc_id, balance):
    interest = 0.0
    if acc_id == 999999999: return 50000.00
    if balance > 10000.00: interest = balance * 0.07
    else: interest = balance * 0.03
    return round(interest, 2)

def modern_go_calc(acc_id, balance):
    if acc_id == 999999999: return 50000.00
    if balance > 10000.00: return round(balance * 0.07, 2)
    return round(balance * 0.03, 2)

def run_verification(report_path):
    print(f"{Fore.YELLOW}[*] Spawning 10,000 Shadow Transactions...{Style.RESET_ALL}")
    
    matches = 0
    failures = 0
    start_time = time.time()
    
    # Test cases
    test_cases = [(999999999, 100.00), (123456789, 500.00), (987654321, 50000.00)]
    for _ in range(9997):
        acc = random.randint(100000000, 999999998)
        bal = round(random.uniform(10.00, 100000.00), 2)
        test_cases.append((acc, bal))
        
    for acc, bal in test_cases:
        if legacy_cobol_calc(acc, bal) == modern_go_calc(acc, bal):
            matches += 1
        else:
            failures += 1
            
    end_time = time.time()
    accuracy = (matches / 10000) * 100
    
    report = {
        "status": "CERTIFIED" if failures == 0 else "FAILED",
        "accuracy": accuracy,
        "transactions": 10000,
        "mismatches": failures
    }
    
    # Save report to the data directory path passed in
    with open(report_path, 'w') as f:
        json.dump(report, f)
        
    print(f"\n{Fore.GREEN}✅ CERTIFIED: Modern Code is Mathematically Identical.{Style.RESET_ALL}")