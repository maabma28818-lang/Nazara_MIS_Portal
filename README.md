## Nazara Enterprise MIS – Flask + MySQL

This project is a Management Information System (MIS) for Nazara Technologies, built with **Flask**, **MySQL (flask-mysqldb)**, **Bootstrap 5**, **Chart.js**, and **Jinja2** templates.

### 1. Project Structure

- `app.py` – Flask application, route definitions and MySQL configuration
- `templates/layout.html` – Base layout with fixed left sidebar and red & white theme
- `templates/dashboard.html` – Strategic dashboard with Chart.js revenue and active user charts
- `templates/analytics.html` – Unified user analytics, table + user form
- `templates/esports.html` – NODWIN eSports portfolio and ROI table
- `templates/compliance.html` – Acquisition & compliance cockpit with BRSR button
- `static/style.css` – Global red & white corporate styling
- `static/script.js` – Client-side enhancements (form validation, BRSR toast)
- `requirements.txt` – Python dependencies

### 2. Setup & Installation

1. **Create and activate a virtual environment (recommended)**:

```bash
python -m venv .venv
.venv\Scripts\activate  # on Windows
```

2. **Install dependencies**:

```bash
pip install -r requirements.txt
```

3. **Configure MySQL**:

- Create the database:

```sql
CREATE DATABASE nazara_enterprise_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

- Optionally create a table for unified user profiles (used by `/analytics`):

```sql
USE nazara_enterprise_db;

CREATE TABLE unified_user_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    region VARCHAR(100) NOT NULL,
    kiddopia_id VARCHAR(100) NULL,
    wcc_id VARCHAR(100) NULL,
    primary_product VARCHAR(100) NOT NULL,
    retention_30d DECIMAL(5,2) DEFAULT 0,
    retention_90d DECIMAL(5,2) DEFAULT 0,
    ltv DECIMAL(12,2) DEFAULT 0,
    arpu DECIMAL(12,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

4. **Configure credentials**:

- In `app.py` the connection uses:
  - `MYSQL_USER = "root"`
  - `MYSQL_PASSWORD = ""` (blank)
  - `MYSQL_DB = "nazara_enterprise_db"`
- If your local MySQL uses a password, change `MYSQL_PASSWORD` (e.g. to `"password"`) and ensure it matches your server configuration.

### 3. Running the Application

```bash
python app.py
```

The app will run on `http://127.0.0.1:5000/` by default.

### 4. Key Routes

- `/` – Strategic Dashboard with KPI cards and two Chart.js visuals:
  - Bar chart: total revenue by business unit
  - Pie chart: active users by franchise
- `/analytics` – Unified User Analytics:
  - Large Bootstrap table with unified user profiles
  - Form to submit a new user snapshot (writes to `unified_user_profiles` if the table exists)
- `/esports` – NODWIN eSports:
  - Portfolio table for events, registrations, viewership and sponsorship ROI
- `/compliance` – Acquisition & Compliance:
  - Financial/compliance table for target companies
  - **Generate BRSR Report** button (currently wired to a Bootstrap toast with a clear extension point for a reporting engine)

### 5. Notes

- All business figures are realistic but illustrative; connect them to your data warehouse or reporting layer for production use.
- The UI is deliberately constrained to a **strict red (#a30000) & white** theme, with deep red sidebars, headers and accents for a premium corporate feel.

