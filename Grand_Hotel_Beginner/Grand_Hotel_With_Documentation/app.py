2# Import the Flask application and template, request, redirect, and session helpers.
from flask import Flask, render_template, request, redirect, session, flash
# Import SQLite support for the hotel's database operations.
import sqlite3
# Import date utilities for handling check-in and check-out dates.
from datetime import date, timedelta
# Import password hashing and verification functions for secure account authentication.
from werkzeug.security import generate_password_hash, check_password_hash

# Create the Flask application and set the templates directory to the project folder.
app = Flask(__name__, template_folder=".")
# Set the secret key used to sign Flask session data.
app.secret_key = "grand-hotel-simple-key"
# Store the SQLite database file name.
DB = "hotel.db"

# Define the available room types and their booking properties.
ROOMS = {
    # Configure the single room inventory, guest limit, and nightly price.
    "Single": {"total": 10, "guests": 1, "price": 1500},
    # Configure the double room inventory, guest limit, and nightly price.
    "Double": {"total": 12, "guests": 2, "price": 2300},
    # Configure the family room inventory, guest limit, and nightly price.
    "Family": {"total": 15, "guests": 5, "price": 3500}
}

# Define a helper that opens a connection to the SQLite database.
def connect():
    # Return a new database connection using the configured database file.
    return sqlite3.connect(DB)

# Define a function that creates the required database tables.
def create_tables():
    # Open a database connection.
    db = connect()
    # Create the users table when it does not already exist.
    db.execute("""CREATE TABLE IF NOT EXISTS users
                  (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT)""")
    # Create the bookings table when it does not already exist.
    db.execute("""CREATE TABLE IF NOT EXISTS bookings
                  (id INTEGER PRIMARY KEY, user_id INTEGER, room TEXT,
                   guests INTEGER, check_in TEXT, check_out TEXT, total INTEGER)""")
    # Save the table creation operations to the database.
    db.commit()
    # Close the database connection.
    db.close()

# Define a helper that calculates the number of rooms available for a date range.
def available_rooms(room, check_in, check_out):
    # Open a database connection.
    db = connect()
    # Count overlapping bookings for the selected room and date range.
    booked = db.execute(
        # Use a SQL query that identifies bookings with overlapping dates.
        """SELECT COUNT(*) FROM bookings
           WHERE room=? AND check_in < ? AND check_out > ?""",
        # Pass the room type, requested check-out, and requested check-in values.
        (room, check_out, check_in)
    # Finish the database query and read the count from the first result row.
    ).fetchone()[0]
    # Close the database connection.
    db.close()
    # Return the total inventory minus the number of overlapping bookings.
    return ROOMS[room]["total"] - booked

# Register the route that displays the hotel's home page.
@app.route("/")
# Define the home page view function.
def home():
    # Get today's date in ISO format for default and validation values.
    today = date.today().isoformat()
    # Read the check-in date from the request or use today's date.
    check_in = request.args.get("check_in", today)
    # Read the check-out date or default to one day after today.
    check_out = request.args.get("check_out", (date.today() + timedelta(days=1)).isoformat())

    # Validate the submitted date values and replace invalid values with safe defaults.
    try:
        # Reject past check-in dates or check-out dates that are not later than check-in.
        if date.fromisoformat(check_in) < date.today() or date.fromisoformat(check_out) <= date.fromisoformat(check_in):
            # Raise an exception to trigger the date fallback.
            raise ValueError
    # Handle invalid or unparsable date values.
    except ValueError:
        # Reset check-in to today's date.
        check_in = today
        # Reset check-out to tomorrow's date.
        check_out = (date.today() + timedelta(days=1)).isoformat()

    # Initialize an empty list for room details sent to the template.
    room_list = []
    # Iterate over every configured room type.
    for name, details in ROOMS.items():
        # Append the room name, pricing, capacity, inventory, and availability.
        room_list.append({
            # Store the room name.
            "name": name,
            # Store the nightly price.
            "price": details["price"],
            # Store the total room count.
            "total": details["total"],
            # Store the maximum guest count.
            "guests": details["guests"],
            # Calculate available rooms for the selected date range.
            "available": available_rooms(name, check_in, check_out)
        })

    # Render the home page with room and booking date details.
    return render_template("index.html", rooms=room_list, check_in=check_in,
                           # Pass the check-out date, today value, and logged-in user to the template.
                           check_out=check_out, today=today, user=session.get("user"))

# Register the registration page for both GET and POST requests.
@app.route("/register", methods=["GET", "POST"])
# Define the registration view function.
def register():
    # Process submitted registration form data only for POST requests.
    if request.method == "POST":
        # Read and trim the submitted name.
        name = request.form["name"].strip()
        # Read and normalize the submitted email address.
        email = request.form["email"].strip().lower()
        # Read the submitted password.
        password = request.form["password"]

        # Reject an empty name or a password shorter than six characters.
        if not name or len(password) < 6:
            # Show the validation message to the user.
            flash("Enter your name and a password with at least 6 characters.")
            # Redirect back to the registration page.
            return redirect("/register")

        # Open a database connection.
        db = connect()
        # Catch database errors caused by duplicate data.
        try:
            # Insert the new account using a hashed password.
            db.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                       # Provide the name, email, and generated password hash.
                       (name, email, generate_password_hash(password)))
            # Save the new user account.
            db.commit()
        # Handle a duplicate email address.
        except sqlite3.IntegrityError:
            # Inform the user that the email is already registered.
            flash("This email is already registered.")
            # Close the database connection before redirecting.
            db.close()
            # Redirect back to the registration page.
            return redirect("/register")
        # Close the database connection after a successful registration.
        db.close()
        # Inform the user that account creation succeeded.
        flash("Account created. Please log in.")
        # Send the user to the login page.
        return redirect("/login")

    # Render the registration page for GET requests.
    return render_template("register.html", user=session.get("user"))

# Register the login page for both GET and POST requests.
@app.route("/login", methods=["GET", "POST"])
# Define the login view function.
def login():
    # Process submitted credentials only for POST requests.
    if request.method == "POST":
        # Read and normalize the submitted email address.
        email = request.form["email"].strip().lower()
        # Read the submitted password.
        password = request.form["password"]
        # Open a database connection.
        db = connect()
        # Find the user account matching the normalized email.
        user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        # Close the database connection.
        db.close()

        # Verify that the account exists and the password matches.
        if user and check_password_hash(user[3], password):
            # Store the user's display name in the session.
            session["user"] = user[1]
            # Store the user's database ID in the session.
            session["user_id"] = user[0]
            # Redirect authenticated users to the home page.
            return redirect("/")
        # Inform the user that authentication failed.
        flash("Email or password is incorrect.")
    # Render the login page for GET requests or failed logins.
    return render_template("login.html", user=session.get("user"))

# Register the logout route.
@app.route("/logout")
# Define the logout view function.
def logout():
    # Remove all stored session values for the current user.
    session.clear()
    # Redirect the user to the home page.
    return redirect("/")

# Register the booking route for POST requests.
@app.route("/book", methods=["POST"])
# Define the booking view function.
def book():
    # Check whether a logged-in user ID exists in the session.
    if "user_id" not in session:
        # Inform the unauthenticated user that login is required.
        flash("Please log in before booking.")
        # Redirect the user to the login page.
        return redirect("/login")

    # Read the selected room type from the booking form.
    room = request.form["room"]
    # Read the requested check-in date.
    check_in = request.form["check_in"]
    # Read the requested check-out date.
    check_out = request.form["check_out"]
    # Convert the submitted guest count to an integer.
    guests = int(request.form["guests"])

    # Verify that the selected room type exists.
    if room not in ROOMS:
        # Inform the user that the room selection is invalid.
        flash("Please select a valid room.")
        # Redirect the user to the home page.
        return redirect("/")

    # Convert and validate the submitted dates.
    try:
        # Parse the check-in date from ISO format.
        start = date.fromisoformat(check_in)
        # Parse the check-out date from ISO format.
        end = date.fromisoformat(check_out)
        # Reject past check-in dates and non-positive stays.
        if start < date.today() or end <= start:
            # Raise an exception to trigger the validation fallback.
            raise ValueError
    # Handle malformed or invalid dates.
    except ValueError:
        # Inform the user that the dates are invalid.
        flash("Please select valid dates.")
        # Redirect the user to the home page.
        return redirect("/")

    # Verify that the guest count is within the selected room capacity.
    if guests < 1 or guests > ROOMS[room]["guests"]:
        # Inform the user that too few or too many guests were selected.
        flash("Guest count is more than the room limit.")
        # Redirect the user to the home page.
        return redirect("/")

    # Check whether the selected room is available for the date range.
    if available_rooms(room, check_in, check_out) <= 0:
        # Inform the user that no matching room inventory remains.
        flash("Sorry, this room type is full for these dates.")
        # Redirect the user to the home page.
        return redirect("/")

    # Calculate the number of nights in the stay.
    nights = (end - start).days
    # Calculate the full booking cost.
    total = nights * ROOMS[room]["price"]

    # Open a database connection for saving the booking.
    db = connect()
    # Insert the new booking record and its guest, date, and price details.
    db.execute("""INSERT INTO bookings(user_id,room,guests,check_in,check_out,total)
                  VALUES(?,?,?,?,?,?)""",
               # Bind the logged-in user, room, guests, dates, and total.
               (session["user_id"], room, guests, check_in, check_out, total))
    # Save the booking insertion.
    db.commit()
    # Close the database connection.
    db.close()
    # Show the user a booking success message and total price.
    flash("Booking successful! Total price: ₹" + str(total))
    # Redirect the user to the bookings list.
    return redirect("/bookings")

# Register the route that displays the user's bookings.
@app.route("/bookings")
# Define the bookings view function.
def bookings():
    # Require a logged-in user before showing booking records.
    if "user_id" not in session:
        # Redirect unauthenticated users to the login page.
        return redirect("/login")

    # Open a database connection.
    db = connect()
    # Retrieve this user's bookings ordered from newest to oldest.
    rows = db.execute("SELECT * FROM bookings WHERE user_id=? ORDER BY id DESC",
                      # Bind the logged-in user's database ID.
                      (session["user_id"],)).fetchall()
    # Close the database connection.
    db.close()
    # Render the bookings page with the retrieved records and current user.
    return render_template("bookings.html", bookings=rows, user=session.get("user"))

# Register the route used to cancel a specific booking.
@app.route("/cancel/<int:booking_id>")
# Define the booking cancellation view function.
def cancel(booking_id):
    # Require a logged-in user before cancellation.
    if "user_id" not in session:
        # Redirect unauthenticated users to the login page.
        return redirect("/login")
    # Open a database connection.
    db = connect()
    # Delete only the selected booking owned by the logged-in user.
    db.execute("DELETE FROM bookings WHERE id=? AND user_id=?",
               # Pass the URL booking ID and the logged-in user's ID.
               (booking_id, session["user_id"]))
    # Save the cancellation.
    db.commit()
    # Close the database connection.
    db.close()
    # Inform the user that the booking was cancelled.
    flash("Booking cancelled.")
    # Redirect the user to the bookings list.
    return redirect("/bookings")

# Register the route that serves the stylesheet.
@app.route("/style.css")
# Define the stylesheet view function.
def style():
    # Import the Flask helper that serves files directly.
    from flask import send_from_directory
    # Serve style.css from the project directory.
    return send_from_directory(".", "style.css")

# Run this block only when app.py is executed directly.
if __name__ == "__main__":
    # Create database tables before starting the web server.
    create_tables()
    # Start the Flask development server on all network interfaces at port 5000.
    app.run(host="0.0.0.0", port=5000, debug=False)
