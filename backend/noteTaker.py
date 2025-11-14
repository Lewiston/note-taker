# Build a simple web app that lets you add, view, update and delete notes — like a lightweight “Notepad” in your browser.

# Now, we will start with the backend 

from flask import Flask, jsonify, request


app = Flask(__name__)

# Mock data
notes = [
    {"id": 1, "title": "Alice", "desc": "Python", "time": "12:00 PM"},
    {"id": 2, "title": "Bob", "desc": "Flask", "time": "1:30 PM"}
]

@app.route('/')
def home():
    return "Welcome to the note taker app"

@app.route('/notes', methods=['POST'])
def create_notes():
    data = request.get_json()
    new_id = len(notes) + 1
    new_notes = {"id": new_id, "title": data["title"], "desc": data["desc"], "time": data["time"]}
    notes.append(new_notes)
    return jsonify(new_notes), 201
    


@app.route('/notes', methods=['GET'])
def get_notes():
    return jsonify(notes), 200


@app.route('/notes/<int:id>', methods=['GET'])
def get_note(id):
    for note in notes:
        if note["id"] == id:
            return jsonify(note)
    return jsonify({"error": "note not found"}), 404


@app.route('/notes/<int:id>', methods=['PUT'])
def update_note(id):
    data = request.get_json()
    for note in notes:
        if note["id"] == id:
            note["title"] = data.get("title", note["title"])
            note["desc"] = data.get("desc", note["desc"])
            note["time"] = data.get("time", note["time"])
            return jsonify(note), 200
    return jsonify({"error": "note not found"}), 404


@app.route('/notes/<int:id>', methods=['DELETE'])
def delete_note(id):
    for note in notes:
        if note["id"] == id:
            notes.remove(note)
            return jsonify({"message": "note deleted"}), 200
    return jsonify({"error": "note not found"}), 404



if __name__ == '__main__':
    app.run(debug=True)