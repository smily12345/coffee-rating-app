# Coffee Rating

A small, beginner-friendly coffee voting website built with Flask, vanilla JavaScript, and SQLite. Votes are saved in `coffee_rating.db`, so they remain when you restart the server.

## Requirements

- Python 3.9 or newer
- pip

## Install and run

Open a terminal in this project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

If PowerShell blocks virtual environment activation, use Command Prompt with `\.venv\Scripts\activate.bat`, or run the environment's Python directly with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` and `.\.venv\Scripts\python.exe app.py`.

Then open **http://127.0.0.1:5000** in your browser. The database and `coffees` table are created automatically on startup, and missing starter coffees are inserted without changing existing vote totals.

## How voting works

1. The browser requests `GET /api/coffees`; Flask reads the coffee rows from SQLite and returns JSON.
2. When a Vote button is clicked, `static/script.js` sends `POST /api/coffees/<id>/vote` with Fetch and temporarily disables that button.
3. Flask validates the ID by running a parameterized `UPDATE coffees SET votes = votes + 1 WHERE id = ?`. SQLite changes exactly one existing row; an unknown ID returns HTTP 404.
4. Flask returns the saved vote total as JSON. JavaScript updates that card and reloads the coffee list to recalculate total votes and the current favourite without a page refresh.

The images and typefaces use public image/font CDNs; voting and all application data run locally without paid APIs.
