# Rentora – Car Rental Management System

Rentora is a Django-based Car Rental Management System developed using Python, Django, HTML, CSS, JavaScript and SQLite.

## Features
- User registration and login
- Admin and User roles
- View and search available cars
- Add and manage cars
- Book rental cars
- Upload driving licence documents
- Manage customers, branches and payments
- Database management using Django ORM and SQL

## Technologies Used
- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript
- Git and GitHub

## How to Run the Project

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   `pip install -r requirements.txt`

4. Create a `.env` file in the project root with your own Django secret key and DEBUG setting.
5. Run migrations:

   `python manage.py migrate`

6. Start the development server:

   `python manage.py runserver`

7. Open `http://127.0.0.1:8000/` in your browser.

## Database

The project uses SQLite and includes seven application tables:

- Branch
- Car
- Customer
- Booking
- Payment
- ExtraService
- BookingService

The database uses primary keys, foreign keys, unique constraints and check constraints to maintain data integrity.

## Version Control
Git and GitHub are used for version control.