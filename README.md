# Relasto – Production-Grade Property Management REST API

[![Django CI](https://github.com/aroojabid9966-create/property-management/actions/workflows/ci.yml/badge.svg)](https://github.com/aroojabid9966-create/property-management/actions/workflows/ci.yml)
[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Django Version](https://img.shields.io/badge/django-5.0+-green.svg)](https://www.djangoproject.com/)
[![DRF Version](https://img.shields.io/badge/django--rest--framework-3.15+-red.svg)](https://www.django-rest-framework.org/)
[![JWT Auth](https://img.shields.io/badge/auth-JWT-orange.svg)](https://django-rest-framework-simplejwt.readthedocs.io/)
[![Dockerized](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

**Relasto** is a highly optimized, production-scale Property Management Backend REST API built with Django and Django REST Framework (DRF). Designed to serve as a reliable engine for property rental and sales applications, it supports custom role-based authentication, structured property catalogs, an interactive agent review system, and a robust property-visit booking workflow controlled by a Finite State Machine (FSM).

---

## 🚀 Key Architectural Features

*   **Role-Based Security & JWT Auth:** Implements JSON Web Token (simplejwt) authentication and a custom authentication backend allowing secure login via email. Differentiates user accounts between standard clients and authorized agents.
*   **Finite State Machine (FSM) Visit Workflows:** Client visit bookings transition through strict logical phases (`Pending` ➡️ `Reviewed` ➡️ `Accepted`/`Rejected` ➡️ `Completed`) utilizing Django-based state validations to prevent illegal workflow jumps.
*   **Relational Integrity & Custom Validations:** Employs unique database constraints (e.g., `unique_together` on Reviewer and Agent to ensure clients can only review an agent once) and custom model validators (e.g., ratings limited between 1–5, preferred visit dates blocked in the past).
*   **Property Catalog & Advanced Searching:** Query-optimized search endpoints filtering by property types (residential, commercial, industrial, agricultural), transaction type (sale/rent), pricing bounds, title search, custom sorting, and default pagination.
*   **Performance Monitoring Dashboard:** Aggregated data dashboard for agents offering a snapshot of listing statistics (total properties, sale vs. rent listings) and visit requests (pending, reviewed, accepted, rejected, completed).
*   **Dynamic Custom Features & Media:** Supports dynamic property attributes (via key-value pairs) and multiple image uploads featuring a designated "prime image" toggling mechanism.

---

## 🗺️ System Architecture & Entity Relationship Diagram (ERD)

### System Architecture Flow
```mermaid
graph TD
    Client[Web/Mobile Clients]
    Nginx[Nginx Reverse Proxy / Port 80]
    Gunicorn[Gunicorn WSGI / Port 8000]
    DRF[Django REST Framework Engine]
    AuthMB[Custom Auth Backend & JWT Middleware]
    ORM[Django ORM]
    DB[(SQLite / PostgreSQL Database)]

    Client -->|HTTPS Requests| Nginx
    Nginx -->|Proxy Pass| Gunicorn
    Gunicorn -->|WSGI App| DRF
    DRF -->|Authenticate| AuthMB
    DRF -->|Query / Mutate| ORM
    ORM -->|Read / Write| DB
```

### Entity Relationship Diagram
```mermaid
erDiagram
    User ||--o| Agentprofile : "has one"
    User ||--o{ Properties : "registers"
    User ||--o{ VisitRequest : "submits (customer)"
    User ||--o{ VisitRequest : "handles (agent)"
    User ||--o{ Review : "writes (reviewer)"
    User ||--o{ Review : "receives (agent)"
    Properties ||--o{ PropertyFeature : "has features"
    Properties ||--o{ Propertyimage : "has images"
    Properties ||--o{ VisitRequest : "receives bookings"

    User {
        int id PK
        string email UK
        string username
        string password
        boolean is_agent
        string first_name
        string last_name
    }

    Agentprofile {
        int id PK
        int user_id FK
        string phone
        string address
        string city
        string profile_image
        text bio
    }

    Properties {
        int id PK
        int agent_id FK
        string title
        string slug UK
        text description
        decimal price
        string property_type
        string status
        datetime created_at
    }

    PropertyFeature {
        int id PK
        int property_id FK
        string key
        string value
    }

    Propertyimage {
        int id PK
        int property_id FK
        string image
        boolean is_prime
    }

    VisitRequest {
        int id PK
        int customer_id FK
        int agent_id FK
        int property_id FK
        date prefered_date
        string contact_num
        text message
        string request_status
        datetime created_at
        datetime updated_at
    }

    Review {
        int id PK
        int reviewer_id FK "Composite UK"
        int agent_id FK "Composite UK"
        int rating
        text comment
        datetime created_at
        datetime updated_at
    }
```

---

## 🔌 API Endpoints Documentation

### Authentication & Profiles
| HTTP Method | API Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| **POST** | `/api/accounts/register/` | None | Register a new user account. |
| **POST** | `/api/accounts/token/` | None | Obtain JWT access & refresh tokens (login). |
| **POST** | `/api/accounts/token/refresh/` | None | Refresh an expired JWT access token. |
| **GET / PATCH** | `/api/accounts/profile/` | JWT Session | View or partially update authenticated user's profile. |
| **POST** | `/api/accounts/agentprofile/` | JWT (Agent Only) | Create a professional agent profile. |
| **GET / PATCH** | `/api/accounts/agentupdate/` | JWT (Agent Only) | View or update own agent profile details. |
| **GET** | `/api/accounts/agents/` | None | List agents (supports filtering by `city` query param). |
| **GET** | `/api/accounts/agent-dashboard/` | JWT (Agent Only) | Fetch summary metrics for properties and visit bookings. |
| **GET** | `/api/accounts/public-agent-profile/<int:id>/` | None | Fetch agent public profile with rating aggregates. |

### Properties & Features
| HTTP Method | API Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| **POST** | `/api/properties/createproperty/` | JWT Session | Create a property listing. |
| **GET** | `/api/properties/` | None | List paginated properties (supports filters: `status`, `property_type`, `min_price`, `max_price`, `search`, `ordering`). |
| **GET** | `/api/properties/<int:id>/` | None | View details of a specific property listing. |
| **PATCH** | `/api/properties/<int:id>/update/` | JWT (Owner Only) | Update property details. |
| **DELETE** | `/api/properties/<int:id>/delete/` | JWT (Owner Only) | Delete a property listing. |
| **POST** | `/api/properties/<int:id>/upload-image/` | JWT (Owner Only) | Upload an image for a property. |
| **PATCH** | `/api/properties/image/<int:id>/update/` | JWT (Owner Only) | Edit image properties (e.g., mark as prime). |
| **DELETE** | `/api/properties/image/<int:id>/delete/` | JWT (Owner Only) | Delete a property image. |
| **POST** | `/api/properties/<int:id>/feature/` | JWT (Owner Only) | Create a custom property feature (key-value). |
| **GET** | `/api/properties/<int:id>/feature/` | None | List all features for a property. |
| **PATCH** | `/api/properties/feature/<int:id>/update/` | JWT (Owner Only) | Update custom feature details. |
| **DELETE** | `/api/properties/feature/<int:id>/delete/` | JWT (Owner Only) | Delete a custom property feature. |

### Visit Bookings & Reviews
| HTTP Method | API Endpoint | Auth Required | Description |
| :--- | :--- | :--- | :--- |
| **POST** | `/api/visits/property/<int:id>/` | JWT Session | Create a visit booking request for a property. |
| **GET** | `/api/visits/my-visits/` | JWT Session | List booking requests sent by the client. |
| **GET** | `/api/visits/received/` | JWT (Agent Only) | List booking requests received by the agent. |
| **PATCH** | `/api/visits/<int:id>/status/` | JWT (Agent Only) | Move visit request status through FSM states. |
| **PATCH** | `/api/visits/<int:id>/cancel/` | JWT (Client Only) | Cancel a pending visit request. |
| **POST** | `/api/reviews/agent/<int:id>/` | JWT Session | Submit a review for an agent. |
| **GET** | `/api/reviews/agent/<int:id>/get/` | None | Get all reviews received by an agent. |
| **PATCH** | `/api/reviews/<int:id>/` | JWT (Author Only) | Edit a review. |
| **DELETE** | `/api/reviews/<int:id>/delete/` | JWT (Author Only) | Delete a review. |

---

## 🛠️ Visit Request Lifecycle (FSM Logic)

Booking visits follows a structured lifecycle to maintain process logic. Transitions are validated at the API level:

```mermaid
stateDiagram-v2
    [*] --> Pending : Client creates request
    Pending --> Reviewed : Agent views & reviews request
    Pending --> Cancelled : Client cancels request
    Reviewed --> Accepted : Agent approves date
    Reviewed --> Rejected : Agent rejects request
    Accepted --> Completed : Visit takes place
    
    Cancelled --> [*]
    Rejected --> [*]
    Completed --> [*]
```

*Example Status Transition Request:*
*   **Endpoint:** `/api/visits/1/status/`
*   **Payload:** `{"request_status": "reviewed"}`
*   **Transition Rule:** Moving from `pending` to `reviewed` is valid. Jumping straight from `pending` to `accepted` will return a `400 Bad Request`.

---

## 💻 Setup & Installation Guide

### Option 1: Standard Installation

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/aroojabid9966-create/property-management.git
    cd property-management
    ```

2.  **Set Up Environment Variables:**
    Copy the example template and fill in your secrets:
    ```bash
    cp .env.example .env
    ```

3.  **Create and Activate a Virtual Environment:**
    ```bash
    python -m venv venv
    # Windows:
    .\venv\Scripts\activate
    # macOS/Linux:
    source venv/bin/activate
    ```

4.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

5.  **Run Database Migrations:**
    ```bash
    python manage.py migrate
    ```

6.  **Create a Superuser:**
    ```bash
    python manage.py createsuperuser
    ```

7.  **Run the Server:**
    ```bash
    python manage.py runserver
    ```
    The application will launch on `http://127.0.0.1:8000/`.

---

### Option 2: Docker Orchestration (Recommended for Production)

Docker configurations are prepared to run the API container alongside a production ready service setup.

1.  **Ensure Docker is Running.**
2.  **Build and Run the Containers:**
    ```bash
    docker-compose up --build
    ```
    This sets up a container named `relasto_backend` exposed on `http://localhost:8000/`.

---

## 🧪 Testing & Verification

Comprehensive unit tests are set up to verify JWT flows, custom auth, and the booking state machine logic:

```bash
# Run all unit tests
python manage.py test

# Check system security and performance configs
python manage.py check
```

---

