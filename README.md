# PennyWise - Personal Expense & Budget Tracker

## Distinctiveness and Complexity

### Distinctiveness
PennyWise is a personal finance management and budgeting web application. It is fundamentally distinct from all previous assignments in CS50's Web Programming with Python and JavaScript:
- **Distinction from Project 1 (Wiki):** Rather than serving and editing Markdown-rendered encyclopedia entries, PennyWise is a data-driven numerical application with dynamic relational aggregation, budget calculations, and real-time visual charts.
- **Distinction from Project 2 (Commerce):** PennyWise is not an e-commerce or auction marketplace. It contains no bids, listings, comments on lots, or shopping carts. Instead, it provides private double-entry-style cash-flow tracking (Income vs. Expense) with per-user monthly category budgets.
- **Distinction from Project 3 (Mail):** It is not an email client or messaging platform. Client-server communications focus on serialized financial metrics, asynchronous transaction entries, and JSON aggregation payloads rather than inbox/sent/archive views.
- **Distinction from Project 4 (Network):** PennyWise strictly avoids any social networking paradigms. There are no followers, following feeds, profile pages, or social likes. All data belongs strictly to the authenticated user with explicit model-level and view-level privacy constraints.

### Complexity
The technical complexity of PennyWise is demonstrated across both backend architecture and frontend asynchronous interactivity:
1. **Relational Database Design & Constraints:** The project defines a custom `User` model, a `Category` model with a database-level `unique_together` constraint on `(user, name)`, and a `Transaction` model supporting positive decimal validation, cascading deletions, and null-on-delete semantics for categorized items.
2. **Backend Aggregation Engine:** Rather than client-side summation, Django's ORM aggregation framework (`Sum`) computes income, expense, net savings, and category-level budget utilization on the server, filtered by dynamic month/year queries.
3. **Interactive Visual Reporting (Chart.js):** Client-side JavaScript binds with the Chart.js library to render a dynamic doughnut chart visualizing expense allocations. The chart adapts live to additions and deletions without full-page reloads.
4. **Real-time Budget Consumption Monitor:** JavaScript calculates and renders color-coded progress bars (green under 80%, warning yellow between 80-100%, danger red for over-budget) reflecting remaining category limits.
5. **RESTful Asynchronous CRUD:** All operations (filtering by date period, adding transactions, creating categories, and deleting transactions) interact with custom JSON endpoints via `fetch` utilizing proper HTTP methods (`GET`, `POST`, `DELETE`) with CSRF protection.
6. **Responsive Layout:** Structured using Bootstrap 5 grid systems and media queries, tested for usability across mobile, tablet, and desktop screens.

---

## File Structure & Descriptions
- `manage.py`: Django entrypoint for command-line administrative tasks.
- `requirements.txt`: Python package dependencies (`Django`).
- `capstone/`: Project configuration package containing:
  - `settings.py`: Configured with custom `AUTH_USER_MODEL = 'tracker.User'`, template dirs, static files, and security middleware.
  - `urls.py`: Main URL routing including Django admin and delegation to `tracker.urls`.
  - `wsgi.py` and `asgi.py`: Production application entrypoints.
- `tracker/models.py`: Database models: `User`, `Category` (with monthly budget and color attributes), and `Transaction` (typed as income or expense with Decimal amounts).
- `tracker/views.py`: Authentication controllers (`login_view`, `register_view`, `logout_view`) and JSON REST API handlers (`api_summary`, `api_transactions`, `api_transaction_detail`, `api_categories`).
- `tracker/forms.py`: Django forms validating registration passwords and login credentials.
- `tracker/urls.py`: URL patterns routing views and API endpoints.
- `tracker/admin.py`: Administration interfaces for managing users, categories, and transactions.
- `tracker/apps.py`: Tracker application configuration.
- `tracker/migrations/0001_initial.py`: Initial migration initializing `User`, `Category`, and `Transaction` tables.
- `templates/tracker/layout.html`: Base template containing navigation bar, footer, Bootstrap 5 CDN, and Chart.js integration.
- `templates/tracker/index.html`: Authenticated user dashboard containing KPI summary cards, transaction form, dynamic transaction table, and chart container.
- `templates/tracker/login.html` & `register.html`: Secure authentication forms.
- `static/tracker/css/style.css`: Custom CSS styling for KPI cards, budget bars, and layout enhancements.
- `static/tracker/js/dashboard.js`: Frontend application logic executing `fetch` calls, CSRF header handling, Chart.js lifecycle management, and DOM updates.

---

## How to Run the Application
1. Open a terminal (PowerShell, Command Prompt, or bash) and enter the project directory:
```bash
   cd final_project
   
