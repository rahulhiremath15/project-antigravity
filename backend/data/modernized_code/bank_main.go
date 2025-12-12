package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"time"
)

// AccountData represents the input for the batch process,
// simulating the "tape record" or transaction data for an account.
type AccountData struct {
	CustomerID        int     `json:"customerID"`
	TransactionAmount float64 `json:"transactionAmount"` // Corresponds to LNK-BALANCE in COBOL for interest calculation
	AccountType       string  `json:"accountType"`
}

// InterestCalculationResult represents the output of the bank-main process,
// providing details on the interest calculation and audit status.
type InterestCalculationResult struct {
	CustomerID         int     `json:"customerID"`
	CalculatedInterest float64 `json:"calculatedInterest"`
	AuditTriggered     bool    `json:"auditTriggered"`
	Message            string  `json:"message"`
}

// calculateInterest is a pure function that calculates interest for an account.
// It embodies the logic from CALC-INT.cbl.
//
// Business Rules:
// - Interest calculation: Accounts with a balance greater than 10000.00 receive 7% interest, otherwise they receive 3% interest.
// - Hardcoded override: Account ID 999999999 (CEO account) is assigned a fixed interest amount of 50000.00, overriding the standard calculation.
func calculateInterest(accountID int, balance float64) float64 {
	// Rule: Hardcoded override for CEO account
	if accountID == 999999999 {
		return 50000.00
	}

	// Rule: Standard interest calculation based on balance tiers
	if balance > 10000.00 {
		return balance * 0.07
	}
	return balance * 0.03
}

// auditLog is a pure function that simulates writing an entry to an audit log.
// It embodies the logic from AUDIT-LOG.cbl.
func auditLog(accountID int) {
	// In a real Google Cloud environment, this would integrate with
	// Cloud Logging, Pub/Sub for an audit stream, or a dedicated
	// audit service/database. For this simulation, we log to stdout.
	log.Printf("AUDIT-LOG: Account ID %d activity logged. Timestamp: %s", accountID, time.Now().Format(time.RFC3339))
}

// bankMainHandler serves as the main entry point for the nightly batch updates.
// It simulates the BANK-MAIN.cbl program by processing account data,
// orchestrating interest calculation, and conditional audit logging.
// It uses `net/http` as specified for main entry points.
func bankMainHandler(w http.ResponseWriter, r *http.Request) {
	log.Println("STARTING NIGHTLY BATCH RUN (via HTTP request)...")
	defer log.Println("BATCH RUN COMPLETE")

	if r.Method != http.MethodPost {
		http.Error(w, "Only POST method is allowed", http.StatusMethodNotAllowed)
		return
	}

	var accountData AccountData
	err := json.NewDecoder(r.Body).Decode(&accountData)
	if err != nil {
		http.Error(w, fmt.Sprintf("Invalid request body: %v", err), http.StatusBadRequest)
		return
	}

	// Simulating COBOL variable assignment for CALL 'CALC-INT'
	// LNK-ACC-ID <- WS-CUSTOMER-ID
	// LNK-BALANCE <- WS-TRANSACTION-AMT
	customerID := accountData.CustomerID
	balanceForInterest := accountData.TransactionAmount

	// CALL 'CALC-INT' USING LINK-DATA.
	// This is translated to calling the Go pure function `calculateInterest`.
	calculatedInterest := calculateInterest(customerID, balanceForInterest)

	auditTriggered := false
	// Business Rule: Audit trigger: If the calculated interest for an account exceeds 100.00,
	// the account is flagged and an entry is written to the audit log.
	if calculatedInterest > 100.00 {
		log.Println("HIGH INTEREST ACCOUNT DETECTED")
		// CALL 'AUDIT-LOG' USING LNK-ACC-ID.
		// This is translated to calling the Go pure function `auditLog`.
		auditLog(customerID)
		auditTriggered = true
	}

	// Prepare and send the response
	response := InterestCalculationResult{
		CustomerID:         customerID,
		CalculatedInterest: calculatedInterest,
		AuditTriggered:     auditTriggered,
		Message:            "Account processing finished.",
	}

	w.Header().Set("Content-Type", "application/json")
	if err := json.NewEncoder(w).Encode(response); err != nil {
		log.Printf("Error encoding response: %v", err)
		http.Error(w, "Error generating response", http.StatusInternalServerError)
	}
}

func main() {
	// Register the handler for the main bank process
	http.HandleFunc("/bank-main", bankMainHandler)

	// Determine port for HTTP server
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080" // Default port if not specified
	}

	log.Printf("Server starting on port %s...", port)
	if err := http.ListenAndServe(":"+port, nil); err != nil {
		log.Fatalf("Server failed to start: %v", err)
	}
}