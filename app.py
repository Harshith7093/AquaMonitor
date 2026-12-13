
from flask import Flask, render_template, request, redirect, url_for
import mysql.connector
import os
from dotenv import load_dotenv

app = Flask(__name__)

# Load environment variables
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


# Home Page - Display Buildings
@app.route("/")
def home():

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        SELECT b.building_id, b.building_name, b.address,
               b.total_floors, COUNT(u.unit_id) AS total_units
        FROM buildings b
        LEFT JOIN units u ON b.building_id = u.building_id
        GROUP BY b.building_id, b.building_name,
                 b.address, b.total_floors
        ORDER BY b.building_id DESC
    """

    cursor.execute(query)
    buildings = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("index.html", buildings=buildings)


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
