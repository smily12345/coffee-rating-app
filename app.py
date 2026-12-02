"""Flask application for the Coffee Rating voting website."""

from flask import Flask, jsonify, render_template

from database import get_all_coffees, initialize_database, vote_for_coffee

app = Flask(__name__)

# Create the SQLite database and seed its coffee list when the app starts.
initialize_database()


@app.get("/")
def home():
    """Render the page; coffee and vote data is loaded from the API."""
    return render_template("index.html")


@app.get("/api/coffees")
def coffees():
    """Return every coffee, including its current database vote count."""
    return jsonify(get_all_coffees())


@app.post("/api/coffees/<int:coffee_id>/vote")
def vote(coffee_id):
    """Add one vote for an existing coffee, or report that it was not found."""
    updated_votes = vote_for_coffee(coffee_id)
    if updated_votes is None:
        return jsonify({"error": "Coffee not found."}), 404
    return jsonify({"id": coffee_id, "votes": updated_votes})


if __name__ == "__main__":
    # Debug mode is convenient for local learning; use a production server to deploy.
    app.run(debug=True)
