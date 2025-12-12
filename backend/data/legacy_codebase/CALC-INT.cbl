       IDENTIFICATION DIVISION.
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
