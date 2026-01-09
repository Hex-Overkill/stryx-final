# app/routes/admin_routes.py

from flask import Blueprint, render_template, redirect, request, flash, url_for
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.models import Course, Lesson, License
from app.models import User 
from app import db
import random, string
import os

# Blueprint for admin routes
admin_bp = Blueprint("admin_bp", __name__, url_prefix="/admin")

# --- Admin dashboard ---
@admin_bp.route("/")
@login_required
def dashboard():
    if not current_user.is_admin:
        return redirect("/dashboard")
    courses = Course.query.all()
    lessons = Lesson.query.all()
    return render_template("admin/dashboard.html", courses=courses, lessons=lessons)

# --- Add new course ---
@admin_bp.route("/course", methods=["POST"])
@login_required
def add_course():
    if not current_user.is_admin:
        return redirect("/dashboard")
    
    title = request.form["title"]
    description = request.form["description"]
    cost = request.form["cost"]
    is_paid = "paid" in request.form

    # Ensure uploads folder exists
    upload_folder = "static/uploads"
    os.makedirs(upload_folder, exist_ok=True)

    file = request.files.get("thumbnail")
    if file and file.filename != "":
        filename = secure_filename(file.filename)
        file.save(os.path.join(upload_folder, filename))
    else:
        filename = "default.jpg"
    
    course = Course(title=title, description=description, cost=cost, is_paid=is_paid, thumbnail=filename)
    db.session.add(course)
    db.session.commit()
    flash(f"Course '{title}' added successfully!", "success")
    return redirect(url_for("admin_bp.dashboard"))
# --- Edit course ---
@admin_bp.route("/course/<int:course_id>/edit", methods=["GET", "POST"])
@login_required
def edit_course(course_id):
    if not current_user.is_admin:
        return redirect("/dashboard")
    
    course = Course.query.get_or_404(course_id)

    # Ensure uploads folder exists
    upload_folder = "static/uploads"
    os.makedirs(upload_folder, exist_ok=True)
    
    if request.method == "POST":
        course.title = request.form["title"]
        course.description = request.form["description"]
        course.cost = request.form["cost"]
        course.is_paid = "paid" in request.form

        file = request.files.get("thumbnail")
        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(upload_folder, filename))
            course.thumbnail = filename
        
        db.session.commit()
        flash(f"Course '{course.title}' updated!", "success")
        return redirect(url_for("admin_bp.dashboard"))
    
    courses = Course.query.all()
    return render_template("admin/dashboard.html", courses=courses, edit_course=course)

# --- Delete course ---
@admin_bp.route("/course/<int:course_id>/delete", methods=["POST"])
@login_required
def delete_course(course_id):
    if not current_user.is_admin:
        return redirect("/dashboard")
    
    course = Course.query.get_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    flash(f"Course '{course.title}' deleted!", "success")
    return redirect(url_for("admin_bp.dashboard"))

# --- Add new lesson ---
@admin_bp.route("/lesson", methods=["POST"])
@login_required
def add_lesson():
    if not current_user.is_admin:
        return redirect("/dashboard")
    
    course_id = request.form.get("course_id")
    if not course_id:
        flash("Please select a course for the lesson.", "error")
        return redirect(url_for("admin_bp.dashboard"))
    
    lesson = Lesson(
        title=request.form["title"],
        youtube_url=request.form["youtube_url"],
        course_id=int(course_id)
    )
    db.session.add(lesson)
    db.session.commit()
    flash(f"Lesson '{lesson.title}' added successfully!", "success")
    return redirect(url_for("admin_bp.dashboard"))

# --- Edit lesson ---
@admin_bp.route("/lesson/<int:lesson_id>/edit", methods=["GET", "POST"])
@login_required
def edit_lesson(lesson_id):
    if not current_user.is_admin:
        return redirect("/dashboard")
    
    lesson = Lesson.query.get_or_404(lesson_id)
    
    if request.method == "POST":
        lesson.title = request.form["title"]
        lesson.youtube_url = request.form["youtube_url"]
        lesson.course_id = int(request.form["course_id"])
        db.session.commit()
        flash(f"Lesson '{lesson.title}' updated!", "success")
        return redirect(url_for("admin_bp.dashboard"))
    
    courses = Course.query.all()
    lessons = Lesson.query.all()
    return render_template("admin/dashboard.html", courses=courses, lessons=lessons, edit_lesson=lesson)

# --- Delete lesson ---
@admin_bp.route("/lesson/<int:lesson_id>/delete", methods=["POST"])
@login_required
def delete_lesson(lesson_id):
    if not current_user.is_admin:
        return redirect("/dashboard")
    
    lesson = Lesson.query.get_or_404(lesson_id)
    db.session.delete(lesson)
    db.session.commit()
    flash(f"Lesson '{lesson.title}' deleted!", "success")
    return redirect(url_for("admin_bp.dashboard"))

# --- License management ---
@admin_bp.route("/license/<int:course_id>", methods=["GET", "POST"])
@login_required
def license_dashboard(course_id):
    if not current_user.is_admin:
        return redirect("/dashboard")
    
    course = Course.query.get_or_404(course_id)
    
    if request.method == "POST":
        key = ''.join(random.choices(string.ascii_uppercase + string.digits, k=12))
        license_obj = License(key=key, course_id=course.id)
        db.session.add(license_obj)
        db.session.commit()
        flash(f"License generated: {key}", "success")
        return redirect(url_for("admin_bp.license_dashboard", course_id=course.id))
    
    licenses = License.query.filter_by(course_id=course.id).all()
    return render_template("admin/license.html", course=course, licenses=licenses)

@admin_bp.route("/users")
@login_required
def users():
    if not current_user.is_admin:
        return "Access Denied", 403  # Only admin can view
    all_users = User.query.all()
    return render_template("admin/users.html", users=all_users)