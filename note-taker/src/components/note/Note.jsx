import React, { useEffect, useState } from "react";
import "./Note.css";
import { fetchNote } from "../../api";

const Note = ({ noteID, modalState }) => {
  const [note, setNote] = useState({});

  // Load the note whenever the opened note changes
  useEffect(() => {
    fetchNote(noteID)
      .then((data) => setNote(data))
      .catch((err) => console.error("Error:", err));
  }, [noteID]);

  return (
    <>
      <div className="modal" onClick={modalState}></div>
      <div className="note">
        <h2 className="modal-title">{note.title}</h2>
        <p className="modal-desc">{note.desc}</p>
        <div className="modal-detail">
          <p>{note.time}</p>
          <p>{note.created}</p>
        </div>
      </div>
    </>
  );
};

export default Note;
