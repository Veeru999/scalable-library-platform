# System Architecture & Technical Design

## 1. Overview & Design Goals
The **Scalable Full-Stack Library Platform** is designed as a modular, event-driven system that manages library inventory, member accounts, and book lending lifecycles.

### Core Architectural Principles
* **Stateless API Layer:** Enables horizontal scaling behind a load balancer without session affinity.
* **Event-Driven Decoupling:** Separates synchronous user requests (borrowing/returning a book) from asynchronous background tasks (notifications, audit logs, analytics) using **Apache Kafka**.
* **Zero-Cost Cloud Parity:** Uses **LocalStack** to emulate AWS services (S3, SQS) locally, ensuring production-ready AWS SDK code without recurring cloud expenses.
* **Security:** Enforces strict schema validation, parameterized SQL queries, and role-based access controls.

---

## 2. High-Level System Architecture

```text
+-------------------+         HTTPS / REST          +---------------------------+

|                   | ----------------------------> |                           |
|  React Frontend   |                               |   FastAPI Backend (API)   |
|  (JavaScript UI)  | <---------------------------- |   (Stateless Service)     |
|                   |         JSON Responses        |                           |
+-------------------+                               +-----+--------+--------+---+

                                                          |        |        |
                         +--------------------------------+        |        +------------------------+

                         | SQL (Parameterized)                     | Publish Event                   | AWS SDK (boto3)
                         v                                         v                                 v
            +-------------------------+               +-------------------------+       +-------------------------+

            |  Relational Database    |               |      Apache Kafka       |       |   LocalStack (AWS)      |
            |  (SQLite / PostgreSQL)  |               |   Topic: loan-events    |       |  - S3 (Book Covers)     |
            +-------------------------+               +------------+------------+       |  - SQS (Overdue Alerts) |
                                                                   |                    +-------------------------+
                                                                   | Consume Async
                                                                   v
                                                      +-------------------------+

                                                      |  Notification / Audit   |
                                                      |  Worker Service         |
                                                      +-------------------------+
```

---

## 3. Component Breakdown

### A. Presentation Layer (`frontend/`)
* **Technology:** JavaScript (React)
* **Responsibilities:** Provides an interactive UI for browsing books, filtering availability, registering members, and tracking active/overdue loans. Communicates exclusively via versioned REST APIs (`/api/v1/...`).

### B. Application & API Layer (`backend/`)
* **Technology:** Python (FastAPI) with Pydantic validation
* **Responsibilities:**
  * Handles HTTP routing, request validation, and standardized error responses (`400`, `404`, `409`, `500`).
  * Enforces business rules (e.g., preventing a book from being loaned if it is already checked out, enforcing maximum active loans per member).
  * Publishes domain events to Apache Kafka upon state changes.

### C. Data Persistence Layer (`database/`)
* **Technology:** SQLite (local development) / PostgreSQL (production-compatible schema)
* **Schema Entities:**
  * `books`: Catalog metadata (`id`, `title`, `author`, `isbn`, `published_year`).
  * `members`: Registered library users (`id`, `name`, `email`, `join_date`).
  * `loans`: Junction/transaction table (`id`, `book_id`, `member_id`, `loan_date`, `return_date`) linking members and books via foreign keys.
* **Performance Optimization:** Indexes on foreign keys (`loans.book_id`, `loans.member_id`) and search columns (`books.title`, `books.isbn`) ensure fast query execution as catalog size grows.

### D. Event Streaming & Messaging (`Apache Kafka`)
* **Topic:** `library.loan.events`
* **Flow:** When a member borrows or returns a book (`POST /api/v1/loans`), the API commits the database transaction and emits a JSON event (`BOOK_BORROWED` or `BOOK_RETURNED`).
* **Benefit:** Downstream consumers process email notifications and analytics asynchronously without slowing down the user's checkout request.

### E. Cloud Integration (`AWS via LocalStack`)
* **Amazon S3:** Stores uploaded book cover images and returns pre-signed/public URLs instead of bloating the relational database with binary blobs.
* **Amazon SQS:** Queues scheduled daily checks for overdue loans (`return_date IS NULL`).

---

## 4. REST API Contract Design

| Method | Endpoint | Description | Success Status |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/books` | List books with pagination (`limit`, `offset`) and search filters | `200 OK` |
| `POST` | `/api/v1/books` | Add a new book to the catalog | `201 Created` |
| `GET` | `/api/v1/members` | Retrieve registered library members | `200 OK` |
| `POST` | `/api/v1/loans` | Borrow a book (validates book availability first) | `201 Created` |
| `PUT` | `/api/v1/loans/{id}/return` | Mark an active loan as returned | `200 OK` |
| `GET` | `/api/v1/health` | Health-check endpoint for load balancers & monitoring | `200 OK` |

---

## 5. Scalability, Reliability & Security Trade-Offs

* **SQLite vs. PostgreSQL:** SQLite is used for zero-setup local execution and CI testing, while SQL queries are written using standard ANSI SQL so the database can seamlessly switch to PostgreSQL under high concurrent write loads.
* **Idempotency & Concurrency:** Book checkout transactions check `return_date IS NULL` inside an atomic database transaction to prevent race conditions where two members borrow the last copy simultaneously.
* **Security:**
  * All database queries use parameterized bindings to eliminate SQL injection.
  * Strict input schemas reject malformed payloads before hitting business logic.
  * Environment variables manage all configuration secrets (zero hardcoded credentials).
