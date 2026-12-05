// Package pqcarcade is a client for the PQC Arcade JSON API.
package pqcarcade

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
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

type Catalog struct {
	Algorithms    map[string]string              `json:"algorithms"`
	Languages     map[string]string              `json:"languages"`
	UseCases      map[string]string              `json:"use_cases"`
	Compatibility map[string]map[string][]string `json:"compatibility"`
	LegacyAliases map[string]string              `json:"legacy_aliases"`
	Demos         map[string][]string            `json:"demos"`
}

type DemoResult struct {
	Algorithm string         `json:"algorithm"`
	Verified  bool           `json:"verified"`
	Bytes     map[string]int `json:"bytes"`
	ElapsedMS float64        `json:"elapsed_ms"`
}

type Client struct {
	baseURL string
	http    *http.Client
}

func NewClient(baseURL string) *Client {
	return &Client{baseURL: strings.TrimRight(baseURL, "/"), http: &http.Client{Timeout: 15 * time.Second}}
}

func (c *Client) request(method, path string, payload, result any) error {
	var body io.Reader
	if payload != nil {
		data, err := json.Marshal(payload)
		if err != nil {
			return err
		}
		body = bytes.NewReader(data)
	}
	request, err := http.NewRequest(method, c.baseURL+path, body)
	if err != nil {
		return err
	}
	if payload != nil {
		request.Header.Set("Content-Type", "application/json")
	}
	response, err := c.http.Do(request)
	if err != nil {
		return err
	}
	defer response.Body.Close()
	if response.StatusCode < 200 || response.StatusCode >= 300 {
		detail, _ := io.ReadAll(io.LimitReader(response.Body, 4096))
		return fmt.Errorf("API error %d: %s", response.StatusCode, detail)
	}
	return json.NewDecoder(response.Body).Decode(result)
}

func (c *Client) GenerateCode(algorithm, language, useCase string) (*PQCResponse, error) {
	var result PQCResponse
	err := c.request(http.MethodPost, "/api/generate/", PQCConfig{algorithm, language, useCase}, &result)
	return &result, err
}

func (c *Client) Algorithms() (Catalog, error) {
	var result Catalog
	err := c.request(http.MethodGet, "/api/algorithms/", nil, &result)
	return result, err
}

func (c *Client) KEMDemo(algorithm string) (DemoResult, error) {
	var result DemoResult
	err := c.request(http.MethodPost, "/api/kem/demo", map[string]string{"algorithm": algorithm}, &result)
	return result, err
}

func (c *Client) SignDemo(algorithm, message string) (DemoResult, error) {
	var result DemoResult
	err := c.request(http.MethodPost, "/api/sign/demo",
		map[string]string{"algorithm": algorithm, "message": message}, &result)
	return result, err
}

func (c *Client) Schema() (json.RawMessage, error) {
	var result json.RawMessage
	err := c.request(http.MethodGet, "/api/schema/", nil, &result)
	return result, err
}
