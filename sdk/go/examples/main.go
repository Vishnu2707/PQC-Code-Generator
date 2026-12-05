// Smoke test the Go SDK against a running server.
package main

import (
	"fmt"
	"log"
	"os"
	"slices"
	"strings"

	pqcarcade "github.com/Vishnu2707/PQC-Code-Generator/sdk/go"
)

func main() {
	url := os.Getenv("PQC_ARCADE_URL")
	if url == "" {
		url = "http://127.0.0.1:8000"
	}
	client := pqcarcade.NewClient(url)
	for _, algorithm := range []string{"ml-kem-768", "kyber768"} {
		project, err := client.GenerateCode(algorithm, "python", "key_exchange")
		if err != nil || project.Config.Algorithm != algorithm || project.Files["main.py"] == "" {
			log.Fatalf("generation failed for %s: %v", algorithm, err)
		}
	}
	catalog, err := client.Algorithms()
	if err != nil || !slices.Contains(catalog.Demos["kem"], "ml-kem-768") {
		log.Fatalf("catalog failed: %v", err)
	}
	kem, err := client.KEMDemo("ml-kem-768")
	if err != nil || !kem.Verified {
		log.Fatalf("KEM failed: %v", err)
	}
	sign, err := client.SignDemo("ml-dsa-44", "SDK smoke test")
	if err != nil || !sign.Verified {
		log.Fatalf("signing failed: %v", err)
	}
	schema, err := client.Schema()
	if err != nil || !strings.Contains(string(schema), "3.1.0") {
		log.Fatalf("schema failed: %v", err)
	}
	fmt.Println("Go SDK passed")
}
