# Intelligent-Document-Processing-IDP-System-untuk-Invoice-Struk

## Dataset
- https://github.com/clovaai/cord


## Folder Tree

```
idp-project/
├── .github/
│   └── workflows/                # CI/CD pipelines (GitHub Actions)
│       ├── backend.yml
│       ├── ml-service.yml
│       └── frontend.yml
│
├── docker/                       # Docker & infra config
│   ├── backend/
│   │   └── Dockerfile
│   ├── ml-service/
│   │   └── Dockerfile
│   ├── frontend/
│   │   └── Dockerfile
│   └── nginx/
│       └── nginx.conf            # Reverse proxy (optional)
│
├── data/                         # Dataset (ignored by git)
│   ├── raw/                      # Raw invoice images
│   ├── processed/               # Cleaned & labeled data
│   └── training/                # Dataset for retraining
│
├── models/                       # ML model artifacts
│   ├── donut/
│   │   ├── base/
│   │   └── fine-tuned/
│   └── README.md
│
├── notebooks/                    # Research & experimentation
│   ├── data_exploration.ipynb
│   ├── model_evaluation.ipynb
│   └── retraining_pipeline.ipynb
│
├── src/
│   ├── frontend/                 # React App
│   │   ├── public/
│   │   └── src/
│   │       ├── components/
│   │       ├── pages/
│   │       ├── hooks/
│   │       ├── services/         # API calls
│   │       ├── store/            # State management
│   │       ├── utils/
│   │       └── main.tsx
│   │
│   ├── backend/                  # Go Backend API
│   │   ├── cmd/
│   │   │   └── server/
│   │   │       └── main.go
│   │   ├── internal/
│   │   │   ├── config/           # Env & config loader
│   │   │   ├── handler/          # HTTP handlers
│   │   │   ├── service/          # Business logic
│   │   │   ├── repository/       # DB queries
│   │   │   ├── domain/           # Entity & models
│   │   │   ├── middleware/       # Auth, logging
│   │   │   └── analytics/        # Expense aggregation logic
│   │   ├── pkg/                  # Shared packages
│   │   ├── migrations/           # SQL migrations
│   │   ├── go.mod
│   │   └── go.sum
│   │
│   └── ml-service/               # Python ML Service (FastAPI)
│       ├── api/                  # Inference endpoints
│       ├── core/                 # Config & settings
│       ├── db/                   # Dataset access (optional)
│       ├── schemas/              # Pydantic schemas
│       ├── services/             # OCR & DONUT logic
│       ├── training/             # Fine-tuning scripts
│       ├── worker/               # Background jobs
│       ├── main.py
│       └── requirements.txt
│
├── tests/
│   ├── backend/
│   ├── ml-service/
│   └── frontend/
│
├── scripts/                      # DevOps & automation scripts
│   ├── seed_db.sh
│   ├── export_training_data.py
│   └── retrain_model.sh
│
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Makefile
└── README.md

```

## Prompt

```
You are a senior full-stack engineer, ML engineer, and DevOps engineer.

Your task is to design and implement a production-ready web application for scanning invoices and generating detailed expense analytics using OCR and document understanding.

The final goal of this system is to extract invoice data and present clear, accurate, and detailed spending statistics to users.

---

## TECH STACK & CORE DECISIONS

### Frontend
- React (modern, production-ready)
- Clean architecture with reusable components
- State management suitable for analytics dashboards
- Data visualization for expense statistics

### Backend (Primary API)
- Language: Go (Golang)
- Framework: Gin or Fiber
- Responsibilities:
  - Authentication & authorization
  - File upload handling
  - Orchestrating OCR inference
  - Business logic
  - Expense aggregation & analytics
- Explain why Go is chosen for:
  - High performance and concurrency
  - Stability in production
  - Cloud-native deployment

### Machine Learning Service
- Language: Python
- Framework: FastAPI
- Model: mychen76/invoice-and-receipts_donut_v1
- Responsibility:
  - OCR & document understanding
  - Structured invoice extraction
- The ML service must be decoupled from the Go backend.

### Storage
- PostgreSQL:
  - Structured invoice data
  - Invoice line items
  - User-corrected values
  - Aggregated expense statistics
- Object Storage (S3 / GCS compatible):
  - Raw invoice images
  - PDF files

### Infrastructure
- Docker (multi-stage builds)
- Docker Compose (local & production-like)
- GitHub Actions CI/CD
- Cloud-ready deployment (GCP / AWS / generic Docker)

### Security
- Environment-based configuration
- Secrets management
- JWT-based authentication
- Secure file uploads

### Scalability
- Modular architecture
- Clear separation of concerns
- Designed for future multi-user and multi-tenant support

---

## FUNCTIONAL REQUIREMENTS

### Invoice Processing
1. User uploads invoice (PNG / JPG / PDF).
2. Go backend stores raw file in object storage.
3. Go backend sends file to ML inference service.
4. ML service uses `mychen76/invoice-and-receipts_donut_v1` to extract:
   - Invoice number
   - Vendor
   - Invoice date
   - Line items
   - Subtotal, tax, total
   - Confidence scores
5. Extracted data is stored in PostgreSQL.

### Data Correction & Feedback Loop
6. User reviews and edits extracted invoice fields.
7. Corrected data is saved and versioned.
8. Corrected invoices are marked as ground truth for retraining.

### Expense Analytics (CORE GOAL)
9. Backend generates detailed expense statistics:
   - Total expenses over time (daily, monthly, yearly)
   - Expense breakdown by vendor
   - Expense breakdown by category
   - Tax vs non-tax expenses
   - Spending trends
10. React frontend displays analytics using charts, tables, and summary cards.

---

## DELIVERABLES REQUIRED

1. High-level system architecture (text-based diagram explanation).
2. Detailed folder structure:
   - React frontend
   - Go backend
   - Python ML service
3. REST API design with examples:
   - Invoice upload
   - Invoice CRUD
   - Analytics endpoints
4. Database schema:
   - Users
   - Invoices
   - Invoice items
   - Corrections
   - Analytics views
5. Dockerfile(s) & docker-compose.yml (production-ready).
6. CI/CD pipeline using GitHub Actions.
7. Retraining pipeline explanation using corrected invoices.
8. Production best practices:
   - Logging
   - Error handling
   - Monitoring
   - Performance optimization
9. Step-by-step guide:
   - Local development
   - Docker-based setup
   - Cloud deployment

---

## CONSTRAINTS

- Code must be realistic and production-grade.
- Avoid pseudo-code where possible.
- Follow industry best practices.
- Explain important design decisions briefly.
- Output must be structured and well-organized using Markdown.

---

The final system should represent a real-world, scalable invoice scanning and expense analytics platform built with Go as the primary backend.


```