package main

import (
	"fmt"
	"log"
	"os"
	"os/exec"
)

func verify(transaction []byte) error {
	// Verify the same bytes that will enter the ledger.
	input, err := os.CreateTemp("", "arcade-transaction-*.txt")
	if err != nil {
		return err
	}
	defer os.Remove(input.Name())
	_, writeErr := input.Write(transaction)
	closeErr := input.Close()
	if writeErr != nil {
		return writeErr
	}
	if closeErr != nil {
		return closeErr
	}
	return exec.Command("openssl", "pkeyutl", "-verify", "-rawin", "-pubin",
		"-inkey", "verify.pem", "-sigfile", "artifact.sig", "-in", input.Name()).Run()
}

func main() {
	transaction, err := os.ReadFile("artifact.txt")
	if err != nil {
		log.Fatal(err)
	}
	if err := verify(transaction); err != nil {
		log.Fatalf("transaction rejected: %v", err)
	}
	fmt.Printf("transaction accepted: %s", transaction)
}
