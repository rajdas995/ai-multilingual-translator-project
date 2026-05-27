from datetime import datetime
from app.database import db


class Translation(db.Model):
    __tablename__ = "translations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    source_text = db.Column(db.Text, nullable=False)
    translated_text = db.Column(db.Text)
    source_language = db.Column(db.String(10), nullable=False)
    target_language = db.Column(db.String(10), nullable=False)
    detected_language = db.Column(db.String(10))
    engine_used = db.Column(db.String(50), default="argostranslate")
    status = db.Column(db.String(20), default="success")
    error_message = db.Column(db.Text)
    char_count = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "source_text": self.source_text,
            "translated_text": self.translated_text,
            "source_language": self.source_language,
            "target_language": self.target_language,
            "detected_language": self.detected_language,
            "engine_used": self.engine_used,
            "status": self.status,
            "char_count": self.char_count,
            "created_at": self.created_at.isoformat()
        }
