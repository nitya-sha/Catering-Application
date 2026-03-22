# Software-Engineering-Jan-2026

Software Engineering Jan 2026 project for Team 11.

This repository currently contains a Vue 3 + Vite frontend for a catering platform (Sri Caterers) with customer and admin workflows.

## Overview

The app supports:

- customer registration and login
- browsing catering menu and snacks catalog
- creating catering estimates through a multi-step flow
- placing snack requests
- tracking customer orders in a personal dashboard
- managing all requests in an admin dashboard
- viewing analytics and printing invoices

The current implementation is frontend-first and uses `localStorage` for auth/session and order persistence.

## Tech Stack

- Vue 3
- Vue Router
- Vite
- Tailwind CSS (with PostCSS)
- Chart.js (admin analytics)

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

## Getting Started

### Prerequisites

- Node.js 20+ (recommended for newer Vite versions)
- npm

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

## Application Routes

- `/` - Home
- `/login` - Login
- `/register` - Register
- `/estimate` - Catering estimate workflow
- `/menu` - Catering menu and pricing
- `/snacks` - Snacks and sweets ordering
- `/my-orders` - Customer dashboard (requires login)
- `/admin/dashboard` - Admin dashboard (requires admin session)

Compatibility redirects currently included:

- `/customize-menu` -> `/menu`
- `/admin/login` -> `/login`

## Demo Admin Credentials

- Email: `admin@vrgroup.in`
- Password: `admin123`

Defined in `frontend/src/composables/useAuth.js`.

## Data and Persistence

The app stores data in browser `localStorage`:

- `sricaterers_users` - registered customer accounts
- `sricaterers_session` - active session
- `sricaterers_orders` - created/updated orders
- `adminAuth` - admin login marker

Seed data is loaded from `frontend/src/data/data.json` when no saved orders exist.

## Snacks API Integration

`Snacks.vue` posts snack requests to:

- `VITE_SNACK_ORDER_API` (if defined), otherwise
- `/api/snack-orders`

If the API call fails, the app falls back to saving the order locally so the user flow still works.

## Current Scope and Limitations

- No backend authentication or database yet
- Admin and customer auth are demo/local-only
- Order/invoice/analytics data is browser-local
- API integration is partial (snacks request endpoint is optional)

## Team Notes

Suggested next milestones:

1. Add a backend service and persistent database.
2. Replace demo auth with secure JWT/session-based auth.
3. Move order and analytics logic to server APIs.
4. Add automated tests.
5. Add deployment configuration (environment-based builds).

## License

See `LICENSE` for details.

