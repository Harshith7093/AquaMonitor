
from flask import Flask, render_template
import mysql.connector
import os
from dotenv import load_dotenv

app = Flask(__name__)

# Load environment variables from .env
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
    return render_template("index.html")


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
