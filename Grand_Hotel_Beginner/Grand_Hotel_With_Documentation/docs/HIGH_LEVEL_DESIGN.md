# Grand Hotel Booking Application — High-Level Design

## 1. Purpose and scope

Grand Hotel is a small Flask web application for viewing room availability,
creating an account, logging in, making a room booking, viewing the signed-in
user's bookings, and cancelling a booking. It uses SQLite for persistence and
Jinja templates with CSS for the web pages.

The application has three room types:

| Room | Rooms configured | Maximum guests | Price per night |
|---|---:|---:|---:|
| Single | 10 | 1 | ₹1,500 |
| Double | 12 | 2 | ₹2,300 |
| Family | 15 | 5 | ₹3,500 |

Booking price is the nightly price multiplied by the number of nights.

## 2. Architecture

```text
Browser
  | HTTP request
  v
Flask routes (app.py)
  |-- validate request and session
  |-- read/write records
  v
SQLite database (hotel.db)
  ^
  | query results
Flask + Jinja renders HTML templates
  |
  v
Browser renders HTML and style.css
```

The Flask process serves the HTML templates from the project directory and
serves `style.css` through the `/style.css` route. `hotel.db` is a local file
opened by Python's built-in `sqlite3` module. Tables are created when `app.py`
is run.

## 3. Main request workflows

### Browse rooms

1. The browser requests `GET /`, optionally including check-in and check-out
   query parameters.
2. The home route defaults to today and the next day and replaces invalid date
   ranges with those defaults.
3. For each configured room type, the application queries existing bookings
   and calculates an availability count.
4. Flask renders `index.html` with room information, dates, and the current
   session user's display name, if present.

### Register and log in

1. `GET /register` or `GET /login` displays the corresponding form.
2. The form submits by `POST` to the same route.
3. Registration checks for a name and a password of at least six characters,
   hashes the password, and saves the user. Email uniqueness is enforced by
   SQLite.
4. Login looks up the email and checks the submitted password against the
   stored hash.
5. A successful login stores the user's ID and name in Flask's signed session.

### Book a room

1. The booking form submits a `POST` request to `/book`.
2. The route requires a logged-in session, a known room type, valid dates, a
   valid guest count, and at least one available room.
3. The route calculates the cost and inserts the booking in SQLite.
4. The user is redirected to `/bookings` with a success message.

### View or cancel bookings

1. `GET /bookings` requires a logged-in session and retrieves only that
   user's bookings.
2. The template renders the booking rows or an empty-state message.
3. The cancel link calls `/cancel/<booking_id>`. The route checks for a login
   and deletes only a booking owned by the current user.

## 4. Routes and application functions

| Route or function | Method / type | Responsibility |
|---|---|---|
| `connect` | Helper | Opens a SQLite connection to `hotel.db`. |
| `create_tables` | Startup helper | Creates the `users` and `bookings` tables if absent. |
| `available_rooms` | Helper | Counts overlapping bookings for a room type and subtracts from configured capacity. |
| `/` — `home` | GET | Validates search dates, calculates availability, and renders the home/booking page. |
| `/register` — `register` | GET, POST | Displays registration form or validates and stores a new account. |
| `/login` — `login` | GET, POST | Displays login form or verifies credentials and establishes a session. |
| `/logout` — `logout` | GET | Clears the current session and redirects home. |
| `/book` — `book` | POST | Validates booking details, calculates price, stores the booking, and redirects. |
| `/bookings` — `bookings` | GET | Displays bookings belonging to the signed-in user. |
| `/cancel/<booking_id>` — `cancel` | GET | Deletes a booking belonging to the signed-in user. |
| `/style.css` — `style` | GET | Sends the stylesheet to the browser. |

The project is procedural and defines no custom classes.

## 5. Data model

### `users`

| Column | SQLite type | Purpose |
|---|---|---|
| `id` | INTEGER PRIMARY KEY | User identifier. |
| `name` | TEXT | Display name. |
| `email` | TEXT UNIQUE | Login email; uniqueness prevents duplicate accounts. |
| `password` | TEXT | Werkzeug password hash, not the submitted plain-text password. |

### `bookings`

| Column | SQLite type | Purpose |
|---|---|---|
| `id` | INTEGER PRIMARY KEY | Booking identifier. |
| `user_id` | INTEGER | Owner's user identifier. |
| `room` | TEXT | Room type. |
| `guests` | INTEGER | Number of guests. |
| `check_in` | TEXT | ISO-format check-in date. |
| `check_out` | TEXT | ISO-format check-out date. |
| `total` | INTEGER | Total booking price. |

The application uses parameterized SQL for database values. The current schema
does not declare a foreign-key constraint between `bookings.user_id` and
`users.id`.

## 6. Project file structure

```text
Grand_Hotel_With_Documentation/
|-- app.py                 Flask routes, validation, database access, startup
|-- index.html             Home page, availability, and booking form
|-- login.html             Login form
|-- register.html          Account creation form
|-- bookings.html          Current user's bookings and cancel links
|-- style.css              Shared page styling and mobile layout
|-- requirements.txt       Python dependency list (Flask)
`-- docs/
    |-- HIGH_LEVEL_DESIGN.md  Architecture, workflows, routes, and data model
    `-- LOW_LEVEL_DESIGN.md   Line-numbered source reference
```

`hotel.db` is generated locally when the application starts; it is not included
in either project copy. The Python virtual environment is also not copied.

## 7. Run the application

Open a terminal in this folder and run:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000`. The app currently binds to all network
interfaces on port 5000, so a device on the same network may use the computer's
LAN IP address and port 5000. Run only one copy at a time because both copies
use the same default port. The Flask built-in server is intended for learning
and local development, not production hosting.

## 8. Implementation choices, limitations, and alternatives

- **Persistence:** SQLite keeps setup simple and avoids a separate database
  service. A managed database or PostgreSQL would be an alternative for a
  deployed multi-user service.
- **Templates:** Jinja HTML files are kept beside `app.py` to match the
  existing beginner project. A `templates/` directory would be a conventional
  Flask layout, but moving files would require a coordinated runtime change.
- **Availability model:** Availability counts overlapping booking records.
  It does not assign individual room numbers, and concurrent requests are not
  protected by a transaction spanning the availability check and insert.
- **Authentication and web security:** The sample has a fixed Flask secret key
  and does not add CSRF protection or production-grade account controls. Use a
  private secret from configuration and a production security review before
  exposing it beyond a trusted learning environment.
- **Deployment:** The project uses Flask's built-in server. A production WSGI
  server and deployment configuration are alternatives for real hosting.
- **Project workflow:** Inspect the existing Flask implementation, retain its
  behavior and dependency set, create a documented and an undocumented source
  copy, then validate each copy independently.
- **Bottlenecks encountered:** No measured runtime bottleneck was identified
  for this small local application. The main operational constraint is that
  both copies default to the same port and must not be started simultaneously.
- **Documentation format:** The design notes use Markdown, as requested. The
  application source contains no emoji characters.

