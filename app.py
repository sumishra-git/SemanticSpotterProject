import os
from flask import Flask, request, render_template, session
from jiraSpotter import embed_and_store, query_pipeline, format_answer
from config import FLASK_SECRET_KEY

app = Flask(__name__)
app.secret_key = FLASK_SECRET_KEY

# -----------------------------
# Load & embed Jira data
# -----------------------------
vectordb = embed_and_store()  # in-memory embedded documents

@app.route("/", methods=["GET", "POST"])
def home():
    # Reset history on GET (page load)
    if request.method == "GET":
        session["history"] = []

    result = None
    if request.method == "POST":
        user_query = request.form.get("query", "").strip()
        if user_query:
            # Pass vectordb to query pipeline
            extracted = query_pipeline(vectordb, user_query)
            result = format_answer(extracted, user_query)

            # Initialize history if missing
            if "history" not in session:
                session["history"] = []

            session["history"].append(f"<b>You:</b> {user_query}<br><b>Bot:</b> {result}")
            session.modified = True

    return render_template("index.html", history=session.get("history", []))

if __name__ == "__main__":
    app.run(debug=True)
