import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# على Render: أنشئ Disk دائم واربطه بمسار مثل /var/data، ثم عيّن متغير البيئة
# DATA_DIR=/var/data من لوحة تحكم Render. بدون هذا، أي رفع ملفات أو حسابات
# جديدة تُمسح عند كل إعادة نشر (لأن نظام الملفات في Render مؤقت افتراضيًا).
DATA_DIR = os.environ.get("DATA_DIR", BASE_DIR)


class Config:
    # غيّر هذا المفتاح في بيئة الإنتاج إلى قيمة عشوائية طويلة عبر متغير بيئة SECRET_KEY
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-this-secret-key-in-production")

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(DATA_DIR, 'instance', 'app.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", os.path.join(DATA_DIR, "uploads"))
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # الحد الأقصى لحجم الملف: 50 ميجا
    ALLOWED_EXTENSIONS = {"pdf"}
