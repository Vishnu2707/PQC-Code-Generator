// sdk/go/client.go
package quardian

import (
	"fmt"

	"github.com/go-resty/resty/v2"
)

type PQCConfig struct {
	Algorithm string `json:"algorithm"`
	Language  string `json:"language"`
	UseCase   string `json:"use_case"`
}

type PQCResponse struct {
	Config PQCConfig         `json:"config"`
	Files  map[string]string `json:"files"`
}

type Client struct {
	baseURL string
	http    *resty.Client
}

// NewClient creates a new SDK client.
// baseURL: e.g. "http://127.0.0.1:8000"
func NewClient(baseURL string) *Client {
	c := resty.New()
	return &Client{
		baseURL: trimTrailingSlash(baseURL),
		http:    c,
	}
}

func trimTrailingSlash(s string) string {
	for len(s) > 0 && s[len(s)-1] == '/' {
		s = s[:len(s)-1]
	}
	return s
}

// GenerateCode calls the /api/generate/ endpoint.
func (c *Client) GenerateCode(algorithm, language, useCase string) (*PQCResponse, error) {
	url := fmt.Sprintf("%s/api/generate/", c.baseURL)

	payload := map[string]string{
		"algorithm": algorithm,
		"language":  language,
		"use_case":  useCase,
	}

	var result PQCResponse

	resp, err := c.http.R().
		SetHeader("Content-Type", "application/json").
		SetBody(payload).
		SetResult(&result).
		Post(url)

	if err != nil {
		return nil, err
	}

	if resp.IsError() {
		return nil, fmt.Errorf("API error: %s", resp.String())
	}

	return &result, nil
}
