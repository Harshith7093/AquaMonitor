
from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)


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

    connection = get_db_connection()
    cursor = connection.cursor()

    # Get buildings
    cursor.execute("""
        SELECT b.building_id, b.building_name, b.address,
               b.total_floors, COUNT(u.unit_id)
        FROM buildings b
        LEFT JOIN units u ON b.building_id = u.building_id
        GROUP BY b.building_id, b.building_name,
                 b.address, b.total_floors
        ORDER BY b.building_id DESC
    """)
    buildings = cursor.fetchall()

    # Get units
    cursor.execute("SELECT * FROM units ORDER BY unit_id DESC")
    units = cursor.fetchall()

    # Get meters
    cursor.execute("SELECT * FROM meters ORDER BY meter_id DESC")
    meters = cursor.fetchall()

    # Get water readings
    cursor.execute("""
        SELECT * FROM readings
        ORDER BY reading_id DESC
    """)
    readings = cursor.fetchall()

    # Get leak alerts
    cursor.execute("""
        SELECT * FROM leak_alerts
        ORDER BY alert_id DESC
    """)
    leak_alerts = cursor.fetchall()

    # Get the five most recent leak alerts
    cursor.execute("""
        SELECT a.alert_id,
               m.meter_number,
               a.alert_message,
               a.alert_date,
               a.alert_status
        FROM leak_alerts a
        JOIN meters m ON a.meter_id = m.meter_id
        ORDER BY a.alert_id DESC
        LIMIT 5
    """)
    recent_alerts = cursor.fetchall()

    # Get saved threshold
    cursor.execute("""
        SELECT threshold_percentage
        FROM settings
        LIMIT 1
    """)
    threshold = cursor.fetchone()[0]

    # Get maintenance tickets
    cursor.execute("""
        SELECT * FROM tickets
        ORDER BY ticket_id DESC
    """)
    tickets = cursor.fetchall()

    # Calculate today's water consumption
    cursor.execute("""
        SELECT COALESCE(SUM(reading_value), 0)
        FROM readings
        WHERE reading_date = CURDATE()
    """)
    daily_consumption = cursor.fetchone()[0]

    # Calculate this month's water consumption
    cursor.execute("""
        SELECT COALESCE(SUM(reading_value), 0)
        FROM readings
        WHERE MONTH(reading_date) = MONTH(CURDATE())
        AND YEAR(reading_date) = YEAR(CURDATE())
    """)
    monthly_consumption = cursor.fetchone()[0]

    
    # Calculate total dashboard statistics

    cursor.execute("SELECT COUNT(*) FROM buildings")
    total_buildings = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM units")
    total_units = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM meters")
    total_meters = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(reading_value), 0)
        FROM readings
    """)
    total_consumption = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM leak_alerts")
    total_alerts = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*)
        FROM tickets
        WHERE ticket_status = 'Open'
    """)
    total_tickets = cursor.fetchone()[0]

    # Calculate average water consumption
    cursor.execute("""
        SELECT COALESCE(AVG(reading_value), 0)
        FROM readings
    """)
    average_consumption = cursor.fetchone()[0]

    cursor.close()
    connection.close()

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


@app.route("/add-building", methods=["POST"])
def add_building():

    name = request.form["buildingName"]
    address = request.form["buildingAddress"]
    floors = request.form["buildingFloors"]

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO buildings
        (building_name, address, total_floors)
        VALUES (%s, %s, %s)
    """, (name, address, floors))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home"))

#delete building route
@app.route("/delete-building/<int:building_id>", methods=["POST"])
def delete_building(building_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM buildings
        WHERE building_id = %s
    """, (building_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home"))

@app.route("/add-unit", methods=["POST"])
def add_unit():

    building_id = request.form["unitBuilding"]
    unit_number = request.form["unitNumber"]
    floor_number = request.form["unitFloor"]
    resident_name = request.form["residentName"]
    normal_usage = request.form["normalUsage"]

    connection = get_db_connection()
    cursor = connection.cursor()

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

    return redirect(url_for("home"))

#delete unit route
@app.route("/delete-unit/<int:unit_id>", methods=["POST"])
def delete_unit(unit_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM units
        WHERE unit_id = %s
    """, (unit_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home"))

@app.route("/add-meter", methods=["POST"])
def add_meter():

    unit_id = request.form["meterUnit"]
    meter_number = request.form["meterNumber"]
    installation_date = request.form["installationDate"]
    meter_status = request.form["meterStatus"]
    reading_schedule = request.form["readingSchedule"]

    connection = get_db_connection()
    cursor = connection.cursor()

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

    return redirect(url_for("home"))

#delete meter route
@app.route("/delete-meter/<int:meter_id>", methods=["POST"])
def delete_meter(meter_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM meters
        WHERE meter_id = %s
    """, (meter_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home"))

@app.route("/add-reading", methods=["POST"])
def add_reading():

    meter_id = request.form["readingMeter"]
    reading_value = float(request.form["readingValue"])
    reading_date = request.form["readingDate"]
    reading_type = request.form["readingType"]
    notes = request.form["readingNotes"]

    connection = get_db_connection()
    cursor = connection.cursor()

    # Save water reading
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

    # Get normal usage
    cursor.execute("""
        SELECT u.normal_usage
        FROM meters m
        JOIN units u ON m.unit_id = u.unit_id
        WHERE m.meter_id = %s
    """, (meter_id,))

    result = cursor.fetchone()

    # Get saved threshold percentage
    cursor.execute("""
        SELECT threshold_percentage
        FROM settings
        LIMIT 1
    """)

    threshold = float(cursor.fetchone()[0])

    # Check water usage
    if result:
        normal_usage = float(result[0])

        allowed_usage = normal_usage + (
            normal_usage * threshold / 100
        )

        if reading_value > allowed_usage:

            alert_message = (
                "High water usage detected! Consumption: "
                + str(reading_value)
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

    return redirect(url_for("home"))

#delete reading route
@app.route("/delete-reading/<int:reading_id>", methods=["POST"])
def delete_reading(reading_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    # Delete leak alerts linked to this reading
    cursor.execute("""
        DELETE FROM leak_alerts
        WHERE reading_id = %s
    """, (reading_id,))

    # Delete the selected reading
    cursor.execute("""
        DELETE FROM readings
        WHERE reading_id = %s
    """, (reading_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home"))

#delete alert route
@app.route("/delete-alert/<int:alert_id>", methods=["POST"])
def delete_alert(alert_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM leak_alerts
        WHERE alert_id = %s
    """, (alert_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home"))

@app.route("/update-threshold", methods=["POST"])
def update_threshold():

    threshold = float(request.form["thresholdValue"])

    if threshold < 1 or threshold > 500:
        return "Threshold must be between 1 and 500.", 400

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE settings
        SET threshold_percentage = %s
    """, (threshold,))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home"))


# TICKET MANAGEMENT

@app.route("/add-ticket", methods=["POST"])
def add_ticket():

    meter_id = request.form["ticketMeter"]
    issue_description = request.form["issueDescription"]
    priority = request.form["ticketPriority"]
    assigned_staff = request.form["assignedStaff"]

    connection = get_db_connection()
    cursor = connection.cursor()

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
    cursor.close()
    connection.close()

    return redirect(url_for("home"))


@app.route("/update-ticket/<int:ticket_id>", methods=["POST"])
def update_ticket(ticket_id):

    status = request.form["ticketStatus"]
    resolution_notes = request.form["resolutionNotes"]

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE tickets
        SET ticket_status = %s,
            resolution_notes = %s
        WHERE ticket_id = %s
    """, (
        status,
        resolution_notes,
        ticket_id
    ))

    connection.commit()
    cursor.close()
    connection.close()

    return redirect(url_for("home"))

#delete ticket route
@app.route("/delete-ticket/<int:ticket_id>", methods=["POST"])
def delete_ticket(ticket_id):

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM tickets
        WHERE ticket_id = %s
    """, (ticket_id,))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home"))

@app.route("/test-db")
def test_db():

    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT DATABASE()")
    result = cursor.fetchone()

    cursor.close()
    connection.close()

    return f"Connected to database: {result[0]}"


if __name__ == "__main__":
    app.run(debug=True)
