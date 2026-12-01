# Smart Invoice & Inventory Management System

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django REST Framework](https://img.shields.io/badge/Django%20DRF-5.2-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-3.4-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

> **Live Demo:** [https://smart-invoice-demo.vercel.app](https://smart-invoice-demo.vercel.app) *(placeholder — replace with deployed frontend URL)*  
> **API Swagger Docs:** [https://smart-invoice-api.onrender.com/api/docs/](https://smart-invoice-api.onrender.com/api/docs/) *(placeholder — replace with deployed backend URL)*

---

## Project Overview & Problem Statement

Small and mid-sized retail or wholesale teams frequently struggle with **overselling out-of-stock products**, **manual spreadsheet billing**, and **fragmented invoice generation** without proper role boundaries between warehouse managers and point-of-sale staff.

**Smart Invoice & Inventory Management System** solves this with a full-stack, transactional architecture:
- Every checkout executes inside an **atomic database transaction** with row-level locking (`select_for_update`), preventing race conditions and negative inventory.
- **Role-Based Access Control (RBAC)** strictly separates `ADMIN` inventory management privileges from `STAFF` POS/billing operations.
- **Automated ReportLab PDF invoicing** produces downloadable, itemized sales invoices on demand.

---

## Key Features

- **Role-Based Access Control (JWT)**: Custom `User` model supporting `ADMIN` and `STAFF` roles with SimpleJWT access/refresh tokens (`IsAdminRole` and `IsAdminOrReadOnly` permissions).
- **Atomic Stock Deduction**: Order creation locks requested product rows in deterministic order inside `transaction.atomic()`, validates availability, snapshots unit prices, deducts inventory, and rolls back cleanly on insufficient stock.
- **Real-Time Low-Stock Alerts**: Computed `is_low_stock` status (`stock_quantity <= low_stock_threshold`), dedicated `/api/products/low-stock/` endpoint, and dashboard alert cards.
- **ReportLab PDF Invoicing**: Server-side PDF rendering via `GET /api/orders/<id>/invoice/` returning itemized invoices with `Content-Disposition` headers for instant browser downloads.
- **Modern React + TypeScript Frontend**: Responsive dashboard, searchable product table, interactive POS/Billing cart with stock guardrails, Day/Night theme toggle, and a one-click **Demo Guide** modal on the login screen.
- **Pytest Integration Suite**: Automated tests covering JWT auth, RBAC enforcement, low-stock filtering, atomic stock rollback, ReportLab PDF byte validation, and dashboard KPIs.

---

## Live Demo Credentials

When running locally or testing the live demo, use the **Demo Guide** modal on the Login page for one-click sign-in, or enter these seeded credentials:

| Role | Username | Password | Capabilities |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` | Full product CRUD, restocking, low-stock alerts, POS billing, PDF invoice download |
| **Staff** | `staff` | `staff123` | Read inventory, low-stock alerts, POS billing, PDF invoice download |

*(Seeded with 5 sample products including low-stock items so alerts appear immediately on the Dashboard.)*

---

## Architecture & Repository Layout

```text
smart-invoice-inventory/
├── backend/
│   ├── accounts/          # Custom User (ADMIN/STAFF), JWT endpoints & RBAC permissions
│   ├── inventory/         # Product CRUD, low-stock alerts, seed_demo command
│   ├── orders/            # Atomic order creation, ReportLab PDF generator, dashboard stats
│   ├── config/            # Environment-driven Django settings & URL routing
│   ├── tests/             # Pytest unit & integration test suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/           # Axios client with JWT refresh & PDF blob downloader
│   │   ├── components/    # Navbar, DemoGuideModal, ProductModal, Layout, ProtectedRoute
│   │   ├── context/       # AuthContext & Day/Night ThemeContext
│   │   └── pages/         # Login, Register, Dashboard, Products, POS/Billing, Orders
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml     # PostgreSQL 16 + Django/Gunicorn + Nginx React SPA
├── .env.example
└── .gitignore
```

---

## Setup & Running Locally

### Option 1: Docker Compose (Recommended — PostgreSQL + Django + Nginx)

1. **Clone the repository and configure environment variables:**
   ```bash
   git clone <your-repo-url>
   cd smart-invoice-inventory
   cp .env.example .env
   ```
   Update `DJANGO_SECRET_KEY` and `POSTGRES_PASSWORD` inside `.env`.

2. **Build and launch all services:**
   ```bash
   docker compose up --build
   ```

3. **Seed demo accounts & sample products (in a new terminal):**
   ```bash
   docker compose exec backend python manage.py seed_demo
   ```

4. **Access the app:**
   - **Frontend:** http://localhost:3000
   - **Backend API:** http://localhost:8000/api

---

### Option 2: Manual Local Setup (SQLite fallback or local PostgreSQL)

#### 1. Backend (`backend/`)
```bash
cd backend
python -m venv .venv

# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 0.0.0.0:8000
```
*(Without `POSTGRES_HOST` or `DATABASE_URL` set, Django automatically uses local SQLite for friction-free development.)*

#### 2. Frontend (`frontend/`)
```bash
cd frontend
npm install
npm run dev
```
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000/api

---

## Running Tests & Quality Checks

### Backend (`pytest`)
```bash
cd backend
pytest
```
Includes tests for:
- JWT registration, login, and unauthenticated rejection
- Role-based permissions (`ADMIN` write vs. `STAFF` read-only on products)
- Low-stock alert filtering
- Atomic stock deduction & rollback on insufficient inventory
- ReportLab PDF binary generation (`%PDF` header validation)
- Dashboard revenue and alert aggregation

### Frontend (`tsc` + Vite build)
```bash
cd frontend
npm run build
```

---

## Cloud Deployment Environment Variables

For production deployment (e.g., **Render / Railway / Fly.io** for Django + PostgreSQL, and **Vercel / Netlify** for React):

- **Backend (`DJANGO_DEBUG=False`):**
  - `DJANGO_SECRET_KEY` — required long random string (startup fails fast if missing when `DJANGO_DEBUG=False`)
  - `DATABASE_URL` — PostgreSQL connection URI (or `POSTGRES_HOST`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_PORT`)
  - `DJANGO_ALLOWED_HOSTS` — comma-separated backend hostnames (e.g. `your-api.onrender.com`)
  - `CORS_ALLOWED_ORIGINS` — comma-separated frontend origins (e.g. `https://your-app.vercel.app`)
  - `CSRF_TRUSTED_ORIGINS` — comma-separated trusted HTTPS origins
- **Frontend:**
  - `VITE_API_URL` — deployed backend base URL (e.g. `https://your-api.onrender.com/api`)
