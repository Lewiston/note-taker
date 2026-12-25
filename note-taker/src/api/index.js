// The backend's address: set VITE_API_URL in Vercel (or in note-taker/.env for local dev,
// e.g. VITE_API_URL=http://localhost:5000).
const API_URL = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");

// The backend answers errors with { "error": "..." }; turn that into a thrown Error.
async function request(path, options) {
  const response = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await response.json().catch(() => null);
  if (!response.ok) {
    throw new Error(body?.error ?? "Something went wrong. Please try again.");
  }
  return body;
}

export const fetchNotes = () => request("/notes");

export const fetchNote = (id) => request(`/notes/${id}`);

export const createNote = (note) =>
  request("/notes", { method: "POST", body: JSON.stringify(note) });

export const removeNote = (id) => request(`/notes/${id}`, { method: "DELETE" });
