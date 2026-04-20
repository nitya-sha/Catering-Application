# Sri Caterers — Software Engineering Project
> Catering That Cares | Team 11 — Software Engineering Jan 2026

A full-stack catering and retail management web application, supporting customer and admin workflows for Sri Caterers.

---

## Overview

The app supports two business verticals:

**Catering (functions & events)**
- Customer registration, login, and account management
- Browsing catering functions and menu catalog
- Submitting and updating catering inquiries through a multi-step estimate flow
- 15-day advance booking rule enforced server-side
- Admin dashboard for managing leads, updating statuses, submitting estimations, and logging payments
- Menu versioning — admin can update a confirmed order's menu and all changes are tracked

**Retail (sweets & savouries)**
- Public product catalog (no login required)
- Cart checkout with delivery address and payment
- Customer order tracking dashboard with per-order detail view
- Admin backoffice: catalog management, walk-in orders, production batch grouping (Chef's List), order status updates, payment logging, and archiving
- Batch procurement tracking

**AI Agent**
- Admin-only chat interface backed by a Google ADK agent
- Tools for querying the database and performing follow-up questioning

---

## Tech Stack

| Layer    | Technology                                      |
|----------|-------------------------------------------------|
| Frontend | Vue 3 (Composition API), Vue Router, Vite       |
| Styling  | Tailwind CSS, PostCSS                           |
| Charts   | Chart.js                                        |
| Backend  | FastAPI (Python), Uvicorn                       |
| Database | SQLite (via `database.py` / `init_db.py`)       |
| Auth     | JWT (PyJWT), role-based (Visitor / Admin)       |
| AI Agent | Google ADK, LiteLLM                             |
| Testing  | pytest, httpx (FastAPI TestClient)              |
| API Spec | OpenAPI 3.0 (`backend/openapi.yaml`)            |

---

## Repository Structure

```text
Software-Engineering-Jan-2026/
├── README.md
├── LICENSE
├── frontend/
│   ├── package.json
│   ├── vite.config.js
│   ├── tailwind.config.js
│   ├── index.html
│   ├── public/
│   └── src/
│       ├── App.vue
│       ├── main.js
│       ├── router/index.js
│       ├── components/
│       │   ├── Navbar.vue
│       │   ├── AnalyticsPanel.vue
│       │   ├── InvoicePanel.vue
│       │   ├── MenuPanel.vue
│       │   └── SnacksCatalogPanel.vue
│       ├── composables/
│       │   ├── useAuth.js
│       │   ├── useMenu.js
│       │   ├── useOrders.js
│       │   └── useRetailCart.js
│       ├── data/data.json
│       └── views/
│           ├── Home.vue
│           ├── Login.vue
│           ├── Register.vue
│           ├── Menu.vue
│           ├── GetEstimate.vue
│           ├── MyOrders.vue
│           ├── Retail.vue
│           ├── RetailCheckout.vue
│           ├── RetailMyOrders.vue
│           ├── RetailOrderDetail.vue
│           ├── AdminDashboard.vue
│           ├── AdminRetailCatalog.vue
│           ├── AdminRetailOrders.vue
│           ├── AdminRetailProduction.vue
│           └── ChatView.vue
└── backend/
    ├── main.py
    ├── database.py
    ├── init_db.py
    ├── security.py
    ├── requirements.txt
    ├── openapi.yaml
    ├── routers/
    │   ├── auth.py
    │   ├── catering.py
    │   ├── retail.py
    │   └── agent_router.py
    ├── services/
    │   ├── auth_service.py
    │   ├── catering_service.py
    │   └── retail_service.py
    ├── agents/
    │   ├── config/model_config.py
    │   ├── orchestrator/admin_agent.py
    │   ├── runner/adk_runner.py
    │   ├── session/event_adapter.py
    │   ├── skills/
    │   └── tools/
    └── pytest_cases/
        ├── conftest.py
        ├── test_auth.py
        ├── test_catering.py
        └── test_retail.py
```

---

## Getting Started

### Prerequisites

| Tool       | Version       | Check command     |
|------------|---------------|-------------------|
| Node.js    | 20+           | `node -v`         |
| npm        | comes w/ Node | `npm -v`          |
| Python     | 3.10+         | `python --version`|
| pip        | comes w/ Py   | `pip --version`   |
| Git        | any           | `git --version`   |

### Backend

```bash
cd backend
pip install -r requirements.txt
python init_db.py       # creates and seeds sri_caterers.db
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open the local URL shown by Vite (usually `http://localhost:5173`).

### Build for Production

```bash
cd frontend
npm run build
npm run preview
```

---

## API Overview

The backend exposes three router groups. All endpoints are documented in [`backend/openapi.yaml`](backend/openapi.yaml) with User Story references.

| Router     | Prefix            | Auth required          |
|------------|-------------------|------------------------|
| Auth       | `/api/auth`       | Mixed (signup/login public) |
| Retail     | `/api/retail`     | Mixed (catalog public) |
| Catering   | `/api/catering`   | JWT required           |
| Agent      | `/api/agent`      | Admin JWT required     |

**Auth roles:** `Visitor` (registered customer) · `Admin`

JWT tokens are issued on signup/login and must be sent as `Authorization: Bearer <token>`.

---

## Application Routes

| Route                       | Page                         | Access        |
|-----------------------------|------------------------------|---------------|
| `/`                         | Home                         | Public        |
| `/login`                    | Login                        | Public        |
| `/register`                 | Register                     | Public        |
| `/menu`                     | Catering Menu & Pricing      | Public        |
| `/retail`                   | Retail Catalog               | Public        |
| `/estimate`                 | Catering Estimate (multi-step)| Auth required|
| `/retail/checkout`          | Retail Checkout              | Auth required |
| `/retail/my-orders/:id`     | Retail Order Detail          | Auth required |
| `/my-orders`                | Customer Dashboard (all orders)| Auth required|
| `/admin/dashboard`          | Admin Catering Dashboard     | Admin only    |
| `/admin/retail/catalog`     | Admin Retail Catalog         | Admin only    |
| `/admin/retail/orders`      | Admin Retail Orders          | Admin only    |
| `/admin/retail/production`  | Admin Production Batches     | Admin only    |
| `/chat`                     | AI Admin Chat                | Admin only    |

Redirects: `/customize-menu` → `/menu` · `/admin/login` → `/login`

---

## Running Tests

Tests use FastAPI's `TestClient` backed by the real SQLite database.

```bash
cd backend
pytest pytest_cases/ -v
```

95 test cases across three modules:

| Module             | Coverage                                                  |
|--------------------|-----------------------------------------------------------|
| `test_auth.py`     | Signup, login, profile update, password change, admin customer lookup |
| `test_catering.py` | Functions, catalog, inquiries, estimations, payments, menu versioning, order lifecycle, archiving |
| `test_retail.py`   | Public catalog, checkout, orders, admin catalog, walk-in, production batches, payments, status updates, archiving |

**Note:** The test suite resets catalog availability state via `setup_module` at the start of each retail test run, ensuring clean state across repeated runs.

---

## Database

SQLite database file: `backend/sri_caterers.db`  
Initialized and seeded by running `python init_db.py`.

Key tables:

| Table                    | Description                              |
|--------------------------|------------------------------------------|
| `USERS`                  | Registered users with hashed passwords  |
| `RETAIL_PRODUCTS_CATALOG`| Sweets & savouries product catalog      |
| `RETAIL_ORDERS`          | Customer retail orders                  |
| `RETAIL_ORDER_ITEMS`     | Line items per retail order             |
| `PRODUCTION_BATCHES`     | Admin-created production batch groups   |
| `SALES_LEADS`            | Catering inquiry leads                  |
| `CATERING_ORDERS`        | Confirmed catering orders               |
| `MENU_VERSIONS`          | Versioned menu history per catering order|
| `CATERING_FUNCTIONS`     | Function types available for catering   |
| `CATERING_CATALOG`       | Catering menu items with prices         |

---

## License

See `LICENSE` for details.
