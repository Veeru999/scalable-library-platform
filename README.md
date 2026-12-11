# Scalable Full-Stack Library Platform

A production-style, full-stack library management platform built entirely with open-source tools and free cloud emulation (**\$0 infrastructure cost**) to demonstrate RESTful API design, relational database modeling, Apache Kafka event streaming, AWS SDK integration, automated CI/CD testing, and a responsive JavaScript UI.

## Tech Stack
* **Backend:** Python (FastAPI, Pydantic, Uvicorn)
* **Frontend:** JavaScript (ES6+), HTML5
* **Database:** SQLite / PostgreSQL-compatible ANSI SQL (`database/schema.sql` & `database/seed.sql`)
* **Event Streaming:** Apache Kafka (`backend/app/events.py`)
* **Cloud Integration (Zero-Cost):** AWS SDK (`boto3`) with LocalStack S3 & SQS emulation (`backend/app/aws_service.py`)
* **Testing & DevOps:** Pytest, GitHub Actions CI (`.github/workflows/ci.yml`), Docker Compose

## Project Structure

```text
scalable-library-platform/
├── backend/                # FastAPI REST API, Kafka producer & AWS SQS integration
│   ├── app/
│   │   ├── main.py         # REST endpoints, CORS, validation & error handling
│   │   ├── database.py     # SQLite connection lifecycle & auto-initialization
│   │   ├── schemas.py      # Pydantic request/response models
│   │   ├── events.py       # Apache Kafka event publisher (BOOK_BORROWED / BOOK_RETURNED)
│   │   └── aws_service.py  # AWS SQS overdue alert integration via LocalStack
│   ├── tests/              # Isolated Pytest API test suite
│   ├── pytest.ini
│   └── requirements.txt
├── frontend/               # JavaScript web dashboard
│   ├── index.html
│   └── app.js
├── database/               # Relational schema & realistic seed dataset
│   ├── schema.sql
│   └── seed.sql
├── docs/                   # System architecture & technical design decisions
│   └── architecture.md
├── .github/workflows/      # Automated GitHub Actions CI pipeline
│   └── ci.yml
├── docker-compose.yml      # Local Apache Kafka + LocalStack (AWS) containers
└── README.md
```

## Quick Start 

1. **Start the Backend API:**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```
   Interactive API docs are available at `http://127.0.0`.

2. **Start the Frontend Dashboard:**
   ```bash
   cd frontend
   python3 -m http.server 3000
   ```
   Open `http://127.0.0.1:3000` in your browser.

3. **Run Automated Tests:**
   ```bash
   cd backend
   pytest -v
   ```

## Completed Features
- [x] Relational database schema and seed dataset (20 books, 10 members, 25 loans)
- [x] RESTful backend APIs with input validation, foreign-key integrity, and conflict handling
- [x] Automated unit & integration test suite (`pytest`) with GitHub Actions CI pipeline
- [x] Apache Kafka event streaming for book checkout and return events
- [x] AWS SQS overdue notification integration with LocalStack & Docker Compose
- [x] Interactive JavaScript full-stack dashboard
