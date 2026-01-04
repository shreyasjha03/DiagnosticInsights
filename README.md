# DiagnosticInsights - AI-Powered Medical Document Analysis & Insurance Onboarding System

A comprehensive FastAPI-based backend system for automated insurance applicant onboarding with AI-powered medical document analysis, risk assessment, and intelligent doctor recommendations.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation & Setup](#installation--setup)
- [Configuration](#configuration)
- [API Documentation](#api-documentation)
- [Usage Examples](#usage-examples)
- [Development](#development)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

DiagnosticInsights is an intelligent medical document processing system designed for insurance companies to streamline applicant onboarding. The system uses advanced AI models to:

- **Extract and analyze** medical test reports from PDFs and images
- **Identify abnormalities** and assess underwriting risks
- **Track required vs completed tests** based on selected insurance packages
- **Generate comprehensive folder analysis** with underwriter insights
- **Recommend specialized doctors** based on medical conditions and location
- **Provide structured data extraction** with parameter-level analysis

## ✨ Features

### Core Functionality

- **Applicant Management**: Create, update, and manage insurance applicants with profile information
- **Document Processing**: 
  - Upload single or multiple medical documents (PDF, JPG, PNG)
  - Batch upload via ZIP files
  - Automatic test type identification
  - Text extraction from native and scanned PDFs (OCR support)
  
- **AI-Powered Analysis**:
  - Document-level insights (summary, abnormalities, risk factors)
  - Parameter-level extraction with normal range validation
  - Support for 30+ medical test types (CBC, ECG, LFT, Lipid Profile, etc.)
  - Folder-level comprehensive analysis across all documents
  
- **Medical Package Management**:
  - Age-based package selection
  - Required test tracking
  - Missing test identification
  
- **Doctor Recommendations**:
  - AI-powered specialist recommendations based on medical conditions
  - Location-based doctor search using SerperDev API
  - Automatic specialty detection from test results
  
- **Underwriting Support**:
  - Risk assessment and recommendations
  - Adverse medical history flagging
  - Comprehensive underwriter comments

### Advanced Features

- **Multi-Model AI Support**: Gemini 2.0 Flash, OpenAI GPT-4o, and Llama 3
- **Intelligent Model Selection**: Task-specific model allocation
- **Token Usage Tracking**: Monitor AI API consumption
- **Structured Data Extraction**: Pydantic-based output parsing
- **Database Migrations**: Alembic for schema management

## 🏗️ Architecture

The system follows a modular architecture:

```
┌─────────────────┐
│   Frontend      │  Next.js 15 + React 19 + TypeScript
│   (Next.js)     │
└────────┬────────┘
         │ HTTP/REST
┌────────▼────────┐
│   Backend API   │  FastAPI + Uvicorn
│   (FastAPI)     │
└────────┬────────┘
         │
    ┌────┴────┬──────────┬──────────────┐
    │         │          │               │
┌───▼───┐ ┌──▼───┐ ┌───▼────┐ ┌────────▼────────┐
│PostgreSQL│ │Gemini│ │OpenAI│ │  SerperDev API  │
│ Database │ │ API  │ │ API  │ │  (Web Search)   │
└─────────┘ └──────┘ └───────┘ └──────────────────┘
```

### Service Layer Architecture

- **API Layer**: FastAPI routers handling HTTP requests
- **Service Layer**: Business logic for applicants, documents, AI processing
- **Model Layer**: SQLAlchemy ORM models
- **AI Service**: LangChain-based document analysis with multi-model support
- **CrewAI Integration**: Agent-based doctor recommendation system

## 🛠️ Tech Stack

### Backend

- **Framework**: FastAPI 0.100+
- **Server**: Uvicorn 0.22+
- **Database**: PostgreSQL 14
- **ORM**: SQLAlchemy 2.0+
- **Migrations**: Alembic 1.11+
- **AI/ML**:
  - LangChain (core, google_genai, openai, community)
  - Google Gemini 2.0 Flash
  - OpenAI GPT-4o
  - CrewAI (agent orchestration)
- **Document Processing**:
  - PyPDFLoader (native PDFs)
  - pdfplumber (text extraction)
  - pytesseract (OCR for scanned PDFs)
  - pdf2image (PDF to image conversion)
  - unstructured (document parsing)
- **Validation**: Pydantic 2.0+
- **File Handling**: aiofiles, python-multipart

### Frontend

- **Framework**: Next.js 15.3.0
- **UI Library**: React 19.0.0
- **Language**: TypeScript 5
- **Styling**: Tailwind CSS 4
- **Build Tool**: Turbopack

### Infrastructure

- **Containerization**: Docker, Docker Compose
- **Database**: PostgreSQL 14
- **API Documentation**: Swagger UI, ReDoc

## 📁 Project Structure

```
DiagnosticInsights/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── endpoints/
│   │   │       ├── applicants.py      # Applicant CRUD operations
│   │   │       ├── documents.py        # Document upload & analysis
│   │   │       ├── doctors.py          # Doctor recommendations
│   │   │       └── medical_packages.py # Package management
│   │   ├── config/
│   │   │   ├── agents.yaml            # CrewAI agent configurations
│   │   │   └── tasks.yaml             # CrewAI task configurations
│   │   ├── core/
│   │   │   └── config.py              # Application settings
│   │   ├── db/
│   │   │   ├── base.py                # SQLAlchemy base
│   │   │   ├── init_db.py             # Database initialization
│   │   │   └── session.py              # Database session management
│   │   ├── models/
│   │   │   ├── applicant.py           # Applicant data model
│   │   │   ├── document.py            # Document data model
│   │   │   ├── medical_package.py     # Package data model
│   │   │   ├── folder_analysis.py    # Analysis results model
│   │   │   └── ai_prompt.py           # AI prompt templates
│   │   ├── schemas/
│   │   │   ├── applicant.py           # Pydantic schemas
│   │   │   ├── document.py
│   │   │   ├── medical_package.py
│   │   │   └── insights.py
│   │   ├── services/
│   │   │   ├── ai_service.py          # AI document analysis
│   │   │   ├── applicant_service.py   # Applicant business logic
│   │   │   ├── document_service.py    # Document processing
│   │   │   └── doctor_service.py      # Doctor recommendations
│   │   ├── modules/
│   │   │   └── doctor_finder/
│   │   │       ├── crew.py            # CrewAI crew setup
│   │   │       └── service.py         # Doctor search logic
│   │   ├── crew.py                    # Main CrewAI configuration
│   │   └── main.py                    # FastAPI application entry
│   ├── alembic/                       # Database migrations
│   ├── scripts/
│   │   ├── start.py                   # Application startup script
│   │   ├── doctor_recommendations/
│   │   │   └── find_doctors.py        # CLI tool for doctor search
│   │   └── check_db.py                # Database health check
│   ├── tests/                         # Test files
│   ├── uploads/                       # Uploaded document storage
│   ├── output/
│   │   ├── text/                      # Extracted text files
│   │   ├── patient_info/              # Patient info JSON files
│   │   └── doctor_recommendations/    # Doctor recommendation JSON files
│   ├── Dockerfile
│   ├── requirements.txt
│   └── alembic.ini
├── frontend/
│   ├── src/
│   │   └── app/
│   │       ├── dashboard/             # Main dashboard
│   │       ├── applicant-overview/     # Applicant details view
│   │       ├── file-insights/          # Document insights view
│   │       └── doctor-search/         # Doctor search interface
│   ├── package.json
│   └── next.config.ts
├── docker-compose.yml                 # Docker Compose configuration
└── README.md
```

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Docker** (20.10+) and **Docker Compose** (2.0+)
- **Python 3.10+** (for local development)
- **Node.js 18+** and **npm** (for frontend development)
- **API Keys**:
  - Google Gemini API key
  - OpenAI API key
  - SerperDev API key (for doctor search)

## 🚀 Installation & Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd DiagnosticInsights
```

### 2. Environment Configuration

Create a `.env` file in the project root:

```env
# Database Configuration
POSTGRES_SERVER=db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=insurance_onboarding
POSTGRES_PORT=5432

# AI API Keys
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
SERPER_API_KEY=your_serper_api_key_here

# Optional: Llama API (if using Llama model)
LLAMA_API_KEY=your_llama_api_key_here

# Model Configuration
DEFAULT_MODEL=gemini  # Options: gemini, openai, llama

# Upload Configuration
UPLOAD_FOLDER=./uploads
```

### 3. Start with Docker Compose

```bash
docker-compose up -d
```

This will:
- Build the backend Docker image
- Start PostgreSQL database
- Run database migrations
- Initialize database with sample data
- Start the FastAPI server on port 8085

### 4. Verify Installation

- **Backend API**: http://localhost:8085
- **API Documentation**: http://localhost:8085/docs
- **Health Check**: http://localhost:8085/health
- **Database**: localhost:5433

### 5. Frontend Setup (Optional)

```bash
cd frontend
npm install
npm run dev
```

Frontend will be available at http://localhost:3000

## ⚙️ Configuration

### Model Selection

The system supports multiple AI models with task-specific allocation:

- **Document Analysis**: Gemini 2.0 Flash (default)
- **Patient Info Extraction**: Gemini 2.0 Flash
- **Folder Analysis**: Gemini 2.0 Flash
- **Doctor Research**: OpenAI GPT-4o
- **Doctor Reporting**: OpenAI GPT-4o

Change the default model by setting `DEFAULT_MODEL` in your `.env` file.

### Supported Test Types

The system recognizes 30+ medical test types:

- **Blood Tests**: CBC, CBC_ESR, FBS, HBA1C, Lipid Profile, LFT, Renal Function
- **Cardiac Tests**: ECG, ECHO_2D, TMT
- **Infectious Disease**: HBSAG, HIV, HCV
- **Imaging**: Chest X-Ray, USG Abdomen
- **Specialized**: PSA, PAP_SMEAR, CEA, Homocysteine
- **General**: MER (Medical Examination Report), Urine Routine

## 📚 API Documentation

### Base URL

```
http://localhost:8085/api/v1
```

### Key Endpoints

#### Applicants

- `POST /applicants/` - Create new applicant
- `GET /applicants/` - List all applicants
- `GET /applicants/{id}` - Get applicant details
- `PUT /applicants/{id}` - Update applicant
- `DELETE /applicants/{id}` - Delete applicant

#### Documents

- `POST /documents/{applicant_id}/upload` - Upload single document
- `POST /documents/{applicant_id}/upload-multiple` - Upload multiple documents
- `POST /documents/{applicant_id}/upload-zip` - Upload ZIP archive
- `POST /documents/upload-batch` - Batch upload with auto-analysis
- `GET /documents/{document_id}` - Get document details
- `GET /documents/applicant/{applicant_id}` - Get all applicant documents
- `GET /documents/category/{applicant_id}?test_types=[]` - Filter by test types
- `POST /documents/{applicant_id}/analyze-folder` - Run folder analysis
- `POST /documents/{document_id}/process-recommendations` - Generate doctor recommendations
- `GET /documents/{applicant_id}/required-tests` - Get required vs completed tests

#### Doctors

- `POST /doctors/recommendations` - Get doctor recommendations
- `GET /doctors/specialties` - List supported specialties

#### Medical Packages

- `GET /medical-packages/` - List all packages
- `GET /medical-packages/{id}` - Get package details

### Interactive API Documentation

- **Swagger UI**: http://localhost:8085/docs
- **ReDoc**: http://localhost:8085/redoc

## 💡 Usage Examples

### 1. Create an Applicant

```bash
curl -X POST "http://localhost:8085/api/v1/applicants/" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "age": 35,
    "gender": "Male",
    "aadhaar_number": "123456789012",
    "adverse_medical_history": false,
    "selected_package_id": 1
  }'
```

### 2. Upload a Document

```bash
curl -X POST "http://localhost:8085/api/v1/documents/1/upload" \
  -F "file=@/path/to/medical_report.pdf" \
  -F "test_type=CBC"
```

### 3. Upload Multiple Documents (ZIP)

```bash
curl -X POST "http://localhost:8085/api/v1/documents/1/upload-zip" \
  -F "file=@/path/to/medical_reports.zip"
```

### 4. Analyze Folder

```bash
curl -X POST "http://localhost:8085/api/v1/documents/1/analyze-folder"
```

### 5. Get Doctor Recommendations

```bash
curl -X POST "http://localhost:8085/api/v1/doctors/recommendations" \
  -H "Content-Type: application/json" \
  -d '{
    "location": "Mumbai",
    "doctor_required": "Cardiologist"
  }'
```

### 6. Check Required Tests Status

```bash
curl "http://localhost:8085/api/v1/documents/1/required-tests"
```

## 🔧 Development

### Running Locally (Without Docker)

1. **Setup Python Environment**

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Setup Database**

```bash
# Start PostgreSQL (or use Docker)
docker run -d --name postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=insurance_onboarding \
  -p 5432:5432 \
  postgres:14

# Run migrations
alembic upgrade head

# Initialize database
python -m app.db.init_db
```

3. **Start Backend**

```bash
python scripts/start.py
# Or directly:
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. **Start Frontend**

```bash
cd frontend
npm install
npm run dev
```

### Database Migrations

```bash
# Create a new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1
```

### Code Structure Guidelines

- **API Endpoints**: Handle HTTP requests, validation, and responses
- **Services**: Contain business logic and orchestration
- **Models**: SQLAlchemy ORM models for database interaction
- **Schemas**: Pydantic models for request/response validation
- **AI Service**: Centralized AI model interaction and prompt management

## 🧪 Testing

### Run Tests

```bash
# Backend tests
cd backend
python -m pytest tests/

# Or use the test script
python scripts/run_tests.py
```

### Test API Endpoints

```bash
# Quick health check
curl http://localhost:8085/health

# Doctor recommendations health check
curl http://localhost:8085/health/doctor-recommendations
```

## 🚢 Deployment

### Production Considerations

1. **Environment Variables**: Use secure secret management
2. **Database**: Use managed PostgreSQL service
3. **File Storage**: Consider cloud storage (S3, Azure Blob) for uploads
4. **API Rate Limiting**: Implement rate limiting for production
5. **CORS**: Configure CORS for your frontend domain
6. **SSL/TLS**: Use HTTPS in production
7. **Monitoring**: Set up logging and monitoring (e.g., Sentry, DataDog)

### Docker Production Build

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Ensure PostgreSQL is running
   - Check connection credentials in `.env`
   - Verify database exists: `docker exec -it <container> psql -U postgres -l`

2. **API Key Errors**
   - Verify all API keys are set in `.env`
   - Check key validity and quotas
   - Review logs for specific error messages

3. **Document Upload Failures**
   - Check file size limits
   - Verify file format (PDF, JPG, PNG)
   - Ensure upload directory has write permissions

4. **AI Model Errors**
   - Check API quotas and rate limits
   - Verify model availability
   - Review token usage in logs

5. **Migration Errors**
   - Ensure database is accessible
   - Check Alembic version history
   - Review migration files for conflicts

### Logs

```bash
# Docker logs
docker-compose logs -f app

# Database logs
docker-compose logs -f db
```

## 📝 License

[Specify your license here]

## 🤝 Contributing

[Add contribution guidelines if applicable]

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Contact: [your contact information]

---

**Built with ❤️ using FastAPI, LangChain, and CrewAI**
