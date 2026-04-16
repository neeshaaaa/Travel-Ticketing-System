import requests
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

BASE_URL = "http://127.0.0.1:8000"
current_user = None


def register():
    username = input("Username: ")
    password = input("Password: ")

    res = requests.post(f"{BASE_URL}/register", json={
        "username": username,
        "password": password
    })

    print(res.json())


def login():
    global current_user

    username = input("Username: ")
    password = input("Password: ")

    res = requests.post(f"{BASE_URL}/login", json={
        "username": username,
        "password": password
    })

    data = res.json()

    if "message" in data:
        current_user = username
        print("Login successful")
        return True
    else:
        print("Login failed")
        return False


def book_ticket():
    source = input("From: ")
    destination = input("To: ")
    date = input("Travel Date (YYYY-MM-DD): ")

    res = requests.post(f"{BASE_URL}/book", json={
        "username": current_user,
        "source": source,
        "destination": destination,
        "travel_date": date
    })

    ticket = res.json()
    print_ticket(ticket)

    choice = input("Save ticket (1=TXT, 2=PDF): ")
    if choice == "1":
        save_txt(ticket)
    elif choice == "2":
        save_pdf(ticket)


def view_bookings():
    res = requests.get(f"{BASE_URL}/bookings/{current_user}")
    bookings = res.json()

    for ticket in bookings:
        print_ticket(ticket)


def print_ticket(t):
    print("\n------ TRAVEL TICKET ------")
    print(f"ID: {t['id']}")
    print(f"Name: {t['username']}")
    print(f"From: {t['source']}")
    print(f"To: {t['destination']}")
    print(f"Date: {t['travel_date']}")
    print(f"Seat: {t['seat_number']}")
    print("---------------------------\n")


def save_txt(t):
    with open(f"ticket_{t['id']}.txt", "w") as f:
        f.write(str(t))
    print("Saved as TXT")


def save_pdf(t):
    file = f"ticket_{t['id']}.pdf"
    c = canvas.Canvas(file, pagesize=letter)

    y = 700
    for key, value in t.items():
        c.drawString(50, y, f"{key}: {value}")
        y -= 20

    c.save()
    print("Saved as PDF")


def menu():
    while True:
        print("\n1. Register")
        print("2. Login")
        print("3. Book Ticket")
        print("4. View My Tickets")
        print("5. Exit")

        choice = input("Choose: ")

        if choice == "1":
            register()
        elif choice == "2":
            login()
        elif choice == "3":
            if current_user:
                book_ticket()
            else:
                print("Login first!")
        elif choice == "4":
            if current_user:
                view_bookings()
            else:
                print("Login first!")
        elif choice == "5":
            break


if __name__ == "__main__":
    menu()