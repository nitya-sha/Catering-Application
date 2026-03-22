# Sri Caterers — Software Engineering Project
> Catering That Cares | Team 11 — Software Engineering Jan 2026

A full-stack catering management web application built with Vue.js and Tailwind CSS.

---

## 📋 Prerequisites

Make sure you have the following installed on your machine before running the project:

- [Node.js](https://nodejs.org/) (version 18 or above)
- npm (comes with Node.js)
- Git

To verify, run:
```bash
node -v
npm -v
git --version
```

---

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/THEPETTA/Software-Engineering-Jan-2026.git
```

### 2. Navigate to the project folder
```bash
cd Software-Engineering-Jan-2026
```

### 3. Navigate to the frontend folder
```bash
cd frontend
```

### 4. Install dependencies
```bash
npm install
```

### 5. Run the development server
```bash
npm run dev
```

### 6. Open in browser
Visit `http://localhost:5173` in your browser.

---

## 🔑 Demo Credentials

| Role    | Login               | Password  |
|---------|---------------------|-----------|
| Admin   | admin@vrgroup.in    | admin123  |
| Customer| Register a new account at `/register` | — |

---

## 📁 Project Structure

```
Software-Engineering-Jan-2026/
└── frontend/
    ├── public/          # Static assets (images)
    ├── src/
    │   ├── assets/      # Icons and fonts
    │   ├── components/  # Reusable components (Navbar, AnalyticsPanel, InvoicePanel)
    │   ├── composables/ # Shared logic (useOrders.js, useAuth.js)
    │   ├── data/        # Seed data (data.json)
    │   ├── router/      # Vue Router (index.js)
    │   └── views/       # Pages (Home, Login, Register, GetEstimate, Menu, snacks, MyOrders, AdminDashboard)
    ├── package.json
    └── vite.config.js
```

---

## 📄 Pages & Routes

| Route               | Page                  | Access        |
|---------------------|-----------------------|---------------|
| `/`                 | Home                  | Public        |
| `/login`            | Login                 | Public        |
| `/register`         | Register              | Public        |
| `/estimate`         | Get Estimate          | Public        |
| `/menu`             | Menu / Customize Menu | Public       |
| `/snacks`           | Snacks & Sweets       | Public        |
| `/my-orders`        | My Orders             | Customer only |
| `/admin/dashboard`  | Admin Dashboard       | Admin only    |

---

## 🛠️ Tech Stack

- **Framework:** Vue.js 3 (Composition API)
- **Styling:** Tailwind CSS
- **Charts:** Chart.js
- **Routing:** Vue Router
- **Build Tool:** Vite
- **Data Storage:** localStorage (temporary — to be replaced with backend)

---

## ⚠️ Notes

- All data is currently stored in the browser's **localStorage**. Clearing browser data will reset orders back to the 6 seed orders in `data.json`.
- Payment integration (Razorpay) and real availability checking are planned for the backend phase.
- Each team member's browser will have their own local data.

---

## 👥 Team 11

Software Engineering Jan 2026 — IITM