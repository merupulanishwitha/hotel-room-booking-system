from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from datetime import date, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, template_folder=".")
app.secret_key = "grand-hotel-simple-key"
DB = "hotel.db"

ROOMS = {
    "Single": {"total": 10, "guests": 1, "price": 1500},
    "Double": {"total": 12, "guests": 2, "price": 2300},
    "Family": {"total": 15, "guests": 5, "price": 3500}
}

def connect():
    return sqlite3.connect(DB)

def create_tables():
    db = connect()
    db.execute("""CREATE TABLE IF NOT EXISTS users
                  (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT)""")
    db.execute("""CREATE TABLE IF NOT EXISTS bookings
                  (id INTEGER PRIMARY KEY, user_id INTEGER, room TEXT,
                   guests INTEGER, check_in TEXT, check_out TEXT, total INTEGER)""")
    db.commit()
    db.close()

def available_rooms(room, check_in, check_out):
    db = connect()
    booked = db.execute(
        """SELECT COUNT(*) FROM bookings
           WHERE room=? AND check_in < ? AND check_out > ?""",
        (room, check_out, check_in)
    ).fetchone()[0]
    db.close()
    return ROOMS[room]["total"] - booked

@app.route("/")
def home():
    today = date.today().isoformat()
    check_in = request.args.get("check_in", today)
    check_out = request.args.get("check_out", (date.today() + timedelta(days=1)).isoformat())

    try:
        if date.fromisoformat(check_in) < date.today() or date.fromisoformat(check_out) <= date.fromisoformat(check_in):
            raise ValueError
    except ValueError:
        check_in = today
        check_out = (date.today() + timedelta(days=1)).isoformat()

    room_list = []
    for name, details in ROOMS.items():
        room_list.append({
            "name": name,
            "price": details["price"],
            "total": details["total"],
            "guests": details["guests"],
            "available": available_rooms(name, check_in, check_out)
        })

    return render_template("index.html", rooms=room_list, check_in=check_in,
                           check_out=check_out, today=today, user=session.get("user"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or len(password) < 6:
            flash("Enter your name and a password with at least 6 characters.")
            return redirect("/register")

        db = connect()
        try:
            db.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                       (name, email, generate_password_hash(password)))
            db.commit()
        except sqlite3.IntegrityError:
            flash("This email is already registered.")
            db.close()
            return redirect("/register")
        db.close()
        flash("Account created. Please log in.")
        return redirect("/login")

    return render_template("register.html", user=session.get("user"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        db = connect()
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        db.close()

        if user and check_password_hash(user[3], password):
            session["user"] = user[1]
            session["user_id"] = user[0]
            return redirect("/")
        flash("Email or password is incorrect.")
    return render_template("login.html", user=session.get("user"))

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/book", methods=["POST"])
def book():
    if "user_id" not in session:
        flash("Please log in before booking.")
        return redirect("/login")

    room = request.form["room"]
    check_in = request.form["check_in"]
    check_out = request.form["check_out"]
    guests = int(request.form["guests"])

    if room not in ROOMS:
        flash("Please select a valid room.")
        return redirect("/")

    try:
        start = date.fromisoformat(check_in)
        end = date.fromisoformat(check_out)
        if start < date.today() or end <= start:
            raise ValueError
    except ValueError:
        flash("Please select valid dates.")
        return redirect("/")

    if guests < 1 or guests > ROOMS[room]["guests"]:
        flash("Guest count is more than the room limit.")
        return redirect("/")

    if available_rooms(room, check_in, check_out) <= 0:
        flash("Sorry, this room type is full for these dates.")
        return redirect("/")

    nights = (end - start).days
    total = nights * ROOMS[room]["price"]

    db = connect()
    db.execute("""INSERT INTO bookings(user_id,room,guests,check_in,check_out,total)
                  VALUES(?,?,?,?,?,?)""",
               (session["user_id"], room, guests, check_in, check_out, total))
    db.commit()
    db.close()
    flash("Booking successful! Total price: â‚¹" + str(total))
    return redirect("/bookings")

@app.route("/bookings")
def bookings():
    if "user_id" not in session:
        return redirect("/login")

    db = connect()
    rows = db.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY id DESC",
                      (session["user_id"],)).fetchall()
    db.close()
    return render_template("bookings.html", bookings=rows, user=session.get("user"))

@app.route("/cancel/<int:booking_id>")
def cancel(booking_id):
    if "user_id" not in session:
        return redirect("/login")
    db = connect()
    db.execute("DELETE FROM bookings WHERE id=? AND user_id=?",
               (booking_id, session["user_id"]))
    db.commit()
    db.close()
    flash("Booking cancelled.")
    return redirect("/bookings")

@app.route("/style.css")
def style():
    from flask import send_from_directory
    return send_from_directory(".", "style.css")

if __name__ == "__main__":
    create_tables()
    app.run(host="0.0.0.0", port=5000, debug=False)
