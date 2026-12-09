GRAND HOTEL ROOM BOOKING - BEGINNER VERSION

FILES
- app.py: Python code (website, login, booking and database)
- index.html: home page and booking form
- login.html: login page
- register.html: create account page
- bookings.html: view and cancel bookings
- style.css: website design
- requirements.txt: Flask installation
- hotel.db: created automatically when you run the project

RUN THE PROJECT
1. Open this folder in PyCharm or VS Code.
2. Open Terminal in this folder.
3. Install Flask: pip install -r requirements.txt
4. Run: python app.py
5. Open this address: http://127.0.0.1:5000

ROOM RULES
Single: 10 rooms, maximum 1 guest, ₹1,500 per night
Double: 12 rooms, maximum 2 guests, ₹2,300 per night
Family: 15 rooms, maximum 5 guests, ₹3,500 per night

The total price is calculated using:
Total price = price per night x number of days

The database file hotel.db is created automatically.
