import os
import time
from colorama import Fore, Style, init

# Initialize colorama
init()

# The Directory where our "Client's" legacy code lives
LEGACY_DIR = "legacy_codebase"

def create_directory():
    if not os.path.exists(LEGACY_DIR):
        os.makedirs(LEGACY_DIR)
        print(f"{Fore.GREEN}[+] Created legacy directory: {LEGACY_DIR}{Style.RESET_ALL}")

def write_file(filename, content):
    path = os.path.join(LEGACY_DIR, filename)
    with open(path, 'w') as f:
        f.write(content)
    print(f"{Fore.CYAN}   -> Generated artifact: {filename}{Style.RESET_ALL}")

# FILE 1: THE MAIN ORCHESTRATOR (The entry point)
MAIN_CBL = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. BANK-MAIN.
       AUTHOR. J. SMITH (1982).
       * REMARKS. MAIN BATCH PROCESS FOR NIGHTLY UPDATES.
       * DO NOT TOUCH 'WS-FLAGS' WITHOUT CONSULTING BOB.

       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-370.
       OBJECT-COMPUTER. IBM-370.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-CURRENT-DATE      PIC 9(6).
       01  WS-CUSTOMER-ID       PIC 9(9).
       01  WS-TRANSACTION-AMT   PIC 9(7)V99.
       01  WS-ACC-TYPE          PIC X(1).
       01  WS-FLAGS.
           05 FLG-EOF           PIC X VALUE 'N'.
           05 FLG-ERROR         PIC X VALUE 'N'.
       
       * CROSS-FILE COMMUNICATION VARIABLES
       01  LINK-DATA.
           05 LNK-ACC-ID        PIC 9(9).
           05 LNK-BALANCE       PIC 9(9)V99.
           05 LNK-INTEREST      PIC 9(5)V99.

       PROCEDURE DIVISION.
       000-MAIN-LOGIC.
           DISPLAY 'STARTING NIGHTLY BATCH RUN...'.
           
           * SIMULATING READING A TAPE RECORD
           MOVE 100050201 TO WS-CUSTOMER-ID.
           MOVE 5000.00 TO WS-TRANSACTION-AMT.
           MOVE 'S' TO WS-ACC-TYPE.

           * CALL THE INTEREST CALCULATOR SUBROUTINE
           MOVE WS-CUSTOMER-ID TO LNK-ACC-ID.
           MOVE WS-TRANSACTION-AMT TO LNK-BALANCE.
           
           CALL 'CALC-INT' USING LINK-DATA.

           IF LNK-INTEREST > 100.00
               DISPLAY 'HIGH INTEREST ACCOUNT DETECTED'.
               CALL 'AUDIT-LOG' USING LNK-ACC-ID.
           END-IF.

           DISPLAY 'BATCH RUN COMPLETE'.
           STOP RUN.
"""

# FILE 2: THE BUSINESS LOGIC (The math with hidden rules)
CALC_INT_CBL = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. CALC-INT.
       
       DATA DIVISION.
       LINKAGE SECTION.
       01  LNK-DATA.
           05 LNK-ACC-ID        PIC 9(9).
           05 LNK-BALANCE       PIC 9(9)V99.
           05 LNK-INTEREST      PIC 9(5)V99.

       PROCEDURE DIVISION USING LNK-DATA.
       100-CALC-LOGIC.
           * LEGACY RULE: SAVINGS ACCOUNTS GET 5% BEFORE 1990
           * NEW RULE ADDED 1999: CHECK FOR VIP STATUS
           
           IF LNK-BALANCE > 10000.00
               COMPUTE LNK-INTEREST = LNK-BALANCE * 0.07
           ELSE
               COMPUTE LNK-INTEREST = LNK-BALANCE * 0.03
           END-IF.
           
           * HARDCODED OVERRIDE FOR CEO ACCOUNT
           IF LNK-ACC-ID = 999999999
               MOVE 50000.00 TO LNK-INTEREST.
           
           EXIT PROGRAM.
"""

# FILE 3: THE COMPLIANCE LOG (The hidden dependency)
AUDIT_LOG_CBL = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. AUDIT-LOG.
       
       DATA DIVISION.
       LINKAGE SECTION.
       01  LNK-ACC-ID        PIC 9(9).

       PROCEDURE DIVISION USING LNK-ACC-ID.
       200-WRITE-LOG.
           DISPLAY 'WRITING TO AUDIT TAPE FOR ACCOUNT: ' LNK-ACC-ID.
           * IN REALITY THIS WOULD WRITE TO A VSAM DATASET
           EXIT PROGRAM.
"""

def generate_legacy_system():
    print(f"{Fore.YELLOW}[*] Initializing Legacy System Generation...{Style.RESET_ALL}")
    create_directory()
    time.sleep(1)
    
    write_file("BANK-MAIN.cbl", MAIN_CBL)
    write_file("CALC-INT.cbl", CALC_INT_CBL)
    write_file("AUDIT-LOG.cbl", AUDIT_LOG_CBL)
    
    print(f"\n{Fore.GREEN}[SUCCESS] Legacy Banking System created in '/{LEGACY_DIR}'{Style.RESET_ALL}")
    print(f"{Fore.WHITE}System State: DEPRECATED")
    print(f"Risk Level: CRITICAL{Style.RESET_ALL}")

if __name__ == "__main__":
    generate_legacy_system()