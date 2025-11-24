from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import desc

app = Flask(__name__)
CORS(app) 

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:pasword@localhost/NoteTakerDB'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)



class Note(db.Model):
    __tablename__ = 'notes'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    desc = db.Column(db.String(100), nullable=False)
    time = db.Column(db.String(100), nullable=False)
    created = db.Column(db.DateTime, nullable=False, default=datetime.now)

    def to_dict(self):
        return {"id": self.id, "title": self.title.title(), "desc": self.desc.capitalize(), "time": self.time, "created": self.created}
    

@app.route('/notes', methods=['POST'])
def add_note():
    data = request.get_json()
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
    note = Note.query.get(id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    return jsonify(note.to_dict()), 200


# @app.route('/notes', methods=['GET'])
# def get_note(id):
#     User.query.filter_by(username='alice').first()
#     User.query.filter(User.email.like('%@example.com')).all() 

#     note = Note.query.get(id)
#     if not note:
#         return jsonify({"error": "Note not found"}), 404
#     return jsonify(note.to_dict()), 200


@app.route('/notes/<int:id>', methods=['PUT'])
def update_note(id):
    data = request.get_json()
    note = Note.query.get(id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    note.title = data.get('title', note.title)
    note.desc = data.get('desc', note.desc)
    note.time = data.get('time', note.time)
    # note.created = datetime.now
    db.session.commit()
    return jsonify(note.to_dict()), 200


@app.route('/notes/<int:id>', methods=['DELETE'])
def delete_note(id):
    note = Note.query.get(id)
    if not note:
        return jsonify({"error": "Note not found"}), 404
    db.session.delete(note)
    db.session.commit()
    return jsonify({"message": "Note deleted successfully"}), 200




if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
