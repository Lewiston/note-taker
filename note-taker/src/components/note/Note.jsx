import React, { useEffect, useState } from "react";
import "./Note.css";

const Note = ({ noteID, modalState }) => {
  const [note, setNote] = useState({});

  useEffect(() => {
    fetchNote();
  }, []);

  function fetchNote() {
    fetch(`http://127.0.0.1:5000/notes/${noteID}`)
      .then((res) => res.json())
      .then((data) => {
        console.log(data);
        setNote(data);
      })
      .catch((err) => console.error("Error:", err));
  }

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
