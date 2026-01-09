from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename   # <-- add this
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from app import db
from flask_login import logout_user, login_required
from app.models import User
import os


auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(email=request.form["email"]).first()
        if user and check_password_hash(user.password, request.form["password"]):
            login_user(user)
            return redirect("/admin" if user.is_admin else "/dashboard")
    return render_template("auth/landing.html")

@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip()
        password = request.form["password"].strip()
        profile_pic = request.files.get("profile_pic")

        # Check for existing email or username
        if User.query.filter_by(email=email).first():
            flash("Email already exists.", "error")
            return redirect(url_for("auth.signup"))

        if User.query.filter_by(username=username).first():
            flash("Username already taken.", "error")
            return redirect(url_for("auth.signup"))

        # Handle profile picture
        filename = None
        if profile_pic and profile_pic.filename != "":
            filename = secure_filename(profile_pic.filename)
            profile_pic.save(os.path.join(current_app.config["UPLOAD_FOLDER"], filename))

        # Create user
        user = User(
            username=username,
            email=email,
            password=generate_password_hash(password),
            profile_pic=filename
        )
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash("Signup successful!", "success")
        return redirect(url_for("user_bp.dashboard"))

    return render_template("auth/signup.html")

@auth_bp.route("/pricing")
def pricing():
    return render_template("auth/pricing.html")
@auth_bp.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        # Collect form data
        name = request.form.get("name").strip()
        email = request.form.get("email").strip()
        message = request.form.get("message").strip()

        # Here you can handle the message:
        # - Save to database
        # - Send email
        # For now, we'll just flash a success message
        flash("Thank you for contacting us! We'll get back to you soon.", "success")
        return redirect(url_for("auth.contact"))

    return render_template("auth/contact.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login_page():
    if request.method == "POST":
        email = request.form.get("email").strip()
        password = request.form.get("password").strip()
        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Logged in successfully!", "success")
            # Redirect to admin if admin, else user dashboard
            return redirect("/admin" if user.is_admin else "/dashboard")
        else:
            flash("Invalid email or password.", "error")
            return redirect(url_for("auth.login_page"))

    return render_template("auth/login.html")

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))  # redirect to login page