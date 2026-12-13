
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

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        buildings=buildings,
        units=units,
        meters=meters,
        readings=readings
    )


@app.route("/add-building", methods=["POST"])
def add_building():

    name = request.form["buildingName"]
    address = request.form["buildingAddress"]
    floors = request.form["buildingFloors"]

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO buildings
        (building_name, address, total_floors)
        VALUES (%s, %s, %s)
    """

    cursor.execute(query, (name, address, floors))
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

    query = """
        INSERT INTO units
        (building_id, unit_number, floor_number,
         resident_name, normal_usage)
        VALUES (%s, %s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (building_id, unit_number, floor_number,
         resident_name, normal_usage)
    )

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

    query = """
        INSERT INTO meters
        (unit_id, meter_number, installation_date,
         meter_status, reading_schedule)
        VALUES (%s, %s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (unit_id, meter_number, installation_date,
         meter_status, reading_schedule)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home"))


@app.route("/add-reading", methods=["POST"])
def add_reading():

    meter_id = request.form["readingMeter"]
    reading_value = request.form["readingValue"]
    reading_date = request.form["readingDate"]
    reading_type = request.form["readingType"]
    notes = request.form["readingNotes"]

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO readings
        (meter_id, reading_value, reading_date,
         reading_type, notes)
        VALUES (%s, %s, %s, %s, %s)
    """

    cursor.execute(
        query,
        (meter_id, reading_value, reading_date,
         reading_type, notes)
    )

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
