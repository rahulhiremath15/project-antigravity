package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
)

// InterestRequest represents the input data for interest calculation.
type InterestRequest struct {
	AccountID int64   `json:"account_id"`
	Balance   float64 `json:"balance"`
}

// InterestResponse represents the output data after interest calculation.
type InterestResponse struct {
	AccountID int64   `json:"account_id"`
	Balance   float64 `json:"balance"`
	Interest  float64 `json:"interest"`
}

// CalculateInterest calculates the interest for a given account based on defined business rules.
// This function is designed to be pure, taking inputs and returning an output without side effects.
func CalculateInterest(accountID int64, balance float64) float64 {
	var interest float64

	// Business Rule: Interest calculation based on balance tiers.
	// Corresponds to:
	// IF LNK-BALANCE > 10000.00
	//     COMPUTE LNK-INTEREST = LNK-BALANCE * 0.07
	// ELSE
	//     COMPUTE LNK-INTEREST = LNK-BALANCE * 0.03
	// END-IF.
	if balance > 10000.00 {
		interest = balance * 0.07
	} else {
		interest = balance * 0.03
	}

	// Business Rule: Hardcoded override for the CEO account.
	// Corresponds to:
	// IF LNK-ACC-ID = 999999999
	//     MOVE 50000.00 TO LNK-INTEREST.
	if accountID == 999999999 {
		interest = 50000.00
	}

	return interest
}

// calculateInterestHandler is an HTTP handler that processes requests for interest calculation.
func calculateInterestHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Only POST method is allowed", http.StatusMethodNotAllowed)
		return
	}

	var req InterestRequest
	err := json.NewDecoder(r.Body).Decode(&req)
	if err != nil {
		http.Error(w, fmt.Sprintf("Invalid request payload: %v", err), http.StatusBadRequest)
		return
	}

	// Basic input validation
	if req.AccountID <= 0 {
		http.Error(w, "Account ID must be a positive integer", http.StatusBadRequest)
		return
	}
	// Assuming balance cannot be negative for interest calculation
	if req.Balance < 0 {
		http.Error(w, "Account balance cannot be negative", http.StatusBadRequest)
		return
	}

	// Call the pure calculation function
	calculatedInterest := CalculateInterest(req.AccountID, req.Balance)

	resp := InterestResponse{
		AccountID: req.AccountID,
		Balance:   req.Balance,
		Interest:  calculatedInterest,
	}

	w.Header().Set("Content-Type", "application/json")
	if err := json.NewEncoder(w).Encode(resp); err != nil {
		log.Printf("Error encoding response: %v", err)
		http.Error(w, "Internal server error", http.StatusInternalServerError)
	}
}

func main() {
	// Register the handler for the /calculate-interest endpoint
	http.HandleFunc("/calculate-interest", calculateInterestHandler)

	port := ":8080"
	log.Printf("Server starting on port %s...", port)
	// Start the HTTP server
	log.Fatal(http.ListenAndServe(port, nil))
}