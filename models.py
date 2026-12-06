from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class Bookmark(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    priority = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class EnhancedFeatureEntity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=True)
    url = db.Column(db.String(500), nullable=True)
    priority = db.Column(db.Integer, default=1)
    name = db.Column(db.String(200), nullable=True)
    description = db.Column(db.Text, nullable=True)
    enabled = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __init__(self, **kwargs):
        if 'title' in kwargs and 'name' not in kwargs:
            kwargs['name'] = kwargs['title']
        elif 'name' in kwargs and 'title' not in kwargs:
            kwargs['title'] = kwargs['name']
        super().__init__(**kwargs)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "url": self.url,
            "priority": self.priority,
            "name": self.name,
            "description": self.description,
            "enabled": self.enabled,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data.get("title"),
            url=data.get("url"),
            priority=data.get("priority", 1),
            name=data.get("name"),
            description=data.get("description"),
            enabled=data.get("enabled", True)
        )
