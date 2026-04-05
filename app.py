from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

FILE_PATH = "courses.json"

# Allowed status values
VALID_STATUS = ["Not Started", "In Progress", "Completed"]

# ---------------------------------------------------
# Utility Functions
# ---------------------------------------------------

# Ensure JSON file exists
def initialize_file():
    if not os.path.exists(FILE_PATH):
        with open(FILE_PATH, "w") as file:
            json.dump([], file)


# Read courses from JSON file
def read_courses():
    try:
        with open(FILE_PATH, "r") as file:
            return json.load(file)
    except:
        return None


# Write courses to JSON file
def write_courses(data):
    try:
        with open(FILE_PATH, "w") as file:
            json.dump(data, file, indent=4)
        return True
    except:
        return False


# Generate next ID
def generate_id(courses):
    if not courses:
        return 1
    return max(course["id"] for course in courses) + 1


# Validate input data
def validate_course(data):
    required_fields = ["name", "description", "target_date", "status"]

    # Check missing fields
    for field in required_fields:
        if field not in data:
            return f"Missing field: {field}"

    # Validate status
    if data["status"] not in VALID_STATUS:
        return f"Invalid status. Allowed: {VALID_STATUS}"

    # Validate date format
    try:
        datetime.strptime(data["target_date"], "%Y-%m-%d")
    except:
        return "Invalid date format. Use YYYY-MM-DD"

    return None


# Initialize file at startup
initialize_file()

# ---------------------------------------------------
# API ROUTES
# ---------------------------------------------------

# 1. Add a new course
@app.route("/api/courses", methods=["POST"])
def add_course():
    courses = read_courses()
    if courses is None:
        return jsonify({"error": "Error reading file"}), 500

    data = request.json

    # Validate input
    error = validate_course(data)
    if error:
        return jsonify({"error": error}), 400

    new_course = {
        "id": generate_id(courses),
        "name": data["name"],
        "description": data["description"],
        "target_date": data["target_date"],
        "status": data["status"],
        "created_at": datetime.now().isoformat()
    }

    courses.append(new_course)

    if not write_courses(courses):
        return jsonify({"error": "Error writing to file"}), 500

    return jsonify(new_course), 201


# 2. Get all courses
@app.route("/api/courses", methods=["GET"])
def get_courses():
    courses = read_courses()
    if courses is None:
        return jsonify({"error": "Error reading file"}), 500

    return jsonify(courses)


# 3. Get a specific course
@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    courses = read_courses()
    if courses is None:
        return jsonify({"error": "Error reading file"}), 500

    for course in courses:
        if course["id"] == course_id:
            return jsonify(course)

    return jsonify({"error": "Course not found"}), 404


# 4. Update a course
@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    courses = read_courses()
    if courses is None:
        return jsonify({"error": "Error reading file"}), 500

    data = request.json

    # Validate input
    error = validate_course(data)
    if error:
        return jsonify({"error": error}), 400

    for course in courses:
        if course["id"] == course_id:
            course["name"] = data["name"]
            course["description"] = data["description"]
            course["target_date"] = data["target_date"]
            course["status"] = data["status"]

            if not write_courses(courses):
                return jsonify({"error": "Error writing to file"}), 500

            return jsonify(course)

    return jsonify({"error": "Course not found"}), 404


# 5. Delete a course
@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    courses = read_courses()
    if courses is None:
        return jsonify({"error": "Error reading file"}), 500

    updated_courses = [c for c in courses if c["id"] != course_id]

    if len(updated_courses) == len(courses):
        return jsonify({"error": "Course not found"}), 404

    if not write_courses(updated_courses):
        return jsonify({"error": "Error writing to file"}), 500

    return jsonify({"message": "Course deleted successfully"})

# 6. Get course statistics
@app.route("/api/courses/stats", methods=["GET"])
def get_stats():
    courses = read_courses()

    if courses is None:
        return jsonify({"error": "Error reading file"}), 500

    stats = {
        "total": len(courses),
        "Not Started": 0,
        "In Progress": 0,
        "Completed": 0
    }

    for course in courses:
        status = course.get("status")
        if status in stats:
            stats[status] += 1

    return jsonify(stats)

# ---------------------------------------------------
# RUN SERVER
# ---------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
