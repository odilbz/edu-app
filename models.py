from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(UserMixin, db.Model):
    """جدول المستخدمين: طالب أو مدير (admin)."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # 'admin' أو 'student'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return f"<User {self.email}>"


class Stage(db.Model):
    """المرحلة الدراسية (مثال: السنة الأولى ثانوي)."""
    __tablename__ = "stages"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    order = db.Column(db.Integer, default=0)  # لترتيب العرض

    subjects = db.relationship(
        "Subject", backref="stage", cascade="all, delete-orphan", lazy=True,
        order_by="Subject.order"
    )

    def __repr__(self):
        return f"<Stage {self.name}>"


class Subject(db.Model):
    """المادة الدراسية (مثال: الرياضيات)، تابعة لمرحلة."""
    __tablename__ = "subjects"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    order = db.Column(db.Integer, default=0)
    stage_id = db.Column(db.Integer, db.ForeignKey("stages.id"), nullable=False)

    chapters = db.relationship(
        "Chapter", backref="subject", cascade="all, delete-orphan", lazy=True,
        order_by="Chapter.order"
    )

    def __repr__(self):
        return f"<Subject {self.name}>"


class Chapter(db.Model):
    """الفصل/الدرس، تابع لمادة."""
    __tablename__ = "chapters"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    order = db.Column(db.Integer, default=0)
    subject_id = db.Column(db.Integer, db.ForeignKey("subjects.id"), nullable=False)

    files = db.relationship(
        "PDFFile", backref="chapter", cascade="all, delete-orphan", lazy=True,
        order_by="PDFFile.order"
    )

    def __repr__(self):
        return f"<Chapter {self.name}>"


class PDFFile(db.Model):
    """ملف PDF تابع لفصل معيّن."""
    __tablename__ = "pdf_files"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    filename = db.Column(db.String(255), nullable=False)  # الاسم الفعلي المخزن على القرص
    order = db.Column(db.Integer, default=0)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    chapter_id = db.Column(db.Integer, db.ForeignKey("chapters.id"), nullable=False)

    def __repr__(self):
        return f"<PDFFile {self.title}>"
