# Analytics Platform

A multi-tenant **ticket management and SLA analytics** backend built with **Django REST Framework**. It supports company-level isolation, role-based access control (RBAC), SLA tracking with breach detection, and a full ticket lifecycle with event logging.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Variables](#environment-variables)
  - [Database Setup](#database-setup)
  - [Seed RBAC Data](#seed-rbac-data)
  - [Run the Server](#run-the-server)
- [Authentication](#authentication)
- [RBAC — Roles & Permissions](#rbac--roles--permissions)
- [API Endpoints](#api-endpoints)
  - [Auth](#auth)
  - [Companies](#companies)
  - [Tickets](#tickets)
  - [SLAs](#slas)
- [SLA Breach Logic](#sla-breach-logic)
- [Contributing](#contributing)

---

## Features

- **Multi-tenant architecture** — data is scoped per company
- **JWT authentication** with access/refresh tokens and token blacklisting on logout
- **Role-Based Access Control (RBAC)** — SuperAdmin, Admin, Manager, Agent, User
- **Ticket management** — create, list, update status, delete, with priority levels
- **SLA configuration per company and priority** — response & resolution time tracking
- **Automatic SLA breach detection** — flags tickets when response/resolution deadlines are missed
- **Ticket event log** — immutable audit trail of all ticket activity
- **Hierarchical user creation** — roles can only create users at or below their own level

---

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | Django 6.0, Django REST Framework |
| Auth | `djangorestframework-simplejwt` |
| Database | PostgreSQL (`psycopg2-binary`) |
| Cache / Queue | Redis |
| Config | `python-dotenv` |
| Python | 3.x |

---

## Project Structure

```
Analytics_platform/
├── Analytics_platform/         # Django project config
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── accounts/                   # Users, Roles, Permissions, RBAC
│   ├── models.py               # User, Role, Permission models
│   ├── views.py                # Register, Login, Logout, CreateUser
│   ├── serializers.py
│   ├── rbac_config.py          # Role-permission mapping seed data
│   ├── services/
│   │   └── rbac_service.py
│   └── management/commands/
│       └── seed_rbac.py        # Management command to seed roles/permissions
│
├── companies/                  # Company management
│   ├── models.py               # Companies model
│   └── views.py
│
├── tickets/                    # Ticket lifecycle management
│   ├── models.py               # Ticket, TicketEvent models
│   ├── views.py
│   ├── services/
│   │   └── ticket_service.py   # Business logic: create, list, update, delete
│   └── migrations/
│
├── slas/                       # SLA configuration and breach tracking
│   ├── models.py               # SLA model (per company + priority)
│   ├── views.py
│   ├── services/
│   │   └── sla_service.py
│   └── migrations/
│
├── .env                        # Environment variables (not committed)
├── manage.py
└── requirement.txt
```

---

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL
- Redis

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/analytics-platform.git
cd analytics-platform/Analytics_platform

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirement.txt
```

### Environment Variables

Create a `.env` file in the project root (same level as `manage.py`):

```env
SECRET_KEY=your-django-secret-key

DATABASE_ENGINE=django.db.backends.postgresql
DATABASE_NAME=Analytics_platform
DATABASE_USER=postgres
DATABASE_PASSWORD=your-db-password
DATABASE_HOST=localhost
DATABASE_PORT=5432
```

### Database Setup

```bash
python manage.py makemigrations
python manage.py migrate
```

### Seed RBAC Data

This command creates all roles (SuperAdmin, Admin, Manager, Agent, User) and their associated permissions:

```bash
python manage.py seed_rbac
```

> Run this **before** creating any users. User creation depends on roles existing in the database.

### Create a Superuser

```bash
python manage.py createsuperuser
```

> The superuser must be assigned the `SuperAdmin` role (created by `seed_rbac`) to have full platform access.

### Run the Server

```bash
python manage.py runserver
```

---

## Authentication

The platform uses **JWT** (JSON Web Tokens) via `djangorestframework-simplejwt`.

| Token | Lifetime |
|---|---|
| Access Token | 80 minutes |
| Refresh Token | 7 days |

Include the access token in all authenticated requests:

```
Authorization: Bearer <access_token>
```

---

## RBAC — Roles & Permissions

### Role Hierarchy

| Role | Scope | Can Create |
|---|---|---|
| `SuperAdmin` | Platform-wide | Admin |
| `Admin` | Company-wide | Admin, Manager, Agent |
| `Manager` | Company-wide | Agent |
| `Agent` | Own tickets | — |
| `User` | View only | — |

### Permissions

| Permission | Description |
|---|---|
| `CREATE_TICKET` | Create a new ticket |
| `UPDATE_TICKET` | Edit ticket details |
| `ASSIGN_TICKET` | Assign ticket to an agent |
| `CHANGE_STATUS` | Change ticket status |
| `VIEW_OWN_TICKETS` | View tickets created by/assigned to self |
| `VIEW_ALL_TICKETS` | View all tickets in the company |
| `VIEW_ANALYTICS` | Access analytics data |
| `CONFIGURE_SLA` | Create or edit SLA policies |
| `MANAGE_USERS` | Create and manage users |
| `MANAGE_ROLES` | Manage role assignments |
| `MANAGE_COMPANY` | Manage company settings |

---

## API Endpoints

### Auth

| Method | URL | Description | Auth Required |
|---|---|---|---|
| `POST` | `/accounts/api/auth/register/` | Self-register as a `User` for a company | No |
| `POST` | `/accounts/api/auth/login/` | Login, returns JWT access + refresh tokens | No |
| `POST` | `/accounts/api/token/refresh/` | Refresh access token | No |
| `POST` | `/accounts/api/auth/logout/` | Blacklist refresh token | Yes |
| `POST` | `/accounts/api/auth/create-user/` | Create a user with a specific role (hierarchical) | Yes |

**Register**
```json
POST /accounts/api/auth/register/
{
  "email": "user@example.com",
  "password": "securepassword",
  "company_id": 1
}
```

**Login**
```json
POST /accounts/api/auth/login/
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Create User** (Admin / Manager / SuperAdmin only)
```json
POST /accounts/api/auth/create-user/
{
  "email": "agent@example.com",
  "password": "securepassword",
  "role": "Agent",
  "company_id": 1        // Required only for SuperAdmin
}
```

---

### Companies

| Method | URL | Description | Auth Required |
|---|---|---|---|
| `GET` | `/companies/` | List companies | Yes |
| `POST` | `/companies/` | Create a company | Yes |

---

### Tickets

| Method | URL | Description | Permission Required |
|---|---|---|---|
| `GET` | `/tickets/` | List all tickets for the user's company | `VIEW_ALL_TICKETS` or `VIEW_OWN_TICKETS` |
| `POST` | `/tickets/` | Create a new ticket | `CREATE_TICKET` |
| `PATCH` | `/tickets/?id=<ticket_id>` | Update ticket status | `CHANGE_STATUS` or `UPDATE_TICKET` |
| `DELETE` | `/tickets/?id=<ticket_id>` | Delete a ticket | `UPDATE_TICKET` |

**Create Ticket**
```json
POST /tickets/
{
  "priority": "HIGH",       // LOW | MEDIUM | HIGH | CRITICAL
  "branch": "North Region"  // optional
}
```

**Update Status**
```json
PATCH /tickets/?id=5
{
  "status": "IN_PROGRESS"   // OPEN | IN_PROGRESS | RESOLVED | CLOSED
}
```

#### Ticket Priorities

`LOW` · `MEDIUM` · `HIGH` · `CRITICAL`

#### Ticket Statuses

`OPEN` · `IN_PROGRESS` · `RESOLVED` · `CLOSED`

---

### SLAs

| Method | URL | Description | Permission Required |
|---|---|---|---|
| `GET` | `/slas/` | List SLAs for the company | `CONFIGURE_SLA` |
| `POST` | `/slas/` | Create or update an SLA policy | `CONFIGURE_SLA` |
| `PATCH` | `/slas/` | Partially update an SLA policy | `CONFIGURE_SLA` |

> SuperAdmin can pass `?company_id=<id>` to manage SLAs for any company.

**Create / Update SLA**
```json
POST /slas/
{
  "priority": "HIGH",
  "response_time": 60,      // minutes to first response
  "resolution_time": 480    // minutes to resolve
}
```

---

## SLA Breach Logic

When a ticket is created, the platform checks for an active SLA policy matching the ticket's priority and company. If found, it sets:

- `response_due_at` — deadline for the first agent response
- `resolution_due_at` — deadline for ticket resolution

The fields `is_response_breached` and `is_resolution_breached` are automatically set to `true` when the respective deadlines are missed.

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m "feat: describe your change"`
4. Push the branch: `git push origin feature/your-feature-name`
5. Open a Pull Request

Please make sure all existing tests pass before submitting a PR.

```bash
python manage.py test
```
