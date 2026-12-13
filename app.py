
from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
import os
from dotenv import load_dotenv

app = Flask(__name__)

load_dotenv()


# MySQL Database Connection
def get_db_connection():
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )
    return connection


# Home Page
@app.route("/")
def home():

    connection = get_db_connection()
    cursor = connection.cursor()

    # Get buildings and their unit counts
    building_query = """
        SELECT b.building_id, b.building_name, b.address,
               b.total_floors, COUNT(u.unit_id)
        FROM buildings b
        LEFT JOIN units u ON b.building_id = u.building_id
        GROUP BY b.building_id, b.building_name,
                 b.address, b.total_floors
        ORDER BY b.building_id DESC
    """

    cursor.execute(building_query)
    buildings = cursor.fetchall()

    # Get all units
    unit_query = """
        SELECT unit_id, building_id, unit_number,
               floor_number, resident_name, normal_usage
        FROM units
        ORDER BY unit_id DESC
    """

    cursor.execute(unit_query)
    units = cursor.fetchall()

    # Get all meters
    meter_query = """
        SELECT meter_id, unit_id, meter_number,
               installation_date, meter_status, reading_schedule
        FROM meters
        ORDER BY meter_id DESC
    """

    cursor.execute(meter_query)
    meters = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        buildings=buildings,
        units=units,
        meters=meters
    )


# Add Building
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


# Add Unit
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


# Add Meter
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


# Test Database Connection
@app.route("/test-db")
def test_db():

    try:
        connection = get_db_connection()

        if connection.is_connected():
            connection.close()
            return "AquaMonitor database connected successfully!"

    except mysql.connector.Error as error:
        return f"Database connection failed: {error}"


if __name__ == "__main__":
    app.run(debug=True)
