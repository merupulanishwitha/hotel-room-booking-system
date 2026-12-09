# Grand Hotel Booking Application - High-Level Design

## 1. Purpose

Grand Hotel is a beginner Flask application that allows users to:

- Search room availability for check-in and check-out dates.
- Register and log in to an account.
- Book an available room.
- View and cancel their own bookings.

The application uses Flask for web handling, Jinja templates for HTML, SQLite
for persistence, and the Werkzeug password helpers for secure password hashing.

## 2. System Architecture

```text
Browser
  |
  | HTTP requests
  v
Flask application (app.py)
  |-- Route and form validation
  |-- Session authentication
  |-- Booking calculations
  |-- Password hashing
  |
  v
SQLite (hotel.db)
  |-- users
  `-- bookings
```

Flask renders `index.html`, `login.html`, `register.html`, and `bookings.html`
from the project directory. `style.css` is returned by the `/style.css` route.

## 3. Room Inventory

| Room type | Total rooms | Maximum guests | Price per night |
|---|---:|---:|---:|
| Single | 10 | 1 | 1500 |
| Double | 12 | 2 | 2300 |
| Family | 15 | 5 | 3500 |

The booking total is calculated as:

```text
number of nights x room price per night
```

## 4. Main Workflows

### 4.1 Browse Availability

1. The browser requests `/` with optional check-in and check-out parameters.
2. Missing or invalid dates are replaced with safe default dates.
3. `available_rooms()` counts bookings that overlap the requested date range.
4. The application subtracts that count from the configured room inventory.
5. `index.html` displays the availability and booking form.

### 4.2 Register

1. `GET /register` renders the registration form.
2. `POST /register` validates the name and password.
3. The password is hashed with Werkzeug.
4. The user record is inserted into SQLite.
5. Duplicate email addresses are rejected through the database's unique constraint.

### 4.3 Log In

1. `GET /login` renders the login form.
2. `POST /login` finds the user by normalized email.
3. The submitted password is checked against the stored password hash.
4. Successful login stores `user_id` and `user` in the Flask session.

### 4.4 Book a Room

1. `/book` requires an authenticated session.
2. The route validates the room type, dates, guest count, and availability.
3. The number of nights and total price are calculated.
4. The booking is inserted into the `bookings` table.
5. The browser is redirected to `/bookings`.

### 4.5 View and Cancel Bookings

1. `/bookings` requires authentication and loads only the current user's rows.
2. `bookings.html` lists the user's booking records.
3. `/cancel/<booking_id>` deletes only a booking whose ID and `user_id` match
   the authenticated session.

## 5. Route Summary

| Route | Method | Responsibility |
|---|---|---|
| `/` | GET | Validate dates, calculate availability, and render the home page |
| `/register` | GET, POST | Register a user |
| `/login` | GET, POST | Authenticate a user |
| `/logout` | GET | Clear the session |
| `/book` | POST | Validate and create a booking |
| `/bookings` | GET | List the current user's bookings |
| `/cancel/<booking_id>` | GET | Cancel a booking owned by the current user |
| `/style.css` | GET | Serve the shared stylesheet |

## 6. Data Model

### users

| Column | SQLite type | Description |
|---|---|---|
| `id` | INTEGER PRIMARY KEY | Unique user ID |
| `name` | TEXT | Display name |
| `email` | TEXT UNIQUE | Login email |
| `password` | TEXT | Werkzeug password hash |

### bookings

| Column | SQLite type | Description |
|---|---|---|
| `id` | INTEGER PRIMARY KEY | Unique booking ID |
| `user_id` | INTEGER | Booking owner's user ID |
| `room` | TEXT | Room type |
| `guests` | INTEGER | Number of guests |
| `check_in` | TEXT | ISO check-in date |
| `check_out` | TEXT | ISO check-out date |
| `total` | INTEGER | Total booking price |

The schema does not currently define a foreign key constraint for
`bookings.user_id`.

## 7. Project Structure

```text
Grand_Hotel_Beginner/
|-- app.py
|-- index.html
|-- login.html
|-- register.html
|-- bookings.html
|-- style.css
|-- requirements.txt
|-- hotel.db
`-- docs/
    |-- HIGH_LEVEL_DESIGN.md
    `-- LOW_LEVEL_DESIGN.md
```

## 8. Runtime and Deployment

Run the application locally with:

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

Open `http://127.0.0.1:5000`. The application starts a Flask development server
on port 5000. It is intended for local learning and should not be treated as a
production deployment.

## 9. Security and Reliability Considerations

- All SQL values are passed as parameters.
- Passwords are never stored as plain text.
- Cancel operations are restricted to the signed-in user.
- The session secret is a fixed sample value and should be environment-managed
  before deployment.
- There is no CSRF protection in the beginner implementation.
- Availability and insert operations are not protected by a database
  transaction, so concurrency should be addressed before deployment.
- SQLite is suitable for local use and small workloads; a managed database
  would be appropriate for a multi-user production service.

---

# Grand Hotel Booking Application - Low-Level Design

## 1. Module Overview

The application is implemented in `app.py`. It does not use classes or
application modules. Each route is a Python function registered with Flask.

## 2. Application Initialization

| File line | Code area | Low-level behavior |
|---|---|---|
| 13 | `app.secret_key` | Signs Flask session cookies |
| 15 | `DB` | Sets the SQLite database filename to `hotel.db` |
| 18-24 | `ROOMS` | Stores room capacity, guest limits, and nightly prices |
| 28-31 | `connect()` | Opens a SQLite connection |
| 33-47 | `create_tables()` | Creates `users` and `bookings` when absent |
| 334-337 | Main block | Creates tables and starts Flask on `0.0.0.0:5000` |

## 3. Database Schema

### users

```sql
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT
)
```

### bookings

```sql
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    user_id INTEGER,
    room TEXT,
    guests INTEGER,
    check_in TEXT,
    check_out TEXT,
    total INTEGER
)
```

SQLite parameter placeholders (`?`) are used for supplied values.

## 4. Helper Functions

### connect()

```python
sqlite3.connect(DB)
```

Opens a new connection to `hotel.db`.

### create_tables()

1. Connect to SQLite.
2. Execute table-creation statements using `IF NOT EXISTS`.
3. Commit changes.
4. Close the connection.

### available_rooms(room, check_in, check_out)

Runs:

```sql
SELECT COUNT(*)
FROM bookings
WHERE room = ?
  AND check_in < ?
  AND check_out > ?
```

The parameters are `(room, check_out, check_in)`. This identifies bookings that
overlap the requested stay. Available rooms are:

```text
ROOMS[room]["total"] - overlapping_booking_count
```

## 5. Route Low-Level Design

### GET /

1. Read `check_in` and `check_out` from query parameters.
2. Use today's date and tomorrow's date as defaults.
3. Catch `ValueError` and reject:
   - Past check-in dates.
   - Check-out dates equal to or earlier than check-in.
4. Build the room list with name, price, total inventory, guest limit, and
   calculated availability.
5. Render `index.html` with dates and session user data.

### GET, POST /register

For `POST`:

1. Trim the name and email.
2. Convert the email to lowercase.
3. Reject an empty name or password shorter than six characters.
4. Call `generate_password_hash(password)`.
5. Insert `name`, `email`, and the hash.
6. Catch `sqlite3.IntegrityError` for duplicate email addresses.
7. Redirect to `/login` after success.

For `GET`, render `register.html`.

### GET, POST /login

For `POST`:

1. Normalize the submitted email.
2. Query `users` by email.
3. Call `check_password_hash(stored_hash, submitted_password)`.
4. On success, store `user_id` and `user` in the session.
5. On failure, flash an invalid credential message.

For `GET`, render `login.html`.

### GET /logout

Call `session.clear()` and redirect to `/`.

### POST /book

Validation order:

1. Require `session["user_id"]`.
2. Read room, check-in, check-out, and guest count.
3. Verify the room name exists in `ROOMS`.
4. Parse both dates and verify the check-in is not in the past.
5. Verify check-out is later than check-in.
6. Verify guests are from 1 through the room limit.
7. Verify at least one room is available.
8. Calculate nights using `(check_out - check_in).days`.
9. Calculate `total = nights * nightly_price`.
10. Insert the booking and redirect to `/bookings`.

Booking insert SQL:

```sql
INSERT INTO bookings(
    user_id, room, guests, check_in, check_out, total
) VALUES (?, ?, ?, ?, ?, ?)
```

### GET /bookings

1. Require `session["user_id"]`.
2. Query rows by `user_id`.
3. Order by `id DESC`.
4. Render `bookings.html`.

### GET /cancel/<int:booking_id>

1. Require `session["user_id"]`.
2. Execute a delete using both booking ID and user ID.
3. Commit the change.
4. Flash a cancellation message.
5. Redirect to `/bookings`.

### GET /style.css

Serve `style.css` from the project directory using
`send_from_directory(".", "style.css")`.

## 6. Template Inputs

### index.html

Receives:

- `rooms`
- `check_in`
- `check_out`
- `today`
- `user`

It submits date searches to `/` and booking submissions to `/book`.

### register.html

Submits `name`, `email`, and `password` to `/register`.

### login.html

Submits `email` and `password` to `/login`.

### bookings.html

Receives booking rows and the session user. Each row exposes:

| Tuple index | Value |
|---|---|
| 0 | Booking ID |
| 1 | User ID |
| 2 | Room |
| 3 | Guest count |
| 4 | Check-in date |
| 5 | Check-out date |
| 6 | Total price |

## 7. Session State

| Key | Set by | Purpose |
|---|---|---|
| `user_id` | `/login` | Identifies the authenticated user |
| `user` | `/login` | Stores the display name |

`/logout` clears the complete session.

## 8. Error and Redirect Behavior

| Condition | Response |
|---|---|
| Booking without login | Redirect to `/login` |
| Invalid room | Flash message and redirect to `/` |
| Invalid dates | Flash message and redirect to `/` |
| Invalid guest count | Flash message and redirect to `/` |
| Room unavailable | Flash message and redirect to `/` |
| Duplicate email | Flash message and redirect to `/register` |
| Invalid credentials | Flash message and remain on `/login` |
| Successful registration | Flash message and redirect to `/login` |
| Successful booking | Flash message and redirect to `/bookings` |
| Successful cancellation | Flash message and redirect to `/bookings` |

## 9. Startup Sequence

1. Import Flask, SQLite, date helpers, and password helpers.
2. Create the Flask application.
3. Configure session signing and database filename.
4. Define room inventory and helper functions.
5. Register routes and template handlers.
6. Call `create_tables()` when `app.py` is executed directly.
7. Start Flask development server on port 5000.

