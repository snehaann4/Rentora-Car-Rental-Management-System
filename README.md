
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
- Manage extra rental services
- View personal booking details
- AJAX/Fetch-based car search
- Database management using Django ORM and SQL
- Form validation and CSRF protection

## Technologies Used
- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript
- Git and GitHub

## User Roles

**Admin**
- Manage cars and branches
- View and manage all customer bookings
- Manage customers, payments and extra services

**Normal User**
- Register and log in
- View and search available cars
- Make rental bookings
- Upload driving licence documents
- View their own bookings

## Project Modules
- User Authentication
- Car Management
- Branch Management
- Customer Management
- Booking Management
- Payment Management
- Extra Service Management
- Admin Dashboard

## How to Run the Project

1. Clone the repository.

   `git clone YOUR_GITHUB_REPOSITORY_URL`

2. Navigate to the project folder.

   `cd djangosite`

3. Create a Python virtual environment.

   `python -m venv djangoproject`

4. Activate the virtual environment.

   `djangoproject\Scripts\activate`

5. Install dependencies.

   `pip install -r requirements.txt`

6. Create a `.env` file in the project root with your own Django secret key and DEBUG setting.

7. Run migrations.

   `python manage.py migrate`

8. Create an administrator account.

   `python manage.py createsuperuser`

9. Start the development server.

   `python manage.py runserver`

10. Open `http://127.0.0.1:8000/` in your browser.

## Database

The project uses SQLite and includes seven application tables:

- Branch
- Car
- Customer
- Booking
- Payment
- ExtraService
- BookingService

The database uses primary keys, foreign keys, unique constraints, check constraints and default values to maintain data integrity.

### Database Relationships
- One Branch can have many Cars.
- One Car can have many Bookings.
- One Customer can have many Bookings.
- One User can have many Bookings.
- One Booking has one Payment.
- Booking and ExtraService have a many-to-many relationship through BookingService.

## Database Migrations

Django migration files are maintained in `djangoapp/migrations/`. They are used to create and update the database structure.

## Version Control

Git and GitHub are used for version control. The project source code, templates, static files and migration files are maintained in the GitHub repository.

## Project Repository

GitHub Link: https://github.com/snehaann4/Rentora-Car-Rental-Management-System.git
