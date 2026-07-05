import os
import uuid
from functools import wraps

from flask import (
    Blueprint, render_template, redirect, url_for, flash, request,
    current_app, abort
)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename

from extensions import db
from models import Stage, Subject, Chapter, PDFFile

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    """ديكوريتور: يسمح فقط للمستخدمين من نوع admin بالدخول."""
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename):
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    return ext in current_app.config["ALLOWED_EXTENSIONS"]


# ---------------------------------------------------------------------------
# لوحة التحكم الرئيسية
# ---------------------------------------------------------------------------

@admin_bp.route("/")
@admin_required
def dashboard():
    stats = {
        "stages": Stage.query.count(),
        "subjects": Subject.query.count(),
        "chapters": Chapter.query.count(),
        "files": PDFFile.query.count(),
    }
    stages = Stage.query.order_by(Stage.order).all()
    return render_template("admin/dashboard.html", stats=stats, stages=stages)


# ---------------------------------------------------------------------------
# إدارة المراحل (Stages)
# ---------------------------------------------------------------------------

@admin_bp.route("/stages/add", methods=["POST"])
@admin_required
def add_stage():
    name = request.form.get("name", "").strip()
    order = request.form.get("order", 0, type=int)
    if not name:
        flash("اسم المرحلة مطلوب.", "danger")
    else:
        db.session.add(Stage(name=name, order=order))
        db.session.commit()
        flash("تمت إضافة المرحلة بنجاح.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/stages/<int:stage_id>/edit", methods=["POST"])
@admin_required
def edit_stage(stage_id):
    stage = Stage.query.get_or_404(stage_id)
    stage.name = request.form.get("name", stage.name).strip()
    stage.order = request.form.get("order", stage.order, type=int)
    db.session.commit()
    flash("تم تعديل المرحلة بنجاح.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/stages/<int:stage_id>/delete", methods=["POST"])
@admin_required
def delete_stage(stage_id):
    stage = Stage.query.get_or_404(stage_id)
    db.session.delete(stage)
    db.session.commit()
    flash("تم حذف المرحلة وكل ما يتبعها.", "info")
    return redirect(url_for("admin.dashboard"))


# ---------------------------------------------------------------------------
# إدارة المواد (Subjects)
# ---------------------------------------------------------------------------

@admin_bp.route("/stages/<int:stage_id>/subjects")
@admin_required
def manage_subjects(stage_id):
    stage = Stage.query.get_or_404(stage_id)
    return render_template("admin/subjects.html", stage=stage)


@admin_bp.route("/stages/<int:stage_id>/subjects/add", methods=["POST"])
@admin_required
def add_subject(stage_id):
    stage = Stage.query.get_or_404(stage_id)
    name = request.form.get("name", "").strip()
    order = request.form.get("order", 0, type=int)
    if not name:
        flash("اسم المادة مطلوب.", "danger")
    else:
        db.session.add(Subject(name=name, order=order, stage_id=stage.id))
        db.session.commit()
        flash("تمت إضافة المادة بنجاح.", "success")
    return redirect(url_for("admin.manage_subjects", stage_id=stage.id))


@admin_bp.route("/subjects/<int:subject_id>/edit", methods=["POST"])
@admin_required
def edit_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    subject.name = request.form.get("name", subject.name).strip()
    subject.order = request.form.get("order", subject.order, type=int)
    db.session.commit()
    flash("تم تعديل المادة بنجاح.", "success")
    return redirect(url_for("admin.manage_subjects", stage_id=subject.stage_id))


@admin_bp.route("/subjects/<int:subject_id>/delete", methods=["POST"])
@admin_required
def delete_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    stage_id = subject.stage_id
    db.session.delete(subject)
    db.session.commit()
    flash("تم حذف المادة وكل ما يتبعها.", "info")
    return redirect(url_for("admin.manage_subjects", stage_id=stage_id))


# ---------------------------------------------------------------------------
# إدارة الفصول (Chapters)
# ---------------------------------------------------------------------------

@admin_bp.route("/subjects/<int:subject_id>/chapters")
@admin_required
def manage_chapters(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    return render_template("admin/chapters.html", subject=subject)


@admin_bp.route("/subjects/<int:subject_id>/chapters/add", methods=["POST"])
@admin_required
def add_chapter(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    name = request.form.get("name", "").strip()
    order = request.form.get("order", 0, type=int)
    if not name:
        flash("اسم الفصل مطلوب.", "danger")
    else:
        db.session.add(Chapter(name=name, order=order, subject_id=subject.id))
        db.session.commit()
        flash("تمت إضافة الفصل بنجاح.", "success")
    return redirect(url_for("admin.manage_chapters", subject_id=subject.id))


@admin_bp.route("/chapters/<int:chapter_id>/edit", methods=["POST"])
@admin_required
def edit_chapter(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    chapter.name = request.form.get("name", chapter.name).strip()
    chapter.order = request.form.get("order", chapter.order, type=int)
    db.session.commit()
    flash("تم تعديل الفصل بنجاح.", "success")
    return redirect(url_for("admin.manage_chapters", subject_id=chapter.subject_id))


@admin_bp.route("/chapters/<int:chapter_id>/delete", methods=["POST"])
@admin_required
def delete_chapter(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    subject_id = chapter.subject_id
    db.session.delete(chapter)
    db.session.commit()
    flash("تم حذف الفصل وكل ما يتبعه.", "info")
    return redirect(url_for("admin.manage_chapters", subject_id=subject_id))


# ---------------------------------------------------------------------------
# إدارة ملفات PDF
# ---------------------------------------------------------------------------

@admin_bp.route("/chapters/<int:chapter_id>/files")
@admin_required
def manage_files(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    return render_template("admin/files.html", chapter=chapter)


@admin_bp.route("/chapters/<int:chapter_id>/files/add", methods=["POST"])
@admin_required
def add_file(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    title = request.form.get("title", "").strip()
    order = request.form.get("order", 0, type=int)
    uploaded_file = request.files.get("pdf_file")

    if not title or not uploaded_file or uploaded_file.filename == "":
        flash("العنوان والملف مطلوبان.", "danger")
        return redirect(url_for("admin.manage_files", chapter_id=chapter.id))

    if not allowed_file(uploaded_file.filename):
        flash("يُسمح فقط برفع ملفات PDF.", "danger")
        return redirect(url_for("admin.manage_files", chapter_id=chapter.id))

    # اسم فريد للملف على القرص لتجنب التعارض بين الملفات المتشابهة الاسم
    original_name = secure_filename(uploaded_file.filename)
    stored_name = f"{uuid.uuid4().hex}_{original_name}"
    filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], stored_name)
    uploaded_file.save(filepath)

    db.session.add(PDFFile(
        title=title, filename=stored_name, order=order, chapter_id=chapter.id
    ))
    db.session.commit()
    flash("تم رفع الملف بنجاح.", "success")
    return redirect(url_for("admin.manage_files", chapter_id=chapter.id))


@admin_bp.route("/files/<int:file_id>/delete", methods=["POST"])
@admin_required
def delete_file(file_id):
    pdf_file = PDFFile.query.get_or_404(file_id)
    chapter_id = pdf_file.chapter_id

    # حذف الملف الفعلي من القرص إن وجد
    filepath = os.path.join(current_app.config["UPLOAD_FOLDER"], pdf_file.filename)
    if os.path.exists(filepath):
        os.remove(filepath)

    db.session.delete(pdf_file)
    db.session.commit()
    flash("تم حذف الملف بنجاح.", "info")
    return redirect(url_for("admin.manage_files", chapter_id=chapter_id))
