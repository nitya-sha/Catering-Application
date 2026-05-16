# Sri Caterers — Software Engineering Project
> Catering That Cares | Team 11 — Software Engineering Jan 2026

A catering management web application built with Vue 3 and Tailwind CSS, supporting customer and admin workflows.

---
## Team Members

- PRASANNA PHANINDRAN S (22f1000322)
- NITYA SHARMA (23f3003687)
- RITWIK TRIVEDI (22f1000120)
- VIJAYAKUMAR K (21f1004356)



## Overview

The app supports:
- Customer registration and login
- Browsing catering menu and snacks catalog
- Creating catering estimates through a 6-step flow
- Placing snack requests
- Tracking customer orders in a personal dashboard
- Managing all requests in an admin dashboard
- Viewing analytics and printing invoices

The current implementation is frontend-first and uses `localStorage` for auth/session and order persistence.

---

## Tech Stack

- **Framework:** Vue 3 (Composition API)
- **Routing:** Vue Router
- **Build Tool:** Vite
- **Styling:** Tailwind CSS (with PostCSS)
- **Charts:** Chart.js (admin analytics)

---

## Repository Structure

```text
Software-Engineering-Jan-2026/
|-- README.md
|-- LICENSE
`-- frontend/
    |-- package.json
    |-- index.html
    |-- public/
    `-- src/
        |-- App.vue
        |-- main.js
        |-- router/index.js
        |-- components/
        |   |-- Navbar.vue
        |   |-- AnalyticsPanel.vue
        |   `-- InvoicePanel.vue
        |-- composables/
        |   |-- useAuth.js
        |   `-- useOrders.js
        |-- data/data.json
        `-- views/
            |-- Home.vue
            |-- Login.vue
            |-- Register.vue
            |-- GetEstimate.vue
            |-- Menu.vue
            |-- Snacks.vue
            |-- MyOrders.vue
            `-- AdminDashboard.vue
```

---

## Getting Started

### Prerequisites

Make sure you have the following installed:

| Tool    | Version         | Check command   |
|---------|-----------------|-----------------|
| Node.js | 20+ recommended | `node -v`       |
| npm     | comes with Node | `npm -v`        |
| Git     | any             | `git --version` |

### Run Locally

```bash
cd frontend
npm install
npm run dev
```

Then open the local URL shown by Vite (usually `http://localhost:5173`).

### Build for Production

```bash
cd frontend
npm run build
npm run preview
```

---

## Application Routes

| Route                | Page                        | Access         |
|----------------------|-----------------------------|----------------|
| `/`                  | Home                        | Public         |
| `/login`             | Login                       | Public         |
| `/register`          | Register                    | Public         |
| `/estimate`          | Catering Estimate (6 steps) | Public         |
| `/menu`              | Menu & Pricing              | Public         |
| `/snacks`            | Snacks & Sweets             | Public         |
| `/my-orders`         | Customer Dashboard          | Customer only  |
| `/admin/dashboard`   | Admin Dashboard             | Admin only     |

Compatibility redirects:
- `/customize-menu` → `/menu`
- `/admin/login` → `/login`

---

## Demo Credentials

| Role     | Email                | Password  |
|----------|----------------------|-----------|
| Admin    | admin@vrgroup.in     | admin123  |
| Customer | Register at `/register` | —      |

Admin credentials are defined in `frontend/src/composables/useAuth.js`.

---

## Data and Persistence

The app stores data in browser `localStorage`:

| Key                   | Description                        |
|-----------------------|------------------------------------|
| `sricaterers_users`   | Registered customer accounts       |
| `sricaterers_session` | Active session                     |
| `sricaterers_orders`  | Created and updated orders         |
| `adminAuth`           | Admin login marker                 |

Seed data is loaded from `frontend/src/data/data.json` when no saved orders exist.

---

## Snacks API Integration

`Snacks.vue` posts snack requests to:
- `VITE_SNACK_ORDER_API` (if defined), otherwise `/api/snack-orders`

If the API call fails, the app falls back to saving the order locally so the user flow still works.

---

## Current Limitations

- No backend authentication or database yet
- Admin and customer auth are demo/local-only
- Order, invoice, and analytics data is browser-local
- API integration is partial (snacks request endpoint is optional)
- Availability check always confirms available (real check requires backend)
- Payment integration (Razorpay) planned for backend phase

---

## Suggested Next Milestones

1. Add a backend service and persistent database
2. Replace demo auth with secure JWT/session-based auth
3. Move order and analytics logic to server APIs
4. Add payment gateway integration (Razorpay)
5. Add automated tests
6. Add deployment configuration (environment-based builds)

---

## License

See `LICENSE` for details.