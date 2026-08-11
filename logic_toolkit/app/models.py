from datetime import datetime
from . import db

class History(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    module = db.Column(db.String(80), nullable=False)
    input_text = db.Column(db.Text, nullable=False)
    result_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
