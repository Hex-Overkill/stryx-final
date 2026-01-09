from flask import Blueprint, render_template, redirect
from flask_login import login_required, current_user
from app.models import Course, Lesson
from app.models import Course, License

user_bp = Blueprint("user_bp", __name__)

@user_bp.route("/dashboard")
@login_required
def dashboard():
    courses = Course.query.all()

    # courses unlocked by this user
    owned_ids = {
        lic.course_id
        for lic in License.query.filter_by(user_id=current_user.id).all()
    }

    return render_template(
        "user/dashboard.html",
        courses=courses,
        owned_ids=owned_ids,
        user=current_user
    )
@user_bp.route("/course/<int:course_id>")
@login_required
def course_no_lesson(course_id):
    course = Course.query.get(course_id)
    if course.is_paid:
        if not any(l.course_id == course.id for l in current_user.licenses):
            return redirect(f"/activate/{course.id}")
    lessons = course.lessons
    lesson = lessons[0] if lessons else None
    return render_template("user/course.html", course=course, lessons=lessons, lesson=lesson)

@user_bp.route("/course/<int:course_id>/<int:lesson_id>")
@login_required
def course_with_lesson(course_id, lesson_id):
    course = Course.query.get(course_id)
    if course.is_paid:
        if not any(l.course_id == course.id for l in current_user.licenses):
            return redirect(f"/activate/{course.id}")
    lessons = course.lessons
    lesson = Lesson.query.get(lesson_id)
    return render_template("user/course.html", course=course, lessons=lessons, lesson=lesson)
