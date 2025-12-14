package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"math"
	"mime/multipart"
	"net/http"
	"os"
	"time"

	"github.com/gin-gonic/gin"
)

// --- Retry Configuration ---
const (
	maxRetries    = 4 // Total attempts = 1 initial + 3 retries
	retryBaseWait = 250 * time.Millisecond
	retryMaxWait  = 4 * time.Second
)

// --- Configuration ---
var mlServiceURL = os.Getenv("ML_SERVICE_URL")

func init() {
	if mlServiceURL == "" {
		mlServiceURL = "http://ml-engine:8000" // Default for Docker Compose
	}
}

// --- Data Structures ---
type InvoiceLineItem struct {
	Description string `json:"item_desc"`
	Quantity    string `json:"item_qty"`
	UnitPrice   string `json:"item_unit_price"`
	Total       string `json:"item_total"`
}

type InvoiceData struct {
	InvoiceNumber string            `json:"invoice_id"`
	Vendor        string            `json:"vendor_name"`
	Date          string            `json:"date"`
	Total         string            `json:"total"`
	Items         []InvoiceLineItem `json:"items"`
}

type APIResponse struct {
	Status string      `json:"status"`
	Data   interface{} `json:"data,omitempty"`
	Error  string      `json:"error,omitempty"`
}

// --- Handlers ---
func uploadInvoice(c *gin.Context) {
	fileHeader, err := c.FormFile("file")
	if err != nil {
		c.JSON(http.StatusBadRequest, APIResponse{Status: "error", Error: "No file uploaded"})
		return
	}

	file, err := fileHeader.Open()
	if err != nil {
		c.JSON(http.StatusInternalServerError, APIResponse{Status: "error", Error: "Failed to open uploaded file"})
		return
	}
	defer file.Close()

	// Read file into a byte slice to allow for multiple read attempts during retries.
	fileBytes, err := io.ReadAll(file)
	if err != nil {
		c.JSON(http.StatusInternalServerError, APIResponse{Status: "error", Error: "Failed to read file content"})
		return
	}

	var resp *http.Response
	var lastErr error

	// --- Retry Loop with Exponential Backoff ---
	for i := 0; i < maxRetries; i++ {
		// Prepare multipart body for each attempt.
		body := &bytes.Buffer{}
		writer := multipart.NewWriter(body)
		part, _ := writer.CreateFormFile("file", fileHeader.Filename)
		_, _ = io.Copy(part, bytes.NewReader(fileBytes))
		writer.Close()

		req, _ := http.NewRequest("POST", mlServiceURL+"/predict", body)
		req.Header.Set("Content-Type", writer.FormDataContentType())

		client := &http.Client{Timeout: 45 * time.Second}
		resp, err = client.Do(req)

		// If there's a network error or a server-side error (5xx), we retry.
		if err == nil && resp.StatusCode < 500 {
			break // Success or client-side error (4xx), no need to retry.
		}

		// Store the last known error.
		if err != nil {
			lastErr = err
		} else {
			bodyBytes, _ := io.ReadAll(resp.Body)
			resp.Body.Close() // Close the body to free up resources.
			lastErr = fmt.Errorf("ML service returned status %d: %s", resp.StatusCode, string(bodyBytes))
		}

		// If this isn't the last attempt, wait before retrying.
		if i < maxRetries-1 {
			// Exponential backoff: 250ms, 500ms, 1s, ...
			waitDuration := time.Duration(int64(retryBaseWait) * int64(math.Pow(2, float64(i))))
			if waitDuration > retryMaxWait {
				waitDuration = retryMaxWait
			}
			log.Printf("Attempt %d failed: %v. Retrying in %v...", i+1, lastErr, waitDuration)
			time.Sleep(waitDuration)
		}
	}

	// If all retries failed, return a final error.
	if resp == nil || resp.StatusCode >= 500 {
		log.Printf("Error calling ML service after %d attempts: %v", maxRetries, lastErr)
		c.JSON(http.StatusBadGateway, APIResponse{Status: "error", Error: "ML Service is unavailable after multiple retries."})
		return
	}
	defer resp.Body.Close()

	// Decode the successful response.
	var extractedData InvoiceData
	if err := json.NewDecoder(resp.Body).Decode(&extractedData); err != nil {
		log.Printf("Failed to decode ML response: %v", err)
		c.JSON(http.StatusInternalServerError, APIResponse{Status: "error", Error: "Failed to parse ML service response."})
		return
	}

	c.JSON(http.StatusOK, APIResponse{
		Status: "success",
		Data:   extractedData,
	})
}

// --- Main ---
func main() {
	gin.SetMode(gin.ReleaseMode)
	r := gin.Default()
	r.SetTrustedProxies(nil)

	r.Use(func(c *gin.Context) {
		c.Writer.Header().Set("Access-Control-Allow-Origin", "*")
		c.Writer.Header().Set("Access-Control-Allow-Credentials", "true")
		c.Writer.Header().Set("Access-Control-Allow-Headers", "Content-Type, Content-Length, Accept-Encoding, X-CSRF-Token, Authorization, accept, origin, Cache-Control, X-Requested-With")
		c.Writer.Header().Set("Access-Control-Allow-Methods", "POST, OPTIONS, GET, PUT")
		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(204)
			return
		}
		c.Next()
	})

	api := r.Group("/api/v1")
	{
		api.POST("/invoices/upload", uploadInvoice)
		api.GET("/health", func(c *gin.Context) {
			c.JSON(http.StatusOK, gin.H{"status": "ok"})
		})
	}

	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	log.Printf("Server starting on port %s", port)
	if err := r.Run(":" + port); err != nil {
		log.Fatalf("Failed to start server: %v", err)
	}
}
