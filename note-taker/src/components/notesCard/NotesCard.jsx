import React, { useEffect, useState } from "react";
import "./NotesCard.css";
import { fetchNotes, createNote, removeNote } from "../../api";
import Note from "../note/Note";
import { AiOutlineDelete } from "react-icons/ai";
import { AiOutlineEdit } from "react-icons/ai";
import { AiOutlineCalendar } from "react-icons/ai";
import { AiOutlineClockCircle } from "react-icons/ai";

// import clock from "/menu.svg";
// import calendar from "/web.svg";
// import edit from "/menu.svg";
// import del from "/web.svg";

// const notes = [
//   {
//     id: 1,
//     title: "Note taker Title 1",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 2,
//     title: "Note taker Title 2",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 3,
//     title: "Note taker Title 3",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 4,
//     title: "Note taker Title 4",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 5,
//     title: "Note taker Title 5",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 6,
//     title: "Note taker Title 6",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 7,
//     title: "Note taker Title 7",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 8,
//     title: "Note taker Title 8",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 9,
//     title: "Note taker Title 9",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 10,
//     title: "Note taker Title 10",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },

//   {
//     id: 11,
//     title: "Note taker Title 11",
//     desc: `Lorem ipsum dolor sit amet consectetur adipisicing elit. Provident
//   veritatis esse iusto quod, non et nostrum.`,
//     time: "Monday 12:30pm",
//     created: "November 28 12:30pm",
//   },
// ];

const NotesCard = () => {
  // Connecting to backend

  const [notes, setNotes] = useState([]);
  const [title, setTitle] = useState("");
  const [desc, setDesc] = useState("");
  const [time, setTime] = useState("");
  const [modalState, setModalState] = useState(false);
  const [noteID, setNoteID] = useState(null);

  //

  async function getNotes() {
    try {
      setNotes(await fetchNotes());
    } catch (err) {
      console.error(err);
    }
  }

  // Load the notes once when the page opens
  useEffect(() => {
    fetchNotes()
      .then(setNotes)
      .catch((err) => console.error(err));
  }, []);

  // function fetchNotes() {
  //   fetch("http://127.0.0.1:5000/notes")
  //     .then((res) => res.json())
  //     .then((data) => {
  //       console.log(data);
  //       setNotes(data);
  //     })
  //     .catch((err) => console.error("Error:", err));
  // }

  const addNote = async (e) => {
    e.preventDefault();
    const newNote = { title: title, desc: desc, time: time };

    try {
      await createNote(newNote);
      alert("Note added!");
      getNotes();
    } catch (err) {
      // Shows the backend's message, e.g. when the daily limit is reached
      alert(err.message);
    }
  };

  function closeModal() {
    setModalState(false);
  }

  const deleteNote = async (noteID) => {
    try {
      await removeNote(noteID);
      getNotes();
      alert("Note Deleted!");
    } catch (err) {
      alert(err.message);
    }
  };

  return (
    <>
      <div className={modalState ? "max-height" : "content"}>
        <h1>Note Taker App</h1>

        <form action="" method="POST">
          <input
            className="form-title"
            type="text"
            placeholder="Note title"
            required
            name="title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
          />
          <input
            className="desc"
            type="text"
            placeholder="Note description"
            required
            name="desc"
            value={desc}
            onChange={(e) => setDesc(e.target.value)}
          />
          <input
            type="time"
            required
            name="time"
            value={time}
            onChange={(e) => setTime(e.target.value)}
          />
          <button type="submit" onClick={(e) => addNote(e)}>
            Add New Note
          </button>
        </form>

        <div className="notes">
          {notes.map((n) => (
            <div
              key={n.id}
              onClick={() => {
                setModalState(true);
                setNoteID(n.id);
              }}
            >
              <Card note={n} deleteNote={deleteNote} />
            </div>
          ))}
        </div>
      </div>
      {modalState && <Note noteID={noteID} modalState={closeModal} />}
    </>
  );
};

export const Card = ({ note, deleteNote }) => {
  return (
    <div className="container">
      <div className="heading">
        <h3 className="title">{note.title}</h3>
        <div className="actions" onClick={(e) => e.stopPropagation()}>
          <AiOutlineEdit className="img" />
          <AiOutlineDelete
            className="img"
            onClick={() => deleteNote(note.id)}
          />
          {/* <img src={edit} alt="" /> */}
          {/* <img src={del} alt="" /> */}
        </div>
      </div>

      <p>{note.desc}</p>
      <div className="details">
        <div className="detail">
          <p>Execution Time</p>
          <div className="icon-detail">
            <AiOutlineClockCircle className="img" />

            {/* <img src={clock} alt="" /> */}
            <h4>{note.time}</h4>
          </div>
        </div>
        <div className="detail">
          <p>Time Created</p>
          <div className="icon-detail">
            <AiOutlineCalendar className="img" />

            {/* <img src={calendar} alt="" /> */}
            <h4>{note.created}</h4>
          </div>
        </div>
      </div>
    </div>
  );
};

export default NotesCard;
