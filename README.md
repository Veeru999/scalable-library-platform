# scalable-library-platform

# Scalable Full-Stack Library Platform (Zero-Cost Cloud & Event-Driven Architecture)

A full-stack, event-driven library management system built entirely with open-source software and free-tier cloud emulation to demonstrate scalable backend APIs, relational database design, Apache Kafka streaming, automated CI testing, and AWS integration at $0 infrastructure cost.

## Free & Open-Source Tech Stack
* **Backend:** Python (FastAPI)
* **Frontend:** JavaScript (React) — deployable free on GitHub Pages
* **Database:** SQLite (local) & PostgreSQL (`schema.sql` & `seed.sql`)
* **Apache Streaming:** Apache Kafka (containerized via Docker)
* **AWS Integration (Zero-Cost):** AWS SDK (`boto3`) tested locally via **LocalStack** (S3 & SQS) + Infrastructure-as-Code templates
* **CI/CD & Testing:** Pytest & GitHub Actions (free for public repositories)

## Project Structure

```text
scalable-library-platform/
├── backend/                # REST API, business logic, Kafka & AWS SDK integrations
│   ├── app/
│   │   ├── main.py         # API entry point
│   │   ├── database.py     # SQLite / PostgreSQL connection
│   │   ├── routes/         # Books, Members, and Loans REST endpoints
│   │   ├── events.py       # Apache Kafka producer (checkout & overdue events)
│   │   └── aws_service.py  # AWS S3 (book covers) & SQS integration via LocalStack
│   ├── tests/              # Automated unit & integration tests (Pytest)
│   └── requirements.txt
├── frontend/               # JavaScript (React) web dashboard
├── database/               # Relational schema and seed data
│   ├── schema.sql
│   └── seed.sql
├── docs/                   # System architecture & API design documentation
│   └── architecture.md
├── .github/workflows/      # Free GitHub Actions CI test pipeline
│   └── ci.yml
├── docker-compose.yml      # Runs FastAPI + Apache Kafka + LocalStack locally for free
└── README.md               # Project overview and zero-cost setup guide
```
