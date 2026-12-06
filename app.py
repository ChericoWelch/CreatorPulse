import os
import uuid
import sqlite3

from flask import Flask, jsonify, request, session, render_template
from database import get_db_connection

from pathlib import Path

from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = "your-development-secret-key"

#Image upload settings
UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif","webp"}

@app.route("/")
def home():
    return render_template("Login_Page.html")

@app.route("/register")
def registration_page():
    return render_template("Create_Account.html")

@app.route("/main")
def main_page():
    return render_template("MainPage.html")

@app.route("/about")
def about_page():
    return render_template("About Us.html")

@app.route("/faq")
def faq_page():
    return render_template("FAQ.html")

@app.route("/tos")
def tos_page():
    return render_template("TOS.html")

@app.route("/forgot-password")
def forgot_password_page():
    return render_template("Forgot-password-page.html")

@app.route("/api/test-db")
def test_database():
    connection = get_db_connection()

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM Users")

    users = cursor.fetchall()

    connection.close()

    return jsonify({
        "message" : "Database connection successful:",
        "users_found": len(users)
    })

@app.route("/api/register", methods=["POST"])
def register():
    #gathers infromation from the registration page
    data = request.get_json()
    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")
    confirm_password = data.get("confirm_password", "")

    #Checks that all fields contain information
    if not username or not email or not password or not confirm_password:
        return jsonify({
            "message": "Please fill in all fields."
        }), 400

    #Checks if passwords match
    if password != confirm_password:
        return jsonify({
            "message": "Passwords do not match"
        }), 400
    #Hashes password
    password_hash = generate_password_hash(password)
    connection = get_db_connection()

    try: 
        #checks to see if an email exists
        existing_user =  connection.execute(
            """
            SELECT * FROM Users
            WHERE Username = ? OR Email = ?
            """,
            (username, email)
        ).fetchone()

        if existing_user:
            return jsonify({
                "message": "Username or email is already registerd."
            }), 409

        #adds new user to the database
        connection.execute(
            """
            INSERT INTO Users (Username, Email, PasswordHash)
            VALUES (?,?,?)
            """,
            (username, email, password_hash)
        )
        connection.commit()

        return jsonify({
            "message":"Account has successfully been created!"
        }), 201
    except sqlite3.IntegrityError:
        return jsonify({
            "message": "Username or email is already in use."
        }), 409
    finally:
        connection.close()

#Creating the Login API
@app.route("/api/login", methods=["POST"])
def login():
    #Pulls information from the login page
    data = request.get_json(silent = True) or {}

    username = data.get("username", "").strip()
    password = data.get("password", "")

    #checks if all fields contain informaion
    if not username or not password:
        return jsonify({
            "message": "Please enter your username and password."
        }), 400

    connection = get_db_connection()

    try:
        #searches for the account
        user = connection.execute(
            """SELECT * FROM Users
            WHERE Username =? OR Email = ?
            """,
            (username, username)
        ).fetchone()

        #checks if the acct exists
        if user is None:
            return jsonify({
                "message": "Invalid username or passowrd."
            }), 401

        #Check if password matches
        if not check_password_hash(user["PasswordHash"], password):
            return jsonify({
                "message": "Invalid username or password"
            }), 401

        #stores the logged in users ID
        session["user_id"] = user["UserID"]

        return jsonify({
            "message": "Login sucessful!",
            "username": user["Username"]
        }), 200

    finally:
        connection.close()

#Checks weather a user is logged in
@app.route("/api/current-user", methods=["GET"])
def current_user():
    #Checks if a userID exists in the session
    if "user_id" not in session:
        return jsonify({
            "logged_in": False,
            "message": "No user is currently logged in."
        }), 401

    connection = get_db_connection()

    try:
        #Retrives the logged-in user's information
        user = connection.execute(
            """ SELECT UserID, Username, Email
            From Users
            WHERE UserID = ?
            """,
            (session["user_id"],)
        ).fetchone()

        if user is None:
            session.clear()

            return jsonify({
                "logged_in": False,
                "message": "User account could not be found."
            }), 401

        return jsonify({
            "logged_in": True,
            "user_id": user["UserID"],
            "username": user["Username"],
            "email": user["Email"]
        }), 200

    finally:
        connection.close()

#Creates a new post
@app.route("/api/post", methods=["POST"])
def create_post():
    #Checks if user is logged in
    if "user_id" not in session:
        return jsonify({
            "message": "You must be logged in to create a post"
        }), 401
    #gets post info
    content = request.form.get("content", "").strip()
    uploaded_image = request.files.get("image")

    #checks if the post contains text
    if not content:
        return jsonify({
            "message": "please include text"
        }), 400
    image_path = None

    if uploaded_image and uploaded_image.filename:
        safe_name = secure_filename(uploaded_image.filename)
        extension = Path(safe_name).suffix.lower().lstrip(".")

        #checks for valid img format
        if extension not in ALLOWED_EXTENSIONS:
            return jsonify({
                "message": "Unsupported image format"
            }), 400

        filename = f"{uuid.uuid4().hex}.{extension}"

        #saves img
        uploaded_image.save(
            os.path.join(app.config["UPLOAD_FOLDER"], filename)
        )

        image_path = f"uploads/{filename}"
    connection = get_db_connection()

    try:
        #insters post into database
        cursor = connection.execute(
            """
            INSERT INTO Post (UserID, Content, ImagePath)
            VALUES (?,?,?)
            """,
            (session["user_id"], content, image_path)
        )

        connection.commit()

        return jsonify({
            "message": "Post created successfully!",
            "post_id": cursor.lastrowid
        }), 201
    
    finally:
        connection.close()

@app.route("/api/posts", methods=["GET"])
def get_post():
    connection = get_db_connection()

    try:
        cursor = connection.execute(
            """
            SELECT
                Post.PostID,
                Post.UserID,
                Users.Username,
                Post.Content,
                Post.ImagePath,
                Post.CreatedAt
            FROM Post
            JOIN Users ON Post.UserID = Users.UserID
            ORDER BY Post.PostID DESC
            """
        )

        post = [dict(row) for row in cursor.fetchall()]

        return jsonify(post), 200
    finally:
        connection.close()

#Logs the user out
@app.route("/api/logout", methods=["POST"])
def logout():
    #Clears the users session
    session.clear()

    return jsonify({
        "message": "You have successfully logged out."
    }), 200

if __name__ == "__main__":
    app.run(debug=True)