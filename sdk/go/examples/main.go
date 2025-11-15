// sdk/go/examples/main.go
package main

import (
	"fmt"
	"log"

	"quardian"
)

func main() {
	// Create client
	client := quardian.NewClient("http://127.0.0.1:8000")

	// Call API
	res, err := client.GenerateCode("kyber512", "python", "key_exchange")
	if err != nil {
		log.Fatal(err)
	}

	// Print output
	fmt.Println("Config:", res.Config)

	fmt.Println("\nFiles returned:")
	for name := range res.Files {
		fmt.Println(" -", name)
	}

	fmt.Println("\nREADME.md preview:\n")
	fmt.Println(res.Files["README.md"][:400])
}
