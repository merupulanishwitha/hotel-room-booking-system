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
