from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
import os
from dotenv import load_dotenv
from datetime import date

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
def admin_required(view_function):
    @wraps(view_function)
    def check_admin(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.")
            return redirect(url_for("login"))

        if session.get("role") != "admin":
            flash("You are not authorized to access this page.")
            return redirect(url_for("login"))

        return view_function(*args, **kwargs)

    return check_admin


def get_db_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    return connection







@app.route("/")
def home():

    
    if "user_id" not in session:
        return redirect(url_for("login"))

   
    if session.get("role") == "user":
        return redirect(url_for("user_dashboard"))

   
    if session.get("role") != "admin":
        session.clear()
        return redirect(url_for("login"))

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        
        cursor.execute("""
            SELECT b.building_id, b.building_name, b.address,
                   b.total_floors, COUNT(u.unit_id)
            FROM buildings b
            LEFT JOIN units u ON b.building_id = u.building_id
            WHERE b.community_id = %s
            GROUP BY b.building_id, b.building_name,
                     b.address, b.total_floors
            ORDER BY b.building_id DESC
        """, (community_id,))
        buildings = cursor.fetchall()

        
        cursor.execute("""
            SELECT u.unit_id, u.building_id, u.unit_number,
                   u.resident_name, u.floor_number, u.normal_usage
            FROM units u
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
            ORDER BY u.unit_id DESC
        """, (community_id,))
        units = cursor.fetchall()

        
        cursor.execute("""
            SELECT m.*
            FROM meters m
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
            ORDER BY m.meter_id DESC
        """, (community_id,))
        meters = cursor.fetchall()

        
        cursor.execute("""
            SELECT r.*
            FROM readings r
            JOIN meters m ON r.meter_id = m.meter_id
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
            ORDER BY r.reading_id DESC
        """, (community_id,))
        readings = cursor.fetchall()

        
        cursor.execute("""
            SELECT a.*
            FROM leak_alerts a
            JOIN meters m ON a.meter_id = m.meter_id
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
            ORDER BY a.alert_id DESC
        """, (community_id,))
        leak_alerts = cursor.fetchall()

       
        cursor.execute("""
            SELECT a.alert_id,
                   m.meter_number,
                   a.alert_message,
                   a.alert_date,
                   a.alert_status
            FROM leak_alerts a
            JOIN meters m ON a.meter_id = m.meter_id
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
            ORDER BY a.alert_id DESC
            LIMIT 5
        """, (community_id,))
        recent_alerts = cursor.fetchall()

       
        cursor.execute("""
            SELECT threshold_percentage
            FROM settings
            WHERE community_id = %s
        """, (community_id,))
        threshold_result = cursor.fetchone()
        threshold = threshold_result[0] if threshold_result else 50

        
        cursor.execute("""
            SELECT t.*
            FROM tickets t
            JOIN meters m ON t.meter_id = m.meter_id
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
            ORDER BY t.ticket_id DESC
        """, (community_id,))
        tickets = cursor.fetchall()

        
        cursor.execute("""
            SELECT r.meter_id, r.reading_value, r.reading_date
            FROM readings r
            JOIN meters m ON r.meter_id = m.meter_id
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
            ORDER BY r.meter_id, r.reading_date, r.reading_id
        """, (community_id,))
        consumption_readings = cursor.fetchall()

       #calculation..
        previous_readings = {}

        total_consumption = 0
        daily_consumption = 0
        monthly_consumption = 0

        consumption_dates = set()
        today = date.today()

        for meter_id, reading_value, reading_date in consumption_readings:

            reading_value = float(reading_value)

            if meter_id in previous_readings:

                previous_value = previous_readings[meter_id]
                consumption = reading_value - previous_value

                if consumption >= 0:

                    total_consumption += consumption
                    consumption_dates.add(reading_date)

                   
                    if reading_date == today:
                        daily_consumption += consumption

                   
                    if (
                        reading_date.month == today.month
                        and reading_date.year == today.year
                    ):
                        monthly_consumption += consumption

            
            previous_readings[meter_id] = reading_value

       
        if consumption_dates:
            average_consumption = (
                total_consumption / len(consumption_dates)
            )
        else:
            average_consumption = 0

       

        cursor.execute("""
            SELECT COUNT(*)
            FROM buildings
            WHERE community_id = %s
        """, (community_id,))
        total_buildings = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM units u
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
        """, (community_id,))
        total_units = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM meters m
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
        """, (community_id,))
        total_meters = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM leak_alerts a
            JOIN meters m ON a.meter_id = m.meter_id
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
        """, (community_id,))
        total_alerts = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(*)
            FROM tickets t
            JOIN meters m ON t.meter_id = m.meter_id
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
            AND t.ticket_status = 'Open'
        """, (community_id,))
        total_tickets = cursor.fetchone()[0]

        return render_template(
            "index.html",
            buildings=buildings,
            units=units,
            meters=meters,
            readings=readings,
            leak_alerts=leak_alerts,
            threshold=threshold,
            tickets=tickets,
            total_buildings=total_buildings,
            total_units=total_units,
            total_meters=total_meters,
            total_consumption=total_consumption,
            total_alerts=total_alerts,
            total_tickets=total_tickets,
            recent_alerts=recent_alerts,
            daily_consumption=daily_consumption,
            monthly_consumption=monthly_consumption,
            average_consumption=average_consumption,
        )

    finally:
        cursor.close()
        connection.close()






@app.route("/register", methods=["GET", "POST"])
def register():
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        if request.method == "POST":
            resident_name = request.form.get("resident_name", "").strip()
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            community_id = request.form.get("community_id")
            building_id = request.form.get("building_id")
            unit_id = request.form.get("unit_id")

            if not all([
                resident_name, username, password,
                community_id, building_id, unit_id
            ]):
                flash("Please fill in all fields.")
            elif len(password) < 8:
                flash("Password must contain at least 8 characters.")
            else:
                cursor.execute("""
                    SELECT u.unit_id
                    FROM units u
                    JOIN buildings b
                        ON u.building_id = b.building_id
                    WHERE u.unit_id = %s
                      AND b.building_id = %s
                      AND b.community_id = %s
                      AND LOWER(TRIM(u.resident_name)) = LOWER(TRIM(%s))
                """, (
                    unit_id,
                    building_id,
                    community_id,
                    resident_name
                ))

                resident = cursor.fetchone()

                if not resident:
                    flash("Resident name or selected flat details are incorrect.")
                else:
                    cursor.execute("""
                        SELECT user_id
                        FROM users
                        WHERE username = %s
                    """, (username,))

                    existing_user = cursor.fetchone()

                    if existing_user:
                        flash("This username is already taken.")
                    else:
                        password_hash = generate_password_hash(password)

                        cursor.execute("""
                            INSERT INTO users
                            (username, password_hash, role,
                             community_id, building_id, unit_id,
                             account_status)
                            VALUES (%s, %s, 'user', %s, %s, %s, 'Pending')
                        """, (
                            username,
                            password_hash,
                            community_id,
                            building_id,
                            unit_id
                        ))

                        connection.commit()
                        flash("Registration successful. Wait for admin approval.")
                        return redirect(url_for("login"))

        cursor.execute("""
            SELECT community_id, community_name
            FROM communities
            ORDER BY community_name
        """)
        communities = cursor.fetchall()

        cursor.execute("""
            SELECT building_id, building_name
            FROM buildings
            ORDER BY building_name
        """)
        buildings = cursor.fetchall()

        cursor.execute("""
            SELECT unit_id, unit_number
            FROM units
            ORDER BY unit_number
        """)
        units = cursor.fetchall()

        return render_template(
            "register.html",
            communities=communities,
            buildings=buildings,
            units=units
        )

    finally:
        cursor.close()
        connection.close()


@app.route("/admin-register", methods=["GET", "POST"])
def admin_register():
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        if request.method == "POST":
            community_name = request.form.get("community_name", "").strip()
            community_address = request.form.get("community_address", "").strip()
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")
            setup_code = request.form.get("setup_code", "")

            if not all([
                community_name, community_address, username,
                password, confirm_password, setup_code
            ]):
                flash("Please fill in all fields.")

            elif setup_code != os.getenv("ADMIN_SETUP_CODE"):
                flash("Invalid admin setup code.")

            elif len(password) < 8:
                flash("Password must contain at least 8 characters.")

            elif password != confirm_password:
                flash("Passwords do not match.")

            else:
                cursor.execute("""
                    SELECT user_id
                    FROM users
                    WHERE username = %s
                """, (username,))

                existing_user = cursor.fetchone()

                if existing_user:
                    flash("This username is already taken.")

                else:
                    password_hash = generate_password_hash(password)

                    cursor.execute("""
                        INSERT INTO communities
                        (community_name, address)
                        VALUES (%s, %s)
                    """, (community_name, community_address))

                    community_id = cursor.lastrowid

                    cursor.execute("""
                        INSERT INTO users
                        (username, password_hash, role,
                         community_id, building_id, unit_id,
                         account_status)
                        VALUES (%s, %s, 'admin', %s, NULL, NULL, 'Active')
                    """, (
                        username,
                        password_hash,
                        community_id
                    ))

                    connection.commit()

                    flash("Admin registration successful. You can now log in.")
                    return redirect(url_for("login"))

        return render_template("admin_register.html")

    except Exception:
        connection.rollback()
        flash("Registration failed. Please check the details and try again.")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("admin_register"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        selected_role = request.form.get("role", "")

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        try:
            cursor.execute("""
                SELECT *
                FROM users
                WHERE username = %s
            """, (username,))

            user = cursor.fetchone()

            if not user:
                flash("Invalid username or password.")
                return redirect(url_for("login"))

            if user["role"] != selected_role:
                flash("Selected role does not match this account.")
                return redirect(url_for("login"))

            if not check_password_hash(user["password_hash"], password):
                flash("Invalid username or password.")
                return redirect(url_for("login"))

            if user["role"] == "user" and user["account_status"] != "Approved":
                flash("Your account is waiting for admin approval.")
                return redirect(url_for("login"))

            if user["role"] == "admin" and user["account_status"] != "Active":
                flash("This admin account is not active.")
                return redirect(url_for("login"))

            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            session["community_id"] = user["community_id"]
            session["building_id"] = user["building_id"]
            session["unit_id"] = user["unit_id"]

            if user["role"] == "admin":
                return redirect(url_for("home"))
            else:
                return redirect(url_for("user_dashboard"))

        finally:
            cursor.close()
            connection.close()

    return render_template("login.html")




@app.route("/user-dashboard")
def user_dashboard():

    if "user_id" not in session or session.get("role") != "user":
        flash("Please log in as a resident.")
        return redirect(url_for("login"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
       
        cursor.execute("""
            SELECT
                u.username,
                c.community_name,
                b.building_name,
                un.unit_number,
                m.meter_id,
                m.meter_number,
                (
                    SELECT r.reading_value
                    FROM readings r
                    WHERE r.meter_id = m.meter_id
                    ORDER BY r.reading_date DESC, r.reading_id DESC
                    LIMIT 1
                ) AS latest_reading
            FROM users u
            JOIN communities c
                ON u.community_id = c.community_id
            JOIN buildings b
                ON u.building_id = b.building_id
               AND b.community_id = u.community_id
            JOIN units un
                ON u.unit_id = un.unit_id
               AND un.building_id = b.building_id
            LEFT JOIN meters m
                ON m.unit_id = un.unit_id
            WHERE u.user_id = %s
              AND u.unit_id = %s
              AND u.role = 'user'
              AND u.account_status = 'Approved'
        """, (
            session["user_id"],
            session["unit_id"]
        ))

        resident = cursor.fetchone()

        if not resident:
            session.clear()
            flash("Your resident account could not be verified.")
            return redirect(url_for("login"))

        
        if resident["meter_id"]:

            cursor.execute("""
                SELECT reading_value, reading_date, reading_type, notes
                FROM readings
                WHERE meter_id = %s
                ORDER BY reading_date DESC, reading_id DESC
            """, (resident["meter_id"],))

            reading_history = cursor.fetchall()

            cursor.execute("""
                SELECT reading_value, reading_date
                FROM readings
                WHERE meter_id = %s
                ORDER BY reading_date ASC, reading_id ASC
            """, (resident["meter_id"],))

            consumption_readings = cursor.fetchall()

        else:
            reading_history = []
            consumption_readings = []

        
        if resident["meter_id"]:

            cursor.execute("""
                SELECT alert_message, alert_date, alert_status
                FROM leak_alerts
                WHERE meter_id = %s
                ORDER BY alert_date DESC
            """, (resident["meter_id"],))

            leak_alerts = cursor.fetchall()

        else:
            leak_alerts = []

        
        cursor.execute("""
            SELECT issue_description, request_status,
                   admin_notes, requested_at
            FROM leak_requests
            WHERE user_id = %s
            ORDER BY requested_at DESC
        """, (session["user_id"],))

        leak_requests = cursor.fetchall()

        
        daily_consumption = []

        for i in range(1, len(consumption_readings)):

            previous_reading = float(
                consumption_readings[i - 1]["reading_value"]
            )

            current_reading = float(
                consumption_readings[i]["reading_value"]
            )

            consumed = current_reading - previous_reading

            daily_consumption.append({
                "date": consumption_readings[i]["reading_date"],
                "consumption": consumed
            })

        
        from collections import defaultdict
        from datetime import date

        daily_totals = defaultdict(float)
        weekly_totals = defaultdict(float)
        monthly_totals = defaultdict(float)

        for item in daily_consumption:

            reading_date = item["date"]
            amount = item["consumption"]

            daily_totals[reading_date.strftime("%Y-%m-%d")] += amount

            year, week, _ = reading_date.isocalendar()
            weekly_totals[f"{year}-W{week:02d}"] += amount

            monthly_totals[reading_date.strftime("%Y-%m")] += amount

        
        today = date.today()
        current_year, current_week, _ = today.isocalendar()

        today_consumption = daily_totals.get(
            today.strftime("%Y-%m-%d"), 0
        )

        this_week_consumption = weekly_totals.get(
            f"{current_year}-W{current_week:02d}", 0
        )

        this_month_consumption = monthly_totals.get(
            today.strftime("%Y-%m"), 0
        )

        return render_template(
            "user_dashboard.html",
            username=resident["username"],
            community_name=resident["community_name"],
            building_name=resident["building_name"],
            unit_number=resident["unit_number"],
            meter_number=resident["meter_number"] or "Not installed",
            latest_reading=resident["latest_reading"] if resident["latest_reading"] is not None else "No readings yet",
            reading_history=reading_history,
            leak_alerts=leak_alerts,
            leak_requests=leak_requests,
            daily_totals=dict(daily_totals),
            weekly_totals=dict(weekly_totals),
            monthly_totals=dict(monthly_totals),
            today_consumption=today_consumption,
            this_week_consumption=this_week_consumption,
            this_month_consumption=this_month_consumption
        )

    finally:
        cursor.close()
        connection.close()


@app.route("/manage-residents")
@admin_required
def manage_residents():

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT
            u.user_id,
            u.username,
            u.account_status,
            un.resident_name,
            un.unit_number,
            b.building_name,
            c.community_name
        FROM users u
        JOIN units un ON u.unit_id = un.unit_id
        JOIN buildings b ON un.building_id = b.building_id
        JOIN communities c ON b.community_id = c.community_id
        WHERE u.role = 'user'
        AND u.community_id = %s
        AND u.account_status = 'Pending'
        ORDER BY u.created_at DESC
    """, (community_id,))

    residents = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "manage_residents.html",
        residents=residents
    )


@app.route("/manage-leak-requests")
@admin_required
def manage_leak_requests():

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT
                lr.request_id,
                lr.issue_description,
                lr.request_status,
                lr.admin_notes,
                lr.requested_at,
                u.username,
                un.resident_name,
                un.unit_number,
                b.building_name,
                m.meter_number
            FROM leak_requests lr
            JOIN users u ON lr.user_id = u.user_id
            JOIN meters m ON lr.meter_id = m.meter_id
            JOIN units un ON m.unit_id = un.unit_id
            JOIN buildings b ON un.building_id = b.building_id
            WHERE b.community_id = %s
            AND u.community_id = %s
            ORDER BY lr.requested_at DESC
        """, (community_id, community_id))

        requests = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    return render_template(
        "manage_leak_requests.html",
        requests=requests
    )


@app.route("/update-leak-request/<int:request_id>", methods=["POST"])
@admin_required
def update_leak_request(request_id):

    community_id = session["community_id"]

    status = request.form.get("status")
    admin_notes = request.form.get("admin_notes", "").strip()

    allowed_statuses = [
        "Approved",
        "Rejected",
        "In Progress",
        "Resolved"
    ]

    if status not in allowed_statuses:
        flash("Invalid request status.")
        return redirect(url_for("manage_leak_requests"))

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE leak_requests lr
            JOIN meters m ON lr.meter_id = m.meter_id
            JOIN units un ON m.unit_id = un.unit_id
            JOIN buildings b ON un.building_id = b.building_id
            SET lr.request_status = %s,
                lr.admin_notes = %s,
                lr.reviewed_at = NOW()
            WHERE lr.request_id = %s
            AND b.community_id = %s
        """, (
            status,
            admin_notes,
            request_id,
            community_id
        ))

        connection.commit()

        if cursor.rowcount > 0:
            flash("Leak request updated successfully.")
        else:
            flash("Leak request not found.")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("manage_leak_requests"))


@app.route("/update-resident-status/<int:user_id>", methods=["POST"])
@admin_required
def update_resident_status(user_id):

    community_id = session["community_id"]
    status = request.form.get("status")

    if status not in ["Approved", "Rejected"]:
        flash("Invalid account status.")
        return redirect(url_for("manage_residents"))

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            UPDATE users
            SET account_status = %s
            WHERE user_id = %s
            AND role = 'user'
            AND community_id = %s
            AND account_status = 'Pending'
        """, (status, user_id, community_id))

        connection.commit()

        if cursor.rowcount > 0:
            flash(f"Resident account {status.lower()} successfully.")
        else:
            flash("Pending resident account not found.")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("manage_residents"))


@app.route("/submit-leak-request", methods=["POST"])
def submit_leak_request():

    if "user_id" not in session or session.get("role") != "user":
        flash("Please log in as a resident.")
        return redirect(url_for("login"))

    issue_description = request.form.get("issue_description", "").strip()

    if not issue_description:
        flash("Please enter the leakage details.")
        return redirect(url_for("user_dashboard"))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        
        cursor.execute("""
            SELECT u.unit_id
            FROM users us
            JOIN units u ON us.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE us.user_id = %s
            AND us.unit_id = %s
            AND us.community_id = b.community_id
            AND us.role = 'user'
            AND us.account_status = 'Approved'
        """, (
            session["user_id"],
            session["unit_id"]
        ))

        resident = cursor.fetchone()

        if not resident:
            flash("Your resident account or flat assignment could not be verified.")
            return redirect(url_for("login"))


        cursor.execute("""
            SELECT meter_id
            FROM meters
            WHERE unit_id = %s
            LIMIT 1
        """, (resident["unit_id"],))

        meter = cursor.fetchone()

        if not meter:
            flash("No meter is assigned to your flat.")
            return redirect(url_for("user_dashboard"))

       
        cursor.execute("""
            INSERT INTO leak_requests
            (user_id, meter_id, issue_description, request_status)
            VALUES (%s, %s, %s, 'Pending')
        """, (
            session["user_id"],
            meter["meter_id"],
            issue_description
        ))

        connection.commit()
        flash("Your leak request has been submitted successfully.")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("user_dashboard"))


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.")
    return redirect(url_for("login"))

@app.route("/get-buildings/<int:community_id>")
def get_buildings(community_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT building_id, building_name
            FROM buildings
            WHERE community_id = %s
            ORDER BY building_name
        """, (community_id,))

        buildings = cursor.fetchall()
        return jsonify(buildings)

    finally:
        cursor.close()
        connection.close()


@app.route("/get-units/<int:building_id>")
def get_units(building_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT unit_id, unit_number
            FROM units
            WHERE building_id = %s
            ORDER BY unit_number
        """, (building_id,))

        units = cursor.fetchall()
        return jsonify(units)

    finally:
        cursor.close()
        connection.close()


@app.route("/add-building", methods=["POST"])
@admin_required
def add_building():

    name = request.form["buildingName"]
    address = request.form["buildingAddress"]
    floors = request.form["buildingFloors"]
    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO buildings
        (building_name, address, total_floors, community_id)
        VALUES (%s, %s, %s, %s)
    """, (name, address, floors, community_id))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#buildings")


@app.route("/delete-building/<int:building_id>", methods=["POST"])
@admin_required
def delete_building(building_id):

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM buildings
        WHERE building_id = %s
        AND community_id = %s
    """, (building_id, community_id))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#buildings")




@app.route("/add-unit", methods=["POST"])
@admin_required
def add_unit():

    building_id = request.form["unitBuilding"]
    unit_number = request.form["unitNumber"]
    floor_number = request.form["unitFloor"]
    resident_name = request.form["residentName"]
    normal_usage = request.form["normalUsage"]

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    
    cursor.execute("""
        SELECT building_id
        FROM buildings
        WHERE building_id = %s AND community_id = %s
    """, (building_id, community_id))

    building = cursor.fetchone()

    if not building:
        cursor.close()
        connection.close()
        flash("You cannot add a flat to a building outside your community.")
        return redirect(url_for("home") + "#units")

    cursor.execute("""
        INSERT INTO units
        (building_id, unit_number, floor_number,
         resident_name, normal_usage)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        building_id, unit_number, floor_number,
        resident_name, normal_usage
    ))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#units")




@app.route("/delete-unit/<int:unit_id>", methods=["POST"])
@admin_required
def delete_unit(unit_id):

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM units
        WHERE unit_id = %s
        AND building_id IN (
            SELECT building_id
            FROM buildings
            WHERE community_id = %s
        )
    """, (unit_id, community_id))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#units")



@app.route("/add-meter", methods=["POST"])
@admin_required
def add_meter():

    unit_id = request.form["meterUnit"]
    meter_number = request.form["meterNumber"]
    installation_date = request.form["installationDate"]
    meter_status = request.form["meterStatus"]
    reading_schedule = request.form["readingSchedule"]

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    
    cursor.execute("""
        SELECT u.unit_id
        FROM units u
        JOIN buildings b ON u.building_id = b.building_id
        WHERE u.unit_id = %s
        AND b.community_id = %s
    """, (unit_id, community_id))

    unit = cursor.fetchone()

    if not unit:
        cursor.close()
        connection.close()
        flash("You cannot add a meter to a flat outside your community.")
        return redirect(url_for("home") + "#meters")

    cursor.execute("""
        INSERT INTO meters
        (unit_id, meter_number, installation_date,
         meter_status, reading_schedule)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        unit_id, meter_number, installation_date,
        meter_status, reading_schedule
    ))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#meters")



@app.route("/delete-meter/<int:meter_id>", methods=["POST"])
@admin_required
def delete_meter(meter_id):

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM meters
        WHERE meter_id = %s
        AND unit_id IN (
            SELECT u.unit_id
            FROM units u
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
        )
    """, (meter_id, community_id))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#meters")




@app.route("/add-reading", methods=["POST"])
@admin_required
def add_reading():

    meter_id = request.form["readingMeter"]
    reading_value = float(request.form["readingValue"])
    reading_date = request.form["readingDate"]
    reading_type = request.form["readingType"]
    notes = request.form["readingNotes"]

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    
    cursor.execute("""
        SELECT u.normal_usage
        FROM meters m
        JOIN units u ON m.unit_id = u.unit_id
        JOIN buildings b ON u.building_id = b.building_id
        WHERE m.meter_id = %s
        AND b.community_id = %s
    """, (meter_id, community_id))

    result = cursor.fetchone()

    if not result:
        cursor.close()
        connection.close()
        flash("You cannot add a reading for a meter outside your community.")
        return redirect(url_for("home") + "#readings")

    
    cursor.execute("""
        SELECT reading_value
        FROM readings
        WHERE meter_id = %s
        ORDER BY reading_date DESC, reading_id DESC
        LIMIT 1
    """, (meter_id,))

    previous_result = cursor.fetchone()

    
    previous_reading = (
        float(previous_result[0]) if previous_result else 0
    )

    
    if reading_value < previous_reading:
        cursor.close()
        connection.close()
        flash("New reading cannot be lower than the previous reading.")
        return redirect(url_for("home") + "#readings")

    
    consumption = reading_value - previous_reading

    
    cursor.execute("""
        SELECT threshold_percentage
        FROM settings
        WHERE community_id = %s
    """, (community_id,))

    threshold_result = cursor.fetchone()

    threshold = float(threshold_result[0]) if threshold_result else 50

    
    normal_usage = float(result[0])

    allowed_usage = normal_usage + (
        normal_usage * threshold / 100
    )

   
    cursor.execute("""
        INSERT INTO readings
        (meter_id, reading_value, reading_date,
         reading_type, notes)
        VALUES (%s, %s, %s, %s, %s)
    """, (
        meter_id, reading_value, reading_date,
        reading_type, notes
    ))

    reading_id = cursor.lastrowid

    
    if consumption > allowed_usage:

        alert_message = (
            "High water usage detected! Consumption: "
            + str(round(consumption, 2))
            + " litres. Allowed usage: "
            + str(round(allowed_usage, 2))
            + " litres."
        )

        cursor.execute("""
            INSERT INTO leak_alerts
            (meter_id, reading_id, alert_message)
            VALUES (%s, %s, %s)
        """, (meter_id, reading_id, alert_message))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#readings")




@app.route("/delete-reading/<int:reading_id>", methods=["POST"])
@admin_required
def delete_reading(reading_id):

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

   
    cursor.execute("""
        SELECT r.reading_id
        FROM readings r
        JOIN meters m ON r.meter_id = m.meter_id
        JOIN units u ON m.unit_id = u.unit_id
        JOIN buildings b ON u.building_id = b.building_id
        WHERE r.reading_id = %s
        AND b.community_id = %s
    """, (reading_id, community_id))

    reading = cursor.fetchone()

    if not reading:
        cursor.close()
        connection.close()
        flash("You cannot delete a reading outside your community.")
        return redirect(url_for("home") + "#readings")

    
    cursor.execute("""
        DELETE FROM leak_alerts
        WHERE reading_id = %s
    """, (reading_id,))

    
    cursor.execute("""
        DELETE FROM readings
        WHERE reading_id = %s
    """, (reading_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#readings")



@app.route("/delete-alert/<int:alert_id>", methods=["POST"])
@admin_required
def delete_alert(alert_id):

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    
    cursor.execute("""
        DELETE FROM leak_alerts
        WHERE alert_id = %s
        AND meter_id IN (
            SELECT m.meter_id
            FROM meters m
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
        )
    """, (alert_id, community_id))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#leaks")



@app.route("/update-threshold", methods=["POST"])
@admin_required
def update_threshold():

    threshold = float(request.form["thresholdValue"])

    if threshold < 1 or threshold > 500:
        return "Threshold must be between 1 and 500.", 400

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE settings
        SET threshold_percentage = %s
        WHERE community_id = %s
    """, (threshold, community_id))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#leaks")






@app.route("/add-ticket", methods=["POST"])
@admin_required
def add_ticket():

    meter_id = request.form["ticketMeter"]
    issue_description = request.form["issueDescription"]
    priority = request.form["ticketPriority"]
    assigned_staff = request.form["assignedStaff"]

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        
        cursor.execute("""
            SELECT m.meter_id
            FROM meters m
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE m.meter_id = %s
            AND b.community_id = %s
        """, (meter_id, community_id))

        meter = cursor.fetchone()

        if not meter:
            flash("You cannot create a ticket for a meter outside your community.")
            return redirect(url_for("home") + "#tickets")

       
        cursor.execute("""
            SELECT ticket_id
            FROM tickets
            WHERE meter_id = %s
            AND ticket_status IN ('Open', 'In Progress')
            LIMIT 1
        """, (meter_id,))

        existing_ticket = cursor.fetchone()

        if existing_ticket:
            flash("An active ticket already exists for this meter.")
            return redirect(url_for("home") + "#tickets")

        
        cursor.execute("""
            INSERT INTO tickets
            (meter_id, issue_description, priority,
             assigned_staff, ticket_status)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            meter_id,
            issue_description,
            priority,
            assigned_staff,
            "Open"
        ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("home") + "#tickets")








@app.route("/update-ticket/<int:ticket_id>", methods=["POST"])
@admin_required
def update_ticket(ticket_id):

    status = request.form["ticketStatus"]
    resolution_notes = request.form["resolutionNotes"]

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    try:
       
        cursor.execute("""
            SELECT t.meter_id
            FROM tickets t
            JOIN meters m ON t.meter_id = m.meter_id
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE t.ticket_id = %s
            AND b.community_id = %s
        """, (ticket_id, community_id))

        ticket = cursor.fetchone()

        if not ticket:
            flash("Ticket not found or you do not have permission to update it.")
            return redirect(url_for("home") + "#tickets")

        meter_id = ticket[0]

        
        cursor.execute("""
            UPDATE tickets
            SET ticket_status = %s,
                resolution_notes = %s
            WHERE ticket_id = %s
        """, (status, resolution_notes, ticket_id))

        
        if status == "Resolved":
            cursor.execute("""
                UPDATE leak_alerts a
                JOIN meters m ON a.meter_id = m.meter_id
                JOIN units u ON m.unit_id = u.unit_id
                JOIN buildings b ON u.building_id = b.building_id
                SET a.alert_status = 'Resolved'
                WHERE a.meter_id = %s
                AND a.alert_status = 'Open'
                AND b.community_id = %s
            """, (meter_id, community_id))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("home") + "#tickets")





@app.route("/delete-ticket/<int:ticket_id>", methods=["POST"])
@admin_required
def delete_ticket(ticket_id):

    community_id = session["community_id"]

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM tickets
        WHERE ticket_id = %s
        AND meter_id IN (
            SELECT m.meter_id
            FROM meters m
            JOIN units u ON m.unit_id = u.unit_id
            JOIN buildings b ON u.building_id = b.building_id
            WHERE b.community_id = %s
        )
    """, (ticket_id, community_id))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home") + "#tickets")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
