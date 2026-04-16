import sqlite3
import random
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

conn = sqlite3.connect("booking.db", check_same_thread=False)
cursor = conn.cursor()

# USERS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# BOOKINGS TABLE
cursor.execute("""
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    source TEXT,
    destination TEXT,
    travel_date TEXT,
    seat_number INTEGER,
    created_at TEXT
)
""")

conn.commit()


# MODELS
class User(BaseModel):
    username: str
    password: str


class Booking(BaseModel):
    username: str
    source: str
    destination: str
    travel_date: str


# REGISTER
@app.post("/register")
def register(user: User):
    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (user.username, user.password)
        )
        conn.commit()
        return {"message": "User registered"}
    except:
        return {"error": "Username already exists"}


# LOGIN
@app.post("/login")
def login(user: User):
    cursor.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (user.username, user.password)
    )

    if cursor.fetchone():
        return {"message": "Login successful"}
    return {"error": "Invalid credentials"}


# BOOK TICKET
@app.post("/book")
def book_ticket(booking: Booking):
    seat_number = random.randint(1, 50)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    INSERT INTO bookings (username, source, destination, travel_date, seat_number, created_at)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        booking.username,
        booking.source,
        booking.destination,
        booking.travel_date,
        seat_number,
        created_at
    ))

    conn.commit()

    booking_id = cursor.lastrowid

    return {
        "id": booking_id,
        "username": booking.username,
        "source": booking.source,
        "destination": booking.destination,
        "travel_date": booking.travel_date,
        "seat_number": seat_number,
        "created_at": created_at
    }


# VIEW BOOKINGS
@app.get("/bookings/{username}")
def get_bookings(username: str):
    cursor.execute("SELECT * FROM bookings WHERE username=?", (username,))
    rows = cursor.fetchall()

    results = []
    for row in rows:
        results.append({
            "id": row[0],
            "username": row[1],
            "source": row[2],
            "destination": row[3],
            "travel_date": row[4],
            "seat_number": row[5],
            "created_at": row[6]
        })

    return results