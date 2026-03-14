from flask import Flask, render_template, request, flash, redirect, url_for, session
from flask_mysqldb import MySQL
import os
import random
from datetime import date
from functools import wraps


app = Flask(__name__)

# Use an environment variable for production; this fallback is only for local development.
app.config["SECRET_KEY"] = os.environ.get("NAZARA_SECRET_KEY", "change-this-secret-in-production")

# MySQL configuration for Nazara MIS.
# In local development you can keep the password blank if your MySQL allows it.
# Alternatively, set it to "password" and update before deploying anywhere outside your machine.
app.config["MYSQL_HOST"] = "localhost"
app.config["MYSQL_USER"] = "root"
app.config["MYSQL_PASSWORD"] = "W7301@jqir#"  # or "password" for local setups; never commit real credentials
app.config["MYSQL_DB"] = "nazara_enterprise_db"
app.config["MYSQL_CURSORCLASS"] = "DictCursor"

mysql = MySQL(app)


def login_required(view_func):
    """
    Decorator to enforce that a user is authenticated via Flask session
    before accessing a protected view.
    """
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("loggedin"):
            # Optionally keep track of where the user was headed.
            return redirect(url_for("login", next=request.path))
        return view_func(*args, **kwargs)

    return wrapped_view


@app.route("/")
@login_required
def dashboard():
    """
    Strategic dashboard: high-level KPIs for leadership with revenue and active user distribution charts.
    Uses backend-provided dummy data so the view is populated even without a database.
    """
    revenue = {
        "labels": ["Kiddopia", "World Cricket Championship", "NODWIN eSports", "SportsKeeda", "Other"],
        "values": [120, 95, 80, 45, 25],  # INR Crores – illustrative only
    }

    active_users = {
        "labels": ["Kiddopia", "World Cricket Championship", "NODWIN eSports"],
        "values": [2.4, 1.8, 0.9],  # Millions of MAUs – illustrative only
    }

    kpis = {
        "arpu": 410,  # Average Revenue Per User (₹ / year)
        "cac": 190,  # Customer Acquisition Cost (₹)
        "ltv": 2100,  # Lifetime Value (₹)
        "paying_conversion": 6.5,  # %
        "churn": 3.2,  # %
    }

    return render_template(
        "dashboard.html",
        revenue_labels=revenue["labels"],
        revenue_values=revenue["values"],
        user_segments=active_users["labels"],
        user_counts=active_users["values"],
        kpis=kpis,
    )


@app.route("/analytics", methods=["GET", "POST"])
@login_required
def analytics():
    if request.method == "POST":
        try:
            cur = mysql.connection.cursor()
            last_active = date.today()
            d30 = random.randint(75, 95)
            d90 = random.randint(60, 85)
            ltv = random.randint(1500, 4500)

            cur.execute(
                """
                INSERT INTO unified_user_profiles 
                (full_name, email, region, kiddopia_id, wcc_id, primary_product, last_active, d30_retention, d90_retention, ltv)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (request.form.get("full_name"), request.form.get("email"), request.form.get("region"),
                 request.form.get("kiddopia_id"), request.form.get("wcc_id"), request.form.get("primary_product"),
                 last_active, d30, d90, ltv)
            )
            mysql.connection.commit()
            cur.close()
            flash("New User Profile saved to database dynamically!", "success")
            return redirect(url_for('analytics'))
        except Exception as e:
            print(f"DATABASE INSERT ERROR: {e}")
            flash("Failed to save to database. Check terminal.", "danger")

    users = []
    retention_summary = {"cohort_month": "Mar 2026", "d30": 0, "d60": 0, "d90": 0}

    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT 
                CONCAT('NZR-', LPAD(nazara_id, 3, '0')) AS nazara_id,
                full_name,
                region,
                COALESCE(kiddopia_id, '-') AS kiddopia_id,
                COALESCE(wcc_id, '-') AS wcc_id,
                primary_product,
                last_active,
                d30_retention AS retention_30d,
                d90_retention AS retention_90d,
                ltv,
                ROUND(ltv / 8) AS arpu
            FROM unified_user_profiles
            ORDER BY nazara_id DESC
        """)
        users = cur.fetchall()
        cur.close()

        if users:
            avg_d30 = int(sum(u['retention_30d'] for u in users if u['retention_30d']) / len(users))
            avg_d90 = int(sum(u['retention_90d'] for u in users if u['retention_90d']) / len(users))
            retention_summary["d30"] = avg_d30
            retention_summary["d60"] = avg_d30 - 9
            retention_summary["d90"] = avg_d90

    except Exception as e:
        print(f"DATABASE SELECT ERROR: {e}")

    return render_template("analytics.html", users=users, retention_summary=retention_summary)


@app.route("/esports")
@login_required
def esports():
    """
    NODWIN eSports performance view: events, registrations, engagement and sponsorship ROI.
    """
    events = [
        {
            "name": "BGMI Pro Series 2026",
            "game": "BGMI",
            "region": "India",
            "registrations": 42000,
            "peak_concurrency": 210000,
            "sponsorship_revenue": 12.5,
            "roi": 164,
            "status": "Completed",
        },
        {
            "name": "Valorant Showdown MENA",
            "game": "Valorant",
            "region": "Middle East",
            "registrations": 18000,
            "peak_concurrency": 92000,
            "sponsorship_revenue": 6.1,
            "roi": 138,
            "status": "Completed",
        },
        {
            "name": "College Esports Cup",
            "game": "Multi-title",
            "region": "India",
            "registrations": 32000,
            "peak_concurrency": 87000,
            "sponsorship_revenue": 4.2,
            "roi": 121,
            "status": "In-Progress",
        },
        {
            "name": "Global Mobile Masters",
            "game": "Mobile esports",
            "region": "Global",
            "registrations": 56000,
            "peak_concurrency": 260000,
            "sponsorship_revenue": 18.3,
            "roi": 172,
            "status": "Planned",
        },
    ]

    aggregates = {
        "total_registrations": sum(e["registrations"] for e in events),
        "avg_roi": round(sum(e["roi"] for e in events) / len(events), 1),
        "total_sponsorship_revenue": round(sum(e["sponsorship_revenue"] for e in events), 1),
    }

    return render_template("esports.html", events=events, aggregates=aggregates)


@app.route("/compliance")
@login_required
def compliance():
    """
    Acquisition & Compliance cockpit for evaluating target companies and generating BRSR-style views.
    """
    targets = [
        {
            "company_name": "PlayVerse Studios",
            "sector": "Casual Gaming",
            "revenue_crore": 155,
            "ebitda_margin": 24,
            "net_debt_to_ebitda": 0.8,
            "compliance_score": 87,
            "risk_band": "Low",
        },
        {
            "company_name": "EduJoy Kids",
            "sector": "EdTech Gaming",
            "revenue_crore": 92,
            "ebitda_margin": 18,
            "net_debt_to_ebitda": 1.4,
            "compliance_score": 79,
            "risk_band": "Medium",
        },
        {
            "company_name": "MetaPlay Interactive",
            "sector": "Web3 / Metaverse",
            "revenue_crore": 48,
            "ebitda_margin": 9,
            "net_debt_to_ebitda": 2.3,
            "compliance_score": 68,
            "risk_band": "High",
        },
        {
            "company_name": "SportsFan eArena",
            "sector": "Sports Media & Esports",
            "revenue_crore": 130,
            "ebitda_margin": 21,
            "net_debt_to_ebitda": 1.1,
            "compliance_score": 83,
            "risk_band": "Low",
        },
    ]

    summary = {
        "pipeline_value": sum(t["revenue_crore"] for t in targets),
        "avg_compliance_score": round(sum(t["compliance_score"] for t in targets) / len(targets), 1),
        "high_risk_count": sum(1 for t in targets if t["risk_band"] == "High"),
    }

    return render_template("compliance.html", targets=targets, summary=summary)


@app.route("/login", methods=["GET", "POST"])
def login():
    """
    Login screen for MIS administrators. Authenticates against the `admin_users` table.
    Expects that passwords are stored as secure hashes.
    """
    if session.get("loggedin"):
        return redirect(url_for("dashboard"))

    error = None

    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""

        if not username or not password:
            error = "Please provide both username and password."
        else:
            try:
                cur = mysql.connection.cursor()
                # Expecting a table with columns: id, username, password
                cur.execute(
                    "SELECT id, username, password FROM admin_users WHERE username = %s LIMIT 1",
                    (username,),
                )
                user = cur.fetchone()
                cur.close()

                if user and user.get("password") == password:
                    session["loggedin"] = True
                    session["username"] = user.get("username")
                    flash(f"Welcome back, {user.get('username')}!", "success")
                    next_page = request.args.get("next") or url_for("dashboard")
                    return redirect(next_page)
                else:
                    error = "Invalid username or password."
            except Exception:
                app.logger.exception("Error while authenticating admin user")
                error = "Authentication service is temporarily unavailable. Please try again."

        if error:
            flash(error, "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    """
    Clear the authentication session and send the user back to the login screen.
    """
    session.pop("loggedin", None)
    session.pop("username", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    """
    Corporate registration endpoint for new MIS managers.
    Requires a valid secret corporate PIN before creating an account.
    """
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        password = request.form.get("password") or ""
        corporate_pin = (request.form.get("corporate_pin") or "").strip()

        if corporate_pin != "NAZARA2026":
            flash("Unauthorized: Invalid Corporate PIN", "danger")
            return redirect(url_for("register"))

        if not username or not password:
            flash("Username and password are required.", "warning")
            return redirect(url_for("register"))

        try:
            cur = mysql.connection.cursor()
            # Check if the username already exists
            cur.execute(
                "SELECT id FROM admin_users WHERE username = %s LIMIT 1",
                (username,),
            )
            existing = cur.fetchone()

            if existing:
                flash("Username already exists. Please choose a different one.", "warning")
                cur.close()
                return redirect(url_for("register"))

            # NOTE: For production, store a secure password hash instead of plain text.
            cur.execute(
                "INSERT INTO admin_users (username, password) VALUES (%s, %s)",
                (username, password),
            )
            mysql.connection.commit()
            cur.close()

            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
        except Exception:
            app.logger.exception("Error while registering new admin user")
            flash("Unable to create account at this time. Please try again.", "danger")
            return redirect(url_for("register"))

    return render_template("register.html")


@app.route("/analytics/add", methods=["POST"])
@login_required
def add_analytics_user():
    """
    Handle the Add New User Snapshot form by persisting a unified user profile
    into the `unified_user_profiles` table with generated retention and LTV metrics.
    """
    form = request.form
    full_name = (form.get("full_name") or "").strip()
    email = (form.get("email") or "").strip()
    region = (form.get("region") or "").strip()
    primary_product = (form.get("primary_product") or "").strip()
    kiddopia_id = (form.get("kiddopia_id") or "").strip() or None
    wcc_id = (form.get("wcc_id") or "").strip() or None

    if not full_name or not email or not region or not primary_product:
        flash("Please complete all required fields for the user snapshot.", "warning")
        return redirect(url_for("analytics"))

    # Generate realistic but illustrative metrics.
    retention_30d = random.randint(70, 95)
    retention_90d = random.randint(60, 85)
    ltv = random.randint(1000, 5000)
    arpu = random.randint(250, 600)

    try:
        cur = mysql.connection.cursor()
        cur.execute(
            """
            INSERT INTO unified_user_profiles
                (full_name, email, region, kiddopia_id, wcc_id, primary_product,
                 retention_30d, retention_90d, ltv, arpu)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                full_name,
                email,
                region,
                kiddopia_id,
                wcc_id,
                primary_product,
                retention_30d,
                retention_90d,
                ltv,
                arpu,
            ),
        )
        mysql.connection.commit()
        cur.close()
        flash("User snapshot added to analytics.", "success")
    except Exception:
        app.logger.exception("Failed to insert unified user snapshot")
        flash("Unable to add user snapshot. Please try again.", "danger")

    return redirect(url_for("analytics"))


if __name__ == "__main__":
    # For local development only. In production, use a WSGI server such as gunicorn or uWSGI.
    app.run(debug=True)