"""Entry point Vercel looks for (app.py). The app itself lives in noteTakerDB.py."""

from noteTakerDB import app  # noqa: F401

if __name__ == "__main__":
    app.run(debug=True)
