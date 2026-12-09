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
