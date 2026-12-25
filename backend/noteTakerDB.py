from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import desc

from config import allowed_origins, database_url
from rate_limit import RateLimiter

app = Flask(__name__)
# Only the deployed frontend (and local dev) may call the API from a browser.
CORS(app, origins=allowed_origins())

# Database Configuration: DATABASE_URL is set by Neon on Vercel (or in your shell locally)
app.config['SQLALCHEMY_DATABASE_URI'] = database_url('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# Serverless databases close idle connections; check each one before use.
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'pool_pre_ping': True}

db = SQLAlchemy(app)
limiter = RateLimiter(db)



class Note(db.Model):
    __tablename__ = 'notes'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    desc = db.Column(db.String(100), nullable=False)
    time = db.Column(db.String(100), nullable=False)
    created = db.Column(db.DateTime, nullable=False, default=datetime.now)

    def to_dict(self):
        return {"id": self.id, "title": self.title.title(), "desc": self.desc.capitalize(), "time": self.time, "created": self.created}


# Create the tables on start-up: on Vercel the `__main__` block below never runs.
with app.app_context():
    db.create_all()


def missing_fields(data, fields):
    """Names of required fields that are absent or empty, for a clear 400."""
    return [f for f in fields if not str(data.get(f, '')).strip()]


@app.route('/notes', methods=['POST'])
@limiter.limit_writes
def add_note():
    data = request.get_json(silent=True) or {}
    missing = missing_fields(data, ['title', 'desc', 'time'])
    if missing:
        return jsonify({"error": f"Missing {', '.join(missing)}."}), 400
    new_note = Note(title=data['title'].lower(), desc=data['desc'], time=data['time'])
    db.session.add(new_note)
    db.session.commit()
    return jsonify(new_note.to_dict()), 201


@app.route('/notes', methods=['GET'])
def get_notes():
    search = request.args.get('title')
    if search:
        search = search.lower()
        all_notes = Note.query.filter(Note.title.like(f'%{search}%')).order_by(Note.title)

        return jsonify([note.to_dict() for note in all_notes]), 200

    
    all_notes = Note.query.order_by(desc(Note.title)).all()

    return jsonify([note.to_dict() for note in all_notes]), 200


@app.route('/notes/<int:id>', methods=['GET'])
def get_note(id):
    note = db.session.get(Note, id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    return jsonify(note.to_dict()), 200


# @app.route('/notes', methods=['GET'])
# def get_note(id):
#     User.query.filter_by(username='alice').first()
#     User.query.filter(User.email.like('%@example.com')).all() 

#     note = db.session.get(Note, id)
#     if not note:
#         return jsonify({"error": "Note not found"}), 404
#     return jsonify(note.to_dict()), 200


@app.route('/notes/<int:id>', methods=['PUT'])
@limiter.limit_writes
def update_note(id):
    data = request.get_json(silent=True) or {}
    note = db.session.get(Note, id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    note.title = data.get('title', note.title)
    note.desc = data.get('desc', note.desc)
    note.time = data.get('time', note.time)
    # note.created = datetime.now
    db.session.commit()
    return jsonify(note.to_dict()), 200


@app.route('/notes/<int:id>', methods=['DELETE'])
@limiter.limit_writes
def delete_note(id):
    note = db.session.get(Note, id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    db.session.delete(note)
    db.session.commit()
    return jsonify({"message": "Note deleted successfully"}), 200




if __name__ == '__main__':
    app.run(debug=True)
