from flask import Blueprint, render_template, request, redirect, flash, url_for
from flask_login import login_required, current_user
from app.models import License
from app import db

license_bp = Blueprint("license_bp", __name__)

@license_bp.route("/activate/<int:course_id>", methods=["GET", "POST"])
@login_required
def activate(course_id):
    if request.method == "POST":
        key = request.form.get("key", "").strip()

        if not key:
            flash("Please enter a license key.", "error")
            return redirect(request.url)

        lic = License.query.filter_by(
            key=key,
            course_id=course_id,
            user_id=None
        ).first()

        if lic:
            lic.user_id = current_user.id
            db.session.commit()

            flash("Course unlocked successfully!", "success")
            # ← redirect to the actual course route name
            return redirect(url_for("user_bp.course_no_lesson", course_id=course_id))
        else:
            flash("Invalid or already used license key.", "error")

    return render_template("license/activate.html", course_id=course_id)
