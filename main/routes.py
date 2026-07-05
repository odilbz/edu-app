from flask import (
    Blueprint, render_template, abort, send_from_directory, current_app
)
from flask_login import login_required

from models import Stage, Subject, Chapter, PDFFile

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
@login_required
def home():
    stages = Stage.query.order_by(Stage.order).all()
    return render_template("student/stages.html", stages=stages)


@main_bp.route("/stage/<int:stage_id>")
@login_required
def view_stage(stage_id):
    stage = Stage.query.get_or_404(stage_id)
    return render_template("student/subjects.html", stage=stage)


@main_bp.route("/subject/<int:subject_id>")
@login_required
def view_subject(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    return render_template("student/chapters.html", subject=subject)


@main_bp.route("/chapter/<int:chapter_id>")
@login_required
def view_chapter(chapter_id):
    chapter = Chapter.query.get_or_404(chapter_id)
    return render_template("student/files.html", chapter=chapter)


@main_bp.route("/pdf/view/<int:file_id>")
@login_required
def view_pdf(file_id):
    """صفحة تعرض ملف PDF داخل التطبيق عبر عارض المتصفح."""
    pdf_file = PDFFile.query.get_or_404(file_id)
    return render_template("student/pdf_view.html", pdf_file=pdf_file)


@main_bp.route("/pdf/raw/<int:file_id>")
@login_required
def serve_pdf(file_id):
    """يخدم الملف الفعلي من مجلد uploads (محمي بتسجيل الدخول)."""
    pdf_file = PDFFile.query.get_or_404(file_id)
    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"], pdf_file.filename, as_attachment=False
    )
