# Grand Hotel Booking Application ? Low-Level Design

This reference includes every physical source line from every listed file. Each row gives the source line number, its exact text, and its purpose. Blank lines are included and identified as separators.

## `app.py` ? line-by-line reference

| Line | Source | Explanation |
|---:|---|---|
| 1 | `from flask import Flask, render_template, request, redirect, session, flash` | Imports Flask and helpers for requests, templates, redirects, sessions, and messages. |
| 2 | `import sqlite3` | Imports Python SQLite database support. |
| 3 | `from datetime import date, timedelta` | Imports date parsing and arithmetic helpers. |
| 4 | `from werkzeug.security import generate_password_hash, check_password_hash` | Imports password hashing and hash verification functions. |
| 5 | `` | Blank separator; no runtime effect. |
| 6 | `app = Flask(__name__, template_folder=".")` | Creates the Flask application and configures template lookup. |
| 7 | `app.secret_key = "grand-hotel-simple-key"` | Sets the key Flask uses to sign session cookies. |
| 8 | `DB = "hotel.db"` | Sets the local SQLite database filename. |
| 9 | `` | Blank separator; no runtime effect. |
| 10 | `# Room details: total rooms, guest limit and price per night` | Comment: Room details: total rooms, guest limit and price per night |
| 11 | `ROOMS = {` | Begins the room-type configuration dictionary. |
| 12 | `    "Single": {"total": 10, "guests": 1, "price": 1500},` | Configures Single room count, guest limit, and nightly price. |
| 13 | `    "Double": {"total": 12, "guests": 2, "price": 2300},` | Configures Double room count, guest limit, and nightly price. |
| 14 | `    "Family": {"total": 15, "guests": 5, "price": 3500}` | Configures Family room count, guest limit, and nightly price. |
| 15 | `}` | Continues the current function or expression; see the function notes below. |
| 16 | `` | Blank separator; no runtime effect. |
| 17 | `def connect():` | Defines connect(): opens the configured SQLite database. |
| 18 | `    return sqlite3.connect(DB)` | Returns a calculated value or HTTP response to the caller. |
| 19 | `` | Blank separator; no runtime effect. |
| 20 | `def create_tables():` | Defines create_tables(): creates the user and booking tables if absent. |
| 21 | `    db = connect()` | Continues the current function or expression; see the function notes below. |
| 22 | `    db.execute("""CREATE TABLE IF NOT EXISTS users` | Defines the SQLite users table and unique email field. |
| 23 | `                  (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT)""")` | Defines the SQLite users table and unique email field. |
| 24 | `    db.execute("""CREATE TABLE IF NOT EXISTS bookings` | Defines the SQLite bookings table and booking fields. |
| 25 | `                  (id INTEGER PRIMARY KEY, user_id INTEGER, room TEXT,` | Continues the current function or expression; see the function notes below. |
| 26 | `                   guests INTEGER, check_in TEXT, check_out TEXT, total INTEGER)""")` | Defines the SQLite bookings table and booking fields. |
| 27 | `    db.commit()` | Executes or commits the surrounding database operation. |
| 28 | `    db.close()` | Closes the SQLite connection and releases resources. |
| 29 | `` | Blank separator; no runtime effect. |
| 30 | `def available_rooms(room, check_in, check_out):` | Defines available_rooms(): counts overlapping reservations and subtracts them from configured room capacity. |
| 31 | `    db = connect()` | Continues the current function or expression; see the function notes below. |
| 32 | `    booked = db.execute(` | Continues the current function or expression; see the function notes below. |
| 33 | `        """SELECT COUNT(*) FROM bookings` | Queries bookings overlapping the requested stay dates. |
| 34 | `           WHERE room=? AND check_in < ? AND check_out > ?""",` | Continues the current function or expression; see the function notes below. |
| 35 | `        (room, check_out, check_in)` | Continues the current function or expression; see the function notes below. |
| 36 | `    ).fetchone()[0]` | Continues the current function or expression; see the function notes below. |
| 37 | `    db.close()` | Closes the SQLite connection and releases resources. |
| 38 | `    return ROOMS[room]["total"] - booked` | Returns a calculated value or HTTP response to the caller. |
| 39 | `` | Blank separator; no runtime effect. |
| 40 | `@app.route("/")` | Registers the next handler for this URL and HTTP method or methods. |
| 41 | `def home():` | Defines home(): validates search dates, calculates availability, and renders the home page. |
| 42 | `    today = date.today().isoformat()` | Continues the current function or expression; see the function notes below. |
| 43 | `    check_in = request.args.get("check_in", today)` | Continues the current function or expression; see the function notes below. |
| 44 | `    check_out = request.args.get("check_out", (date.today() + timedelta(days=1)).isoformat())` | Continues the current function or expression; see the function notes below. |
| 45 | `` | Blank separator; no runtime effect. |
| 46 | `    # Use safe default dates if the entered dates are invalid` | Comment: Use safe default dates if the entered dates are invalid |
| 47 | `    try:` | Begins a block where invalid date input may raise a ValueError. |
| 48 | `        if date.fromisoformat(check_in) < date.today() or date.fromisoformat(check_out) <= date.fromisoformat(check_in):` | Checks a condition that controls the following block. |
| 49 | `            raise ValueError` | Marks input as invalid so the surrounding handler can reject it. |
| 50 | `    except ValueError:` | Handles the exception raised by the corresponding try block. |
| 51 | `        check_in = today` | Continues the current function or expression; see the function notes below. |
| 52 | `        check_out = (date.today() + timedelta(days=1)).isoformat()` | Continues the current function or expression; see the function notes below. |
| 53 | `` | Blank separator; no runtime effect. |
| 54 | `    room_list = []` | Continues the current function or expression; see the function notes below. |
| 55 | `    for name, details in ROOMS.items():` | Iterates through configured room types to build page data. |
| 56 | `        room_list.append({` | Continues the current function or expression; see the function notes below. |
| 57 | `            "name": name,` | Continues the current function or expression; see the function notes below. |
| 58 | `            "price": details["price"],` | Continues the current function or expression; see the function notes below. |
| 59 | `            "total": details["total"],` | Continues the current function or expression; see the function notes below. |
| 60 | `            "guests": details["guests"],` | Continues the current function or expression; see the function notes below. |
| 61 | `            "available": available_rooms(name, check_in, check_out)` | Continues the current function or expression; see the function notes below. |
| 62 | `        })` | Continues the current function or expression; see the function notes below. |
| 63 | `` | Blank separator; no runtime effect. |
| 64 | `    return render_template("index.html", rooms=room_list, check_in=check_in,` | Renders a Jinja page with values required by its template. |
| 65 | `                           check_out=check_out, today=today, user=session.get("user"))` | Continues the current function or expression; see the function notes below. |
| 66 | `` | Blank separator; no runtime effect. |
| 67 | `@app.route("/register", methods=["GET", "POST"])` | Registers the next handler for this URL and HTTP method or methods. |
| 68 | `def register():` | Defines register(): renders the account form or validates and stores a new account with a password hash. |
| 69 | `    if request.method == "POST":` | Processes submitted form data only for an HTTP POST request. |
| 70 | `        name = request.form["name"].strip()` | Continues the current function or expression; see the function notes below. |
| 71 | `        email = request.form["email"].strip().lower()` | Continues the current function or expression; see the function notes below. |
| 72 | `        password = request.form["password"]` | Continues the current function or expression; see the function notes below. |
| 73 | `` | Blank separator; no runtime effect. |
| 74 | `        if not name or len(password) < 6:` | Checks a condition that controls the following block. |
| 75 | `            flash("Enter your name and a password with at least 6 characters.")` | Queues a message for display on the next page response. |
| 76 | `            return redirect("/register")` | Redirects the browser to the named route. |
| 77 | `` | Blank separator; no runtime effect. |
| 78 | `        db = connect()` | Continues the current function or expression; see the function notes below. |
| 79 | `        try:` | Begins a block where invalid date input may raise a ValueError. |
| 80 | `            db.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",` | Inserts registration values using parameterized SQL. |
| 81 | `                       (name, email, generate_password_hash(password)))` | Continues the current function or expression; see the function notes below. |
| 82 | `            db.commit()` | Executes or commits the surrounding database operation. |
| 83 | `        except sqlite3.IntegrityError:` | Handles the exception raised by the corresponding try block. |
| 84 | `            flash("This email is already registered.")` | Queues a message for display on the next page response. |
| 85 | `            db.close()` | Closes the SQLite connection and releases resources. |
| 86 | `            return redirect("/register")` | Redirects the browser to the named route. |
| 87 | `        db.close()` | Closes the SQLite connection and releases resources. |
| 88 | `        flash("Account created. Please log in.")` | Queues a message for display on the next page response. |
| 89 | `        return redirect("/login")` | Redirects the browser to the named route. |
| 90 | `` | Blank separator; no runtime effect. |
| 91 | `    return render_template("register.html", user=session.get("user"))` | Renders a Jinja page with values required by its template. |
| 92 | `` | Blank separator; no runtime effect. |
| 93 | `@app.route("/login", methods=["GET", "POST"])` | Registers the next handler for this URL and HTTP method or methods. |
| 94 | `def login():` | Defines login(): renders the login form or verifies credentials and creates session values. |
| 95 | `    if request.method == "POST":` | Processes submitted form data only for an HTTP POST request. |
| 96 | `        email = request.form["email"].strip().lower()` | Continues the current function or expression; see the function notes below. |
| 97 | `        password = request.form["password"]` | Continues the current function or expression; see the function notes below. |
| 98 | `        db = connect()` | Continues the current function or expression; see the function notes below. |
| 99 | `        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()` | Looks up an account by the submitted email. |
| 100 | `        db.close()` | Closes the SQLite connection and releases resources. |
| 101 | `` | Blank separator; no runtime effect. |
| 102 | `        if user and check_password_hash(user[3], password):` | Checks a condition that controls the following block. |
| 103 | `            session["user"] = user[1]` | Reads, updates, or clears Flask signed-session data. |
| 104 | `            session["user_id"] = user[0]` | Reads, updates, or clears Flask signed-session data. |
| 105 | `            return redirect("/")` | Redirects the browser to the named route. |
| 106 | `        flash("Email or password is incorrect.")` | Queues a message for display on the next page response. |
| 107 | `    return render_template("login.html", user=session.get("user"))` | Renders a Jinja page with values required by its template. |
| 108 | `` | Blank separator; no runtime effect. |
| 109 | `@app.route("/logout")` | Registers the next handler for this URL and HTTP method or methods. |
| 110 | `def logout():` | Defines logout(): clears the session and redirects to the home page. |
| 111 | `    session.clear()` | Reads, updates, or clears Flask signed-session data. |
| 112 | `    return redirect("/")` | Redirects the browser to the named route. |
| 113 | `` | Blank separator; no runtime effect. |
| 114 | `@app.route("/book", methods=["POST"])` | Registers the next handler for this URL and HTTP method or methods. |
| 115 | `def book():` | Defines book(): validates a booking, calculates its price, saves it, and redirects. |
| 116 | `    if "user_id" not in session:` | Checks a condition that controls the following block. |
| 117 | `        flash("Please log in before booking.")` | Queues a message for display on the next page response. |
| 118 | `        return redirect("/login")` | Redirects the browser to the named route. |
| 119 | `` | Blank separator; no runtime effect. |
| 120 | `    room = request.form["room"]` | Continues the current function or expression; see the function notes below. |
| 121 | `    check_in = request.form["check_in"]` | Continues the current function or expression; see the function notes below. |
| 122 | `    check_out = request.form["check_out"]` | Continues the current function or expression; see the function notes below. |
| 123 | `    guests = int(request.form["guests"])` | Continues the current function or expression; see the function notes below. |
| 124 | `` | Blank separator; no runtime effect. |
| 125 | `    if room not in ROOMS:` | Checks a condition that controls the following block. |
| 126 | `        flash("Please select a valid room.")` | Queues a message for display on the next page response. |
| 127 | `        return redirect("/")` | Redirects the browser to the named route. |
| 128 | `` | Blank separator; no runtime effect. |
| 129 | `    try:` | Begins a block where invalid date input may raise a ValueError. |
| 130 | `        start = date.fromisoformat(check_in)` | Continues the current function or expression; see the function notes below. |
| 131 | `        end = date.fromisoformat(check_out)` | Continues the current function or expression; see the function notes below. |
| 132 | `        if start < date.today() or end <= start:` | Checks a condition that controls the following block. |
| 133 | `            raise ValueError` | Marks input as invalid so the surrounding handler can reject it. |
| 134 | `    except ValueError:` | Handles the exception raised by the corresponding try block. |
| 135 | `        flash("Please select valid dates.")` | Queues a message for display on the next page response. |
| 136 | `        return redirect("/")` | Redirects the browser to the named route. |
| 137 | `` | Blank separator; no runtime effect. |
| 138 | `    if guests < 1 or guests > ROOMS[room]["guests"]:` | Checks a condition that controls the following block. |
| 139 | `        flash("Guest count is more than the room limit.")` | Queues a message for display on the next page response. |
| 140 | `        return redirect("/")` | Redirects the browser to the named route. |
| 141 | `` | Blank separator; no runtime effect. |
| 142 | `    if available_rooms(room, check_in, check_out) <= 0:` | Checks a condition that controls the following block. |
| 143 | `        flash("Sorry, this room type is full for these dates.")` | Queues a message for display on the next page response. |
| 144 | `        return redirect("/")` | Redirects the browser to the named route. |
| 145 | `` | Blank separator; no runtime effect. |
| 146 | `    nights = (end - start).days` | Continues the current function or expression; see the function notes below. |
| 147 | `    total = nights * ROOMS[room]["price"]` | Continues the current function or expression; see the function notes below. |
| 148 | `` | Blank separator; no runtime effect. |
| 149 | `    db = connect()` | Continues the current function or expression; see the function notes below. |
| 150 | `    db.execute("""INSERT INTO bookings(user_id,room,guests,check_in,check_out,total)` | Inserts the validated booking using parameterized SQL. |
| 151 | `                  VALUES(?,?,?,?,?,?)""",` | Continues the current function or expression; see the function notes below. |
| 152 | `               (session["user_id"], room, guests, check_in, check_out, total))` | Continues the current function or expression; see the function notes below. |
| 153 | `    db.commit()` | Executes or commits the surrounding database operation. |
| 154 | `    db.close()` | Closes the SQLite connection and releases resources. |
| 155 | `    flash("Booking successful! Total price: ₹" + str(total))` | Queues a message for display on the next page response. |
| 156 | `    return redirect("/bookings")` | Redirects the browser to the named route. |
| 157 | `` | Blank separator; no runtime effect. |
| 158 | `@app.route("/bookings")` | Registers the next handler for this URL and HTTP method or methods. |
| 159 | `def bookings():` | Defines bookings(): loads booking rows owned by the authenticated user. |
| 160 | `    if "user_id" not in session:` | Checks a condition that controls the following block. |
| 161 | `        return redirect("/login")` | Redirects the browser to the named route. |
| 162 | `` | Blank separator; no runtime effect. |
| 163 | `    db = connect()` | Continues the current function or expression; see the function notes below. |
| 164 | `    rows = db.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY id DESC",` | Loads bookings belonging to the current account. |
| 165 | `                      (session["user_id"],)).fetchall()` | Continues the current function or expression; see the function notes below. |
| 166 | `    db.close()` | Closes the SQLite connection and releases resources. |
| 167 | `    return render_template("bookings.html", bookings=rows, user=session.get("user"))` | Renders a Jinja page with values required by its template. |
| 168 | `` | Blank separator; no runtime effect. |
| 169 | `@app.route("/cancel/<int:booking_id>")` | Registers the next handler for this URL and HTTP method or methods. |
| 170 | `def cancel(booking_id):` | Defines cancel(): deletes a booking only if it belongs to the authenticated user. |
| 171 | `    if "user_id" not in session:` | Checks a condition that controls the following block. |
| 172 | `        return redirect("/login")` | Redirects the browser to the named route. |
| 173 | `    db = connect()` | Continues the current function or expression; see the function notes below. |
| 174 | `    db.execute("DELETE FROM bookings WHERE id=? AND user_id=?",` | Deletes a booking only when both booking and owner IDs match. |
| 175 | `               (booking_id, session["user_id"]))` | Continues the current function or expression; see the function notes below. |
| 176 | `    db.commit()` | Executes or commits the surrounding database operation. |
| 177 | `    db.close()` | Closes the SQLite connection and releases resources. |
| 178 | `    flash("Booking cancelled.")` | Queues a message for display on the next page response. |
| 179 | `    return redirect("/bookings")` | Redirects the browser to the named route. |
| 180 | `` | Blank separator; no runtime effect. |
| 181 | `@app.route("/style.css")` | Registers the next handler for this URL and HTTP method or methods. |
| 182 | `def style():` | Defines style(): serves the shared stylesheet. |
| 183 | `    from flask import send_from_directory` | Imports Flask and helpers for requests, templates, redirects, sessions, and messages. |
| 184 | `    return send_from_directory(".", "style.css")` | Sends the CSS file from the project directory. |
| 185 | `` | Blank separator; no runtime effect. |
| 186 | `if __name__ == "__main__":` | Runs initialization and starts the server only when this file is executed directly. |
| 187 | `    create_tables()` | Continues the current function or expression; see the function notes below. |
| 188 | `    app.run(host="0.0.0.0", port=5000, debug=False)` | Starts Flask on all interfaces at port 5000 with debug mode disabled. |

## `index.html` ? line-by-line reference

| Line | Source | Explanation |
|---:|---|---|
| 1 | `<!DOCTYPE html>` | Declares an HTML5 document. |
| 2 | `<html>` | Defines page structure and/or its CSS layout class. |
| 3 | `<head>` | Defines page structure and/or its CSS layout class. |
| 4 | `    <title>Grand Hotel</title>` | Sets the browser tab title. |
| 5 | `    <meta name="viewport" content="width=device-width, initial-scale=1">` | Sets document metadata, including responsive viewport behavior. |
| 6 | `    <link rel="stylesheet" href="/style.css">` | Loads the shared CSS stylesheet. |
| 7 | `</head>` | Closes the corresponding HTML element. |
| 8 | `<body>` | Defines page structure and/or its CSS layout class. |
| 9 | `<header>` | Defines page structure and/or its CSS layout class. |
| 10 | `    <h2>GRAND HOTEL</h2>` | Defines page structure and/or its CSS layout class. |
| 11 | `    <nav>` | Defines page structure and/or its CSS layout class. |
| 12 | `        <a href="/">Home</a>` | Defines a link to an application route. |
| 13 | `        {% if user %}` | Begins a Jinja conditional for user state or page data. |
| 14 | `            <a href="/bookings">My Bookings</a>` | Defines a link to an application route. |
| 15 | `            <span>Hello, {{ user }}</span>` | Defines page structure and/or its CSS layout class. |
| 16 | `            <a href="/logout">Logout</a>` | Defines a link to an application route. |
| 17 | `        {% else %}` | Begins the alternative Jinja branch. |
| 18 | `            <a href="/login">Login</a>` | Defines a link to an application route. |
| 19 | `            <a href="/register">Register</a>` | Defines a link to an application route. |
| 20 | `        {% endif %}` | Closes the matching Jinja control block. |
| 21 | `    </nav>` | Closes the corresponding HTML element. |
| 22 | `</header>` | Closes the corresponding HTML element. |
| 23 | `` | Blank separator; no runtime effect. |
| 24 | `<main class="container">` | Defines page structure and/or its CSS layout class. |
| 25 | `    <section class="hero">` | Defines page structure and/or its CSS layout class. |
| 26 | `        <p>WELCOME TO GRAND HOTEL</p>` | Defines page structure and/or its CSS layout class. |
| 27 | `        <h1>Relax. Stay. Enjoy.</h1>` | Defines page structure and/or its CSS layout class. |
| 28 | `        <p>Choose your room and book your comfortable stay.</p>` | Defines page structure and/or its CSS layout class. |
| 29 | `    </section>` | Closes the corresponding HTML element. |
| 30 | `` | Blank separator; no runtime effect. |
| 31 | `    {% with messages = get_flashed_messages() %}` | Creates a scoped Jinja value for the following block. |
| 32 | `        {% for message in messages %}<p class="message">{{ message }}</p>{% endfor %}` | Begins a Jinja loop that repeats markup for each item. |
| 33 | `    {% endwith %}` | Closes the matching Jinja control block. |
| 34 | `` | Blank separator; no runtime effect. |
| 35 | `    <h2>Check Room Availability</h2>` | Defines page structure and/or its CSS layout class. |
| 36 | `    <form class="date-form" action="/" method="get">` | Starts a form and defines its submission target and method. |
| 37 | `        <label>Check-in <input type="date" name="check_in" min="{{ today }}" value="{{ check_in }}" required></label>` | Defines an input field, its name, type, and browser validation. |
| 38 | `        <label>Check-out <input type="date" name="check_out" min="{{ today }}" value="{{ check_out }}" required></label>` | Defines an input field, its name, type, and browser validation. |
| 39 | `        <button>Check Rooms</button>` | Defines a form action button. |
| 40 | `    </form>` | Closes the corresponding HTML element. |
| 41 | `` | Blank separator; no runtime effect. |
| 42 | `    <div class="rooms">` | Defines page structure and/or its CSS layout class. |
| 43 | `        {% for room in rooms %}` | Begins a Jinja loop that repeats markup for each item. |
| 44 | `        <div class="room-card">` | Defines page structure and/or its CSS layout class. |
| 45 | `            <h3>{{ room.name }} Room</h3>` | Defines page structure and/or its CSS layout class. |
| 46 | `            <p>Rooms: {{ room.total }}</p>` | Defines page structure and/or its CSS layout class. |
| 47 | `            <p>Available: <b>{{ room.available }}</b></p>` | Defines page structure and/or its CSS layout class. |
| 48 | `            <p>Maximum guests: {{ room.guests }}</p>` | Defines page structure and/or its CSS layout class. |
| 49 | `            <p>Price per day: <b>₹{{ room.price }}</b></p>` | Defines page structure and/or its CSS layout class. |
| 50 | `            {% if room.available > 0 %}` | Begins a Jinja conditional for user state or page data. |
| 51 | `                <p class="available">AVAILABLE</p>` | Defines page structure and/or its CSS layout class. |
| 52 | `            {% else %}` | Begins the alternative Jinja branch. |
| 53 | `                <p class="full">ROOMS FULL</p>` | Defines page structure and/or its CSS layout class. |
| 54 | `            {% endif %}` | Closes the matching Jinja control block. |
| 55 | `        </div>` | Closes the corresponding HTML element. |
| 56 | `        {% endfor %}` | Closes the matching Jinja control block. |
| 57 | `    </div>` | Closes the corresponding HTML element. |
| 58 | `` | Blank separator; no runtime effect. |
| 59 | `    <section class="form-card">` | Defines page structure and/or its CSS layout class. |
| 60 | `        <h2>Book Your Room</h2>` | Defines page structure and/or its CSS layout class. |
| 61 | `        <form action="/book" method="post">` | Starts a form and defines its submission target and method. |
| 62 | `            <label>Check-in date</label>` | Labels a related input field. |
| 63 | `            <input type="date" name="check_in" min="{{ today }}" value="{{ check_in }}" required>` | Defines an input field, its name, type, and browser validation. |
| 64 | `            <label>Check-out date</label>` | Labels a related input field. |
| 65 | `            <input type="date" name="check_out" min="{{ today }}" value="{{ check_out }}" required>` | Defines an input field, its name, type, and browser validation. |
| 66 | `` | Blank separator; no runtime effect. |
| 67 | `            <label>Room type</label>` | Labels a related input field. |
| 68 | `            <select name="room" required>` | Defines a selectable room or form option. |
| 69 | `                <option value="">Select a room</option>` | Defines a selectable room or form option. |
| 70 | `                {% for room in rooms %}` | Begins a Jinja loop that repeats markup for each item. |
| 71 | `                    <option value="{{ room.name }}" {% if room.available == 0 %}disabled{% endif %}>` | Defines a selectable room or form option. |
| 72 | `                        {{ room.name }} - ₹{{ room.price }} per day` | Displays a value supplied to the template by Flask. |
| 73 | `                    </option>` | Closes the corresponding HTML element. |
| 74 | `                {% endfor %}` | Closes the matching Jinja control block. |
| 75 | `            </select>` | Closes the corresponding HTML element. |
| 76 | `` | Blank separator; no runtime effect. |
| 77 | `            <label>Number of guests</label>` | Labels a related input field. |
| 78 | `            <input type="number" name="guests" min="1" max="5" value="1" required>` | Defines an input field, its name, type, and browser validation. |
| 79 | `            <button type="submit">Book Now</button>` | Defines a form action button. |
| 80 | `        </form>` | Closes the corresponding HTML element. |
| 81 | `        <p class="hint">Login or register before booking. Total price = price per day × number of days.</p>` | Defines page structure and/or its CSS layout class. |
| 82 | `    </section>` | Closes the corresponding HTML element. |
| 83 | `</main>` | Closes the corresponding HTML element. |
| 84 | `<footer>GRAND HOTEL \| Thank you for visiting</footer>` | Defines page structure and/or its CSS layout class. |
| 85 | `</body>` | Closes the corresponding HTML element. |
| 86 | `</html>` | Closes the corresponding HTML element. |

## `login.html` ? line-by-line reference

| Line | Source | Explanation |
|---:|---|---|
| 1 | `<!DOCTYPE html>` | Declares an HTML5 document. |
| 2 | `<html><head><title>Login</title><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="/style.css"></head>` | Sets document metadata, including responsive viewport behavior. |
| 3 | `<body>` | Defines page structure and/or its CSS layout class. |
| 4 | `<header><h2>GRAND HOTEL</h2><nav><a href="/">Home</a><a href="/register">Register</a></nav></header>` | Defines a link to an application route. |
| 5 | `<main class="small-card">` | Defines page structure and/or its CSS layout class. |
| 6 | `    <h1>Login</h1>` | Defines page structure and/or its CSS layout class. |
| 7 | `    {% with messages = get_flashed_messages() %}{% for message in messages %}<p class="message">{{ message }}</p>{% endfor %}{% endwith %}` | Creates a scoped Jinja value for the following block. |
| 8 | `    <form method="post">` | Starts a form and defines its submission target and method. |
| 9 | `        <label>Email</label><input type="email" name="email" required>` | Defines an input field, its name, type, and browser validation. |
| 10 | `        <label>Password</label><input type="password" name="password" required>` | Defines an input field, its name, type, and browser validation. |
| 11 | `        <button type="submit">Login</button>` | Defines a form action button. |
| 12 | `    </form>` | Closes the corresponding HTML element. |
| 13 | `    <p>New user? <a href="/register">Create an account</a></p>` | Defines a link to an application route. |
| 14 | `</main>` | Closes the corresponding HTML element. |
| 15 | `</body></html>` | Closes the corresponding HTML element. |

## `register.html` ? line-by-line reference

| Line | Source | Explanation |
|---:|---|---|
| 1 | `<!DOCTYPE html>` | Declares an HTML5 document. |
| 2 | `<html><head><title>Register</title><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="/style.css"></head>` | Sets document metadata, including responsive viewport behavior. |
| 3 | `<body>` | Defines page structure and/or its CSS layout class. |
| 4 | `<header><h2>GRAND HOTEL</h2><nav><a href="/">Home</a><a href="/login">Login</a></nav></header>` | Defines a link to an application route. |
| 5 | `<main class="small-card">` | Defines page structure and/or its CSS layout class. |
| 6 | `    <h1>Create Account</h1>` | Defines page structure and/or its CSS layout class. |
| 7 | `    {% with messages = get_flashed_messages() %}{% for message in messages %}<p class="message">{{ message }}</p>{% endfor %}{% endwith %}` | Creates a scoped Jinja value for the following block. |
| 8 | `    <form method="post">` | Starts a form and defines its submission target and method. |
| 9 | `        <label>Name</label><input type="text" name="name" required>` | Defines an input field, its name, type, and browser validation. |
| 10 | `        <label>Email</label><input type="email" name="email" required>` | Defines an input field, its name, type, and browser validation. |
| 11 | `        <label>Password (at least 6 characters)</label><input type="password" name="password" minlength="6" required>` | Defines an input field, its name, type, and browser validation. |
| 12 | `        <button type="submit">Register</button>` | Defines a form action button. |
| 13 | `    </form>` | Closes the corresponding HTML element. |
| 14 | `    <p>Already registered? <a href="/login">Login</a></p>` | Defines a link to an application route. |
| 15 | `</main>` | Closes the corresponding HTML element. |
| 16 | `</body></html>` | Closes the corresponding HTML element. |

## `bookings.html` ? line-by-line reference

| Line | Source | Explanation |
|---:|---|---|
| 1 | `<!DOCTYPE html>` | Declares an HTML5 document. |
| 2 | `<html><head><title>My Bookings</title><meta name="viewport" content="width=device-width, initial-scale=1"><link rel="stylesheet" href="/style.css"></head>` | Sets document metadata, including responsive viewport behavior. |
| 3 | `<body>` | Defines page structure and/or its CSS layout class. |
| 4 | `<header><h2>GRAND HOTEL</h2><nav><a href="/">Home</a><a href="/logout">Logout</a></nav></header>` | Defines a link to an application route. |
| 5 | `<main class="container">` | Defines page structure and/or its CSS layout class. |
| 6 | `    <h1>My Bookings</h1>` | Defines page structure and/or its CSS layout class. |
| 7 | `    {% with messages = get_flashed_messages() %}{% for message in messages %}<p class="message">{{ message }}</p>{% endfor %}{% endwith %}` | Creates a scoped Jinja value for the following block. |
| 8 | `    {% if bookings %}` | Begins a Jinja conditional for user state or page data. |
| 9 | `    <div class="table-wrap"><table>` | Defines a table, row, heading, or cell for booking data. |
| 10 | `        <tr><th>Room</th><th>Guests</th><th>Check-in</th><th>Check-out</th><th>Total</th><th>Action</th></tr>` | Defines a table, row, heading, or cell for booking data. |
| 11 | `        {% for booking in bookings %}` | Begins a Jinja loop that repeats markup for each item. |
| 12 | `        <tr>` | Defines a table, row, heading, or cell for booking data. |
| 13 | `            <td>{{ booking[2] }}</td><td>{{ booking[3] }}</td>` | Defines a table, row, heading, or cell for booking data. |
| 14 | `            <td>{{ booking[4] }}</td><td>{{ booking[5] }}</td>` | Defines a table, row, heading, or cell for booking data. |
| 15 | `            <td>₹{{ booking[6] }}</td>` | Defines a table, row, heading, or cell for booking data. |
| 16 | `            <td><a class="cancel" href="/cancel/{{ booking[0] }}" onclick="return confirm('Cancel this booking?')">Cancel</a></td>` | Defines a link to an application route. |
| 17 | `        </tr>` | Closes the corresponding HTML element. |
| 18 | `        {% endfor %}` | Closes the matching Jinja control block. |
| 19 | `    </table></div>` | Closes the corresponding HTML element. |
| 20 | `    {% else %}` | Begins the alternative Jinja branch. |
| 21 | `        <p>You have no bookings yet.</p>` | Defines page structure and/or its CSS layout class. |
| 22 | `    {% endif %}` | Closes the matching Jinja control block. |
| 23 | `</main>` | Closes the corresponding HTML element. |
| 24 | `</body></html>` | Closes the corresponding HTML element. |

## `style.css` ? line-by-line reference

| Line | Source | Explanation |
|---:|---|---|
| 1 | `* { box-sizing: border-box; }` | Styles selector *: box-sizing: border-box; |
| 2 | `body { margin: 0; font-family: Arial, sans-serif; color: #f5f1e8; background: #102820; }` | Styles selector body: margin: 0; font-family: Arial, sans-serif; color: #f5f1e8; background: #102820; |
| 3 | `header { background: #071b16; padding: 18px 7%; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; }` | Styles selector header: background: #071b16; padding: 18px 7%; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; |
| 4 | `header h2 { color: #e7c878; margin: 0; }` | Styles selector header h2: color: #e7c878; margin: 0; |
| 5 | `nav { display: flex; gap: 18px; align-items: center; flex-wrap: wrap; }` | Styles selector nav: display: flex; gap: 18px; align-items: center; flex-wrap: wrap; |
| 6 | `a { color: #e7c878; text-decoration: none; }` | Styles selector a: color: #e7c878; text-decoration: none; |
| 7 | `a:hover { text-decoration: underline; }` | Styles selector a:hover: text-decoration: underline; |
| 8 | `.container { width: 90%; max-width: 1100px; margin: 35px auto; }` | Styles selector .container: width: 90%; max-width: 1100px; margin: 35px auto; |
| 9 | `.hero { text-align: center; padding: 45px 15px; background: #193d30; border-radius: 12px; }` | Styles selector .hero: text-align: center; padding: 45px 15px; background: #193d30; border-radius: 12px; |
| 10 | `.hero h1 { color: #f0d58c; font-size: 38px; margin: 10px; }` | Styles selector .hero h1: color: #f0d58c; font-size: 38px; margin: 10px; |
| 11 | `h1, h2 { color: #f0d58c; }` | Styles selector h1, h2: color: #f0d58c; |
| 12 | `.rooms { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; margin: 20px 0 35px; }` | Styles selector .rooms: display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 18px; margin: 20px 0 35px; |
| 13 | `.room-card, .form-card, .small-card { background: #193d30; padding: 22px; border: 1px solid #987b3c; border-radius: 10px; }` | Styles selector .room-card, .form-card, .small-card: background: #193d30; padding: 22px; border: 1px solid #987b3c; border-radius: 10px; |
| 14 | `.room-card h3 { color: #f0d58c; }` | Styles selector .room-card h3: color: #f0d58c; |
| 15 | `.available { color: #7ee0a1; font-weight: bold; }` | Styles selector .available: color: #7ee0a1; font-weight: bold; |
| 16 | `.full { color: #ff9292; font-weight: bold; }` | Styles selector .full: color: #ff9292; font-weight: bold; |
| 17 | `form { display: grid; gap: 10px; }` | Styles selector form: display: grid; gap: 10px; |
| 18 | `.date-form { display: flex; align-items: end; gap: 15px; flex-wrap: wrap; margin: 20px 0; }` | Styles selector .date-form: display: flex; align-items: end; gap: 15px; flex-wrap: wrap; margin: 20px 0; |
| 19 | `label { display: block; color: #f0d58c; }` | Styles selector label: display: block; color: #f0d58c; |
| 20 | `input, select { width: 100%; padding: 11px; border: 1px solid #b69a5c; border-radius: 5px; background: #fff; color: #17251e; }` | Styles selector input, select: width: 100%; padding: 11px; border: 1px solid #b69a5c; border-radius: 5px; background: #fff; color: #17251e; |
| 21 | `.date-form label { min-width: 190px; }` | Styles selector .date-form label: min-width: 190px; |
| 22 | `button { padding: 12px 18px; border: 0; border-radius: 5px; background: #d9b75e; color: #17251e; font-weight: bold; cursor: pointer; }` | Styles selector button: padding: 12px 18px; border: 0; border-radius: 5px; background: #d9b75e; color: #17251e; font-weight: bold; cursor: pointer; |
| 23 | `button:hover { background: #f0d58c; }` | Styles selector button:hover: background: #f0d58c; |
| 24 | `.form-card { max-width: 550px; margin: 30px auto; }` | Styles selector .form-card: max-width: 550px; margin: 30px auto; |
| 25 | `.small-card { max-width: 430px; margin: 60px auto; }` | Styles selector .small-card: max-width: 430px; margin: 60px auto; |
| 26 | `.message { padding: 12px; background: #f0d58c; color: #17251e; border-radius: 5px; }` | Styles selector .message: padding: 12px; background: #f0d58c; color: #17251e; border-radius: 5px; |
| 27 | `.hint { color: #d8d0bd; font-size: 13px; }` | Styles selector .hint: color: #d8d0bd; font-size: 13px; |
| 28 | `.table-wrap { overflow-x: auto; }` | Styles selector .table-wrap: overflow-x: auto; |
| 29 | `table { width: 100%; border-collapse: collapse; background: #193d30; }` | Styles selector table: width: 100%; border-collapse: collapse; background: #193d30; |
| 30 | `th, td { padding: 12px; border: 1px solid #987b3c; text-align: center; }` | Styles selector th, td: padding: 12px; border: 1px solid #987b3c; text-align: center; |
| 31 | `th { color: #f0d58c; }` | Styles selector th: color: #f0d58c; |
| 32 | `.cancel { color: #ffaaaa; }` | Styles selector .cancel: color: #ffaaaa; |
| 33 | `footer { text-align: center; padding: 25px; background: #071b16; color: #d9cda9; }` | Styles selector footer: text-align: center; padding: 25px; background: #071b16; color: #d9cda9; |
| 34 | `@media (max-width: 600px) { header { gap: 12px; } .hero h1 { font-size: 28px; } .date-form { display: grid; } }` | Applies responsive rules at the stated viewport width. |

## `requirements.txt` ? line-by-line reference

| Line | Source | Explanation |
|---:|---|---|
| 1 | `Flask` | Declares the Flask package needed to run the application. |

## Function and data-flow notes

- `connect` opens the local SQLite file; callers execute SQL and close the connection.
- `create_tables` initializes the `users` and `bookings` tables without replacing existing tables.
- `available_rooms` treats reservations as overlapping when an existing check-in is before requested checkout and its checkout is after requested check-in.
- `home` validates query dates, defaults to today and tomorrow, and supplies room availability to `index.html`.
- `register` validates required account fields, hashes passwords, and handles duplicate emails.
- `login` verifies a submitted password against the stored hash and populates the Flask session.
- `book` requires a login and validates room, dates, guests, and availability before inserting the calculated total.
- `bookings` and `cancel` scope data access to the authenticated user ID.
- The HTML files use Jinja for session-aware navigation and page data; `style.css` provides shared desktop and mobile styles.

See [HIGH_LEVEL_DESIGN.md](HIGH_LEVEL_DESIGN.md) for architecture, workflows, route details, schema, project structure, run instructions, limitations, and alternatives.

## Scope

The tables cover `app.py`, `index.html`, `login.html`, `register.html`, `bookings.html`, `style.css`, and `requirements.txt`. They exclude generated database data, installed packages, and the virtual environment. This reference describes existing behavior and does not change application rules.
