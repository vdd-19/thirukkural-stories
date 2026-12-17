
import sqlite3
import os

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from google import genai


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY")

# Connect to Gemini
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

def get_db_connection():

    db_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "database",
        "thirukkural.db"
    )

    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    return connection


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        if not username or not email or not password:
            return render_template(
                "register.html",
                error="All fields are required."
            )

        if len(password) < 8:
            return render_template(
                "register.html",
                error="Password must contain at least 8 characters."
            )

        password_hash = generate_password_hash(password)

        connection = get_db_connection()

        try:
            connection.execute("""
                INSERT INTO users (username, email, password_hash)
                VALUES (?, ?, ?)
            """, (username, email, password_hash))

            connection.commit()

            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            return render_template(
                "register.html",
                error="This email is already registered. Please sign in."
            )

        finally:
            connection.close()

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        connection = get_db_connection()

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        connection.close()

        if user and check_password_hash(user["password_hash"], password):

            session["user_id"] = user["id"]
            session["username"] = user["username"]

            return redirect(url_for("home"))

        return render_template(
            "login.html",
            error="Invalid email or password. Please try again."
        )

    return render_template("login.html")
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))

@app.route("/favorite/<int:number>", methods=["POST"])
def add_favorite(number):

    if "user_id" not in session:
        return jsonify({"error": "Please sign in first."}), 401

    connection = get_db_connection()

    try:
        user_id = session["user_id"]

        favorite = connection.execute("""
            SELECT 1 FROM favorite_kurals
            WHERE user_id = ? AND kural_number = ?
        """, (user_id, number)).fetchone()

        if favorite:
            connection.execute("""
                DELETE FROM favorite_kurals
                WHERE user_id = ? AND kural_number = ?
            """, (user_id, number))

            connection.commit()

            return jsonify({
                "message": "Kural removed from favorites.",
                "is_favorite": False
            })

        else:
            connection.execute("""
                INSERT INTO favorite_kurals (user_id, kural_number)
                VALUES (?, ?)
            """, (user_id, number))

            connection.commit()

            return jsonify({
                "message": "Kural added to favorites!",
                "is_favorite": True
            })

    finally:
        connection.close()

@app.route("/my-favorites")
def my_favorites():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        favorites = connection.execute("""
            SELECT kurals.*
            FROM favorite_kurals
            JOIN kurals
            ON favorite_kurals.kural_number = kurals.number
            WHERE favorite_kurals.user_id = ?
            ORDER BY favorite_kurals.saved_at DESC
        """, (session["user_id"],)).fetchall()

        stories = connection.execute("""
            SELECT *
            FROM saved_stories
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (session["user_id"],)).fetchall()

        return render_template(
            "library.html",
            favorites=favorites,
            stories=stories
        )

    finally:
        connection.close()

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    favorites = connection.execute("""
        SELECT kurals.*
        FROM favorite_kurals
        JOIN kurals
        ON favorite_kurals.kural_number = kurals.number
        WHERE favorite_kurals.user_id = ?
        ORDER BY favorite_kurals.saved_at DESC
    """, (session["user_id"],)).fetchall()

    connection.close()

    return render_template(
        "library.html",
        favorites=favorites
    )

@app.route("/my-stories")
def my_stories():

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        stories = connection.execute("""
            SELECT *
            FROM saved_stories
            WHERE user_id = ?
            ORDER BY created_at DESC
        """, (session["user_id"],)).fetchall()

        return render_template(
            "library.html",
            favorites=[],
            stories=stories
        )

    finally:
        connection.close()

@app.route("/remove-favorite/<int:number>", methods=["POST"])
def remove_favorite(number):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    connection.execute("""
        DELETE FROM favorite_kurals
        WHERE user_id = ? AND kural_number = ?
    """, (session["user_id"], number))

    connection.commit()
    connection.close()

    return redirect(url_for("my_favorites"))

@app.route("/save-story", methods=["POST"])
def save_story():

    if "user_id" not in session:
        return jsonify({"error": "Please sign in first."}), 401

    data = request.get_json()

    number = data.get("number")
    language = data.get("language")
    story_type = data.get("storyType")
    story_text = data.get("story")

    if not number or not story_text:
        return jsonify({"error": "Story details are missing."}), 400

    connection = get_db_connection()

    try:
        connection.execute("""
            INSERT INTO saved_stories
            (user_id, kural_number, language, story_type, story_text)
            VALUES (?, ?, ?, ?, ?)
        """, (
            session["user_id"],
            number,
            language,
            story_type,
            story_text
        ))

        connection.commit()

        return jsonify({
            "message": "Story saved to your library!"
        })

    finally:
        connection.close()

@app.route("/remove-story/<int:story_id>", methods=["POST"])
def remove_story(story_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    try:
        connection.execute("""
            DELETE FROM saved_stories
            WHERE id = ? AND user_id = ?
        """, (story_id, session["user_id"]))

        connection.commit()

        return redirect(url_for("my_favorites"))

    finally:
        connection.close()


@app.route("/kural/<int:number>")
def get_kural(number):
    connection = get_db_connection()

    kural = connection.execute(
        "SELECT * FROM kurals WHERE number = ?", (number,)
    ).fetchone()

    if kural is None:
        connection.close()
        return jsonify({"error": "Kural not found"}), 404

    kural_data = dict(kural)

    user_id = session.get("user_id")

    if user_id:
        favorite = connection.execute("""
            SELECT 1 FROM favorite_kurals
            WHERE user_id = ? AND kural_number = ?
        """, (user_id, number)).fetchone()

        kural_data["is_favorite"] = favorite is not None
    else:
        kural_data["is_favorite"] = False

    connection.close()

    return jsonify(kural_data)


@app.route("/chapters")
def get_chapters():
    connection = get_db_connection()

    chapters = connection.execute("""
        SELECT
            chapter_tamil,
            chapter_english,
            MIN(number) AS start_number,
            MAX(number) AS end_number,
            COUNT(*) AS total_kurals
        FROM kurals
        GROUP BY chapter_tamil, chapter_english
        ORDER BY start_number
    """).fetchall()

    connection.close()

    return jsonify([dict(chapter) for chapter in chapters])


@app.route("/chapter-page/<int:start_number>")
def chapter_page(start_number):

    return render_template(
        "chapter.html",
        start_number=start_number
    )



@app.route("/chapter/<int:start_number>")
def get_chapter_kurals(start_number):

    connection = get_db_connection()

    kurals = connection.execute("""
        SELECT *
        FROM kurals
        WHERE number BETWEEN ? AND ?
        ORDER BY number
    """, (start_number, start_number + 9)).fetchall()

    if not kurals:
        connection.close()
        return jsonify({"error": "Chapter not found"}), 404

    user_id = session.get("user_id")

    chapter_data = []

    for kural in kurals:

        kural_data = dict(kural)

        if user_id:
            favorite = connection.execute("""
                SELECT 1 FROM favorite_kurals
                WHERE user_id = ? AND kural_number = ?
            """, (user_id, kural_data["number"])).fetchone()

            kural_data["is_favorite"] = favorite is not None

        else:
            kural_data["is_favorite"] = False

        chapter_data.append(kural_data)

    connection.close()

    return jsonify(chapter_data)

@app.route("/generate-story", methods=["POST"])

def generate_story():
    if client is None:
        return jsonify({"error": "Gemini API key is missing."}), 500

    data = request.get_json()

    number = data.get("number")
    language = data.get("language")
    story_type = data.get("storyType")

    connection = get_db_connection()

    kural = connection.execute(
        "SELECT * FROM kurals WHERE number = ?", (number,)
    ).fetchone()

    connection.close()

    if kural is None:
        return jsonify({"error": "Kural not found"}), 404

    prompt = f"""
    You are a creative storyteller inspired by Thirukkural.

    Thirukkural number: {kural['number']}
    Original Kural: {kural['kural_tamil']}
    English translation: {kural['translation']}
    Meaning: {kural['explanation']}

    Write an original {story_type} story in {language}.

    Requirements:
    1. Preserve the original moral and meaning of the Kural.
    2. Make the story interesting and easy to understand.
    3. Include a suitable title.
    4. End with a clear moral.
    5. Do not change the original meaning.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return jsonify({"story": response.text})

    except Exception as error:
        app.logger.exception("Story generation failed")
        return jsonify({"error": "Story generation failed. Please try again."}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
    
    
    
    
    
    
    
    
