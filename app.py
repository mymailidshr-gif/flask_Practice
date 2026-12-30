
import os

import certifi
from bson.objectid import ObjectId
from dotenv import load_dotenv
from flask import (
    Flask,
    abort,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_pymongo import PyMongo
from pymongo.errors import PyMongoError


# Load environment variables from .env, if available
load_dotenv()

# Create Flask application
app = Flask(__name__)

# Read application configuration
mongo_uri = os.getenv("MONGO_URI")
secret_key = os.getenv("SECRET_KEY")

# Validate required environment variables
if not mongo_uri:
    raise RuntimeError("MONGO_URI environment variable is missing.")

if not secret_key:
    raise RuntimeError("SECRET_KEY environment variable is missing.")

app.config["MONGO_URI"] = mongo_uri
app.config["SECRET_KEY"] = secret_key

# Configure MongoDB connection:
# MongoDB Atlas uses TLS; local Docker MongoDB uses no TLS by default.
if mongo_uri.startswith("mongodb+srv://"):
    mongo = PyMongo(app, tlsCAFile=certifi.where())
else:
    mongo = PyMongo(app)


# Home page: display all students
@app.route("/")
def index():
    students = mongo.db.students.find()
    return render_template("index.html", students=students)


# Add student
@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        course = request.form["course"]

        mongo.db.students.insert_one({
            "name": name,
            "email": email,
            "course": course,
        })

        return redirect(url_for("index"))

    return render_template("add_student.html")


# Update student
@app.route("/update/<student_id>", methods=["GET", "POST"])
def update_student(student_id):
    if not ObjectId.is_valid(student_id):
        abort(404)

    student_object_id = ObjectId(student_id)
    student = mongo.db.students.find_one({"_id": student_object_id})

    if student is None:
        abort(404)

    if request.method == "POST":
        new_name = request.form["name"]
        new_email = request.form["email"]
        new_course = request.form["course"]

        mongo.db.students.update_one(
            {"_id": student_object_id},
            {
                "$set": {
                    "name": new_name,
                    "email": new_email,
                    "course": new_course,
                }
            },
        )

        return redirect(url_for("index"))

    return render_template("update_student.html", student=student)


# Delete student
@app.route("/delete/<student_id>")
def delete_student(student_id):
    if not ObjectId.is_valid(student_id):
        abort(404)

    result = mongo.db.students.delete_one({
        "_id": ObjectId(student_id)
    })

    if result.deleted_count == 0:
        abort(404)

    return redirect(url_for("index"))


# Health check: used by the CI/CD pipeline
@app.route("/health")
def health():
    try:
        mongo.cx.admin.command("ping")
        return {
            "status": "ok",
            "database": "connected",
        }, 200

    except PyMongoError:
        app.logger.exception("MongoDB health check failed")

        return {
            "status": "error",
            "database": "unreachable",
        }, 503


# Run Flask application locally
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
    )
