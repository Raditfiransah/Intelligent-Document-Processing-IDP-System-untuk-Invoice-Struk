# syntax=docker/dockerfile:1

# Build stage
FROM golang:1.22-alpine AS builder

WORKDIR /app

# Copy module dependency files
COPY go.mod go.sum ./

# Download dependencies (this will fail if go.sum is missing or incorrect)
RUN go mod download

# Copy application source code
COPY . .

# Build the application
# The output will be a static binary named 'main' in the /app directory
RUN CGO_ENABLED=0 GOOS=linux go build -a -installsuffix cgo -o /app/main ./cmd/server

# Final stage
FROM alpine:latest

WORKDIR /app

# Copy the statically linked binary from the builder stage
COPY --from=builder /app/main .

# Expose port 8080 to the outside world
EXPOSE 8080

# Command to run the executable
CMD ["./main"]
