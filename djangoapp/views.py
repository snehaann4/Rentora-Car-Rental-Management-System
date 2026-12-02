
from functools import wraps
import uuid
import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import Group
from django.views.decorators.http import require_POST, require_GET
from django.db import transaction
from django.utils import timezone
from django.http import JsonResponse
from django.db.models import Q

from .forms import (
    SignupForm,
    BookingForm,
    CarForm,
    BranchForm,
    CustomerForm,
    PaymentForm,
    ExtraServiceForm,
    BookingServiceForm
)

from .models import (
    Booking,
    Car,
    Customer,
    Branch,
    Payment,
    ExtraService,
    BookingService
)


# Get Session Information
def session_context(request):
    is_admin = (
        request.user.is_authenticated and
        (
            request.user.is_superuser or
            request.user.groups.filter(name='Admin').exists()
        )
    )

    return {
        'username': request.user.username if request.user.is_authenticated else None,
        'welcome_message': request.session.get('welcome_message'),
        'is_admin': is_admin
    }


# Home Page
def home(request):
    context = {
        'last_visited': 'Home Page',
        **session_context(request)
    }

    response = render(request, 'index.html', context)
    response.set_cookie('last_visited', 'Home Page')

    return response


# Role Checking Decorator
def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        @login_required(login_url='/login/')
        def wrapper(request, *args, **kwargs):

            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            if request.user.groups.filter(name=role).exists():
                return view_func(request, *args, **kwargs)

            context = {
                **session_context(request),
                'last_visited': request.COOKIES.get(
                    'last_visited', 'Home Page'
                )
            }

            return render(
                request,
                'access_denied.html',
                context,
                status=403
            )

        return wrapper
    return decorator


# Admin Dashboard
@role_required('Admin')
def admin_dashboard(request):
    return render(
        request,
        'admin_dashboard.html',
        session_context(request)
    )


# Manage Users
@role_required('Admin')
def manage_users(request):
    User = get_user_model()

    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        role = request.POST.get('role')

        if role in ['Admin', 'User']:
            selected_user = get_object_or_404(
                User,
                id=user_id,
                is_superuser=False
            )

            group, created = Group.objects.get_or_create(name=role)
            selected_user.groups.set([group])

            messages.success(
                request,
                f"Role updated successfully for {selected_user.username}."
            )

        return redirect('manage_users')

    users = User.objects.filter(
        is_superuser=False
    ).prefetch_related('groups')

    context = {
        'users': users,
        **session_context(request)
    }

    return render(request, 'manage_users.html', context)


# Delete User - Admin Only
@role_required('Admin')
@require_POST
def delete_user(request, user_id):
    User = get_user_model()

    selected_user = get_object_or_404(
        User,
        id=user_id,
        is_superuser=False
    )

    if selected_user.id == request.user.id:
        messages.error(
            request,
            "You cannot delete your own account while logged in."
        )
        return redirect('manage_users')

    username = selected_user.username
    selected_user.delete()

    messages.success(
        request,
        f"User '{username}' and their associated bookings were deleted successfully."
    )

    return redirect('manage_users')


# User Dashboard
@role_required('User')
def user_dashboard(request):
    return render(
        request,
        'user_dashboard.html',
        session_context(request)
    )


# Signup
def signup(request):
    last_visited = request.COOKIES.get('last_visited', 'None')

    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            user = form.save()

            user_group, created = Group.objects.get_or_create(name='User')
            user.groups.add(user_group)

            login(request, user)
            request.session['welcome_message'] = 'Welcome'

            response = redirect('cars')
            response.set_cookie('last_visited', 'Signup Page')
            response.set_cookie('username', str(user.username))

            return response

    else:
        form = SignupForm()

    context = {
        'form': form,
        'last_visited': last_visited,
        **session_context(request)
    }

    response = render(request, 'signup.html', context)
    response.set_cookie('last_visited', 'Signup Page')

    return response


# Login
def user_login(request):
    last_visited = request.COOKIES.get('last_visited', 'None')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            request.session['welcome_message'] = 'Welcome back'

            if user.is_superuser or user.groups.filter(name='Admin').exists():
                response = redirect('admin_dashboard')

            elif user.groups.filter(name='User').exists():
                response = redirect('cars')

            else:
                logout(request)

                context = {
                    'username': None,
                    'welcome_message': None,
                    'last_visited': last_visited
                }

                return render(
                    request,
                    'access_denied.html',
                    context,
                    status=403
                )

            response.set_cookie('last_visited', 'Login Page')
            response.set_cookie('username', str(user.username))

            return response

    else:
        form = AuthenticationForm()

    context = {
        'form': form,
        'last_visited': last_visited,
        **session_context(request)
    }

    response = render(request, 'login.html', context)
    response.set_cookie('last_visited', 'Login Page')

    return response


# Logout
@login_required(login_url='/login/')
def user_logout(request):
    if request.method == 'POST':
        logout(request)

        response = redirect('home')
        response.delete_cookie('username')

        return response

    return redirect('home')


# Shared Cars Page Context
def get_cars_context(request, car=None, show_car_form=False, car_form=None):

    is_admin = (
        request.user.is_superuser or
        request.user.groups.filter(name='Admin').exists()
    )

    if is_admin:
        bookings = Booking.objects.select_related(
            'customer', 'rented_car', 'user'
        ).all()
    else:
        bookings = Booking.objects.select_related(
            'customer', 'rented_car'
        ).filter(user=request.user)

    if car_form is None:
        if car:
            car_form = CarForm(instance=car)
        else:
            car_form = CarForm()

    context = {
        'bookings': bookings,
        'cars': Car.objects.all(),
        'is_admin': is_admin,
        'last_visited': request.COOKIES.get('last_visited', 'None'),
        'show_car_form': show_car_form,
        'car': car,
        'car_form': car_form,
        **session_context(request)
    }

    return context


# Display Cars
@login_required(login_url='/login/')
def cars(request):
    context = get_cars_context(request)

    response = render(request, 'cars.html', context)
    response.set_cookie('last_visited', 'Cars Page')

    return response


# My Bookings - Logged-in Users Only
@role_required('User')
def my_bookings(request):

    bookings = Booking.objects.select_related(
        'customer',
        'rented_car',
        'payment'
    ).prefetch_related(
        'booking_services__service'
    ).filter(
        user=request.user
    ).order_by('-id')

    context = {
        'bookings': bookings,
        'last_visited': request.COOKIES.get(
            'last_visited', 'None'
        ),
        **session_context(request)
    }

    response = render(
        request,
        'my_bookings.html',
        context
    )

    response.set_cookie('last_visited', 'My Bookings Page')

    return response


# Live Car Search - Fetch API
@login_required(login_url='/login/')
@require_GET
def search_cars(request):
    query = request.GET.get('q', '').strip()

    cars_list = Car.objects.filter(
        Q(brand__icontains=query) |
        Q(model__icontains=query) |
        Q(car_id__icontains=query) |
        Q(car_type__icontains=query)
    )

    results = []

    for car in cars_list:
        results.append({
            'id': car.id,
            'car_id': car.car_id,
            'brand': car.brand,
            'model': car.model,
            'car_type': car.car_type,
            'image': car.image.url if car.image else '',
        })

    return JsonResponse({'cars': results})


# Check whether a car has a booking overlapping the selected dates
def car_has_overlapping_booking(
    car,
    pickup_date,
    return_date,
    exclude_booking_id=None
):
    overlapping_bookings = Booking.objects.filter(
        rented_car=car,
        pickup_date__lt=return_date,
        return_date__gt=pickup_date
    )

    if exclude_booking_id is not None:
        overlapping_bookings = overlapping_bookings.exclude(
            id=exclude_booking_id
        )

    return overlapping_bookings.exists()


# Provide booking dates to the booking page JavaScript
def get_car_availability_data(exclude_booking_id=None):

    bookings = Booking.objects.select_related(
        'rented_car'
    ).all()

    if exclude_booking_id is not None:
        bookings = bookings.exclude(id=exclude_booking_id)

    return [
        {
            'car_id': item.rented_car.car_id,
            'pickup_date': item.pickup_date.isoformat(),
            'return_date': item.return_date.isoformat(),
        }
        for item in bookings
    ]


# Calculate Booking Total
def calculate_booking_total(booking_record):

    car = booking_record.rented_car

    if car is None:
        return 0

    rental_days = (
        booking_record.return_date - booking_record.pickup_date
    ).days

    rental_cost = rental_days * car.rent_per_day

    extra_services_cost = sum(
        item.service.price * item.quantity
        for item in booking_record.booking_services.select_related(
            'service'
        ).all()
    )

    return rental_cost + extra_services_cost


# Update Payment Amount for a Booking
def update_booking_payment(booking_record):

    new_total = calculate_booking_total(booking_record)

    Payment.objects.filter(
        booking=booking_record
    ).update(
        amount=new_total,
        payment_method=booking_record.payment_method
    )

    return new_total


# Update Payments for Multiple Bookings
def update_affected_booking_payments(booking_ids):

    for booking_id in set(booking_ids):

        booking_record = Booking.objects.filter(
            id=booking_id
        ).first()

        if booking_record:
            update_booking_payment(booking_record)


# Create Booking
@login_required(login_url='/login/')
def booking(request):
    last_visited = request.COOKIES.get('last_visited', 'None')

    if request.method == 'POST':
        form = BookingForm(request.POST, request.FILES)

        if form.is_valid():

            selected_service_ids = request.POST.getlist('services')
            selected_services = []
            service_error = None

            for service_id in selected_service_ids:
                try:
                    service = ExtraService.objects.get(
                        id=int(service_id)
                    )

                    quantity = int(
                        request.POST.get(
                            f'quantity_{service.id}',
                            1
                        )
                    )

                    if quantity <= 0:
                        service_error = (
                            'Service quantity must be greater than zero.'
                        )
                        break

                    selected_services.append((service, quantity))

                except (ValueError, TypeError, ExtraService.DoesNotExist):
                    service_error = (
                        'One of the selected extra services is invalid.'
                    )
                    break

            if service_error:
                form.add_error(None, service_error)

            else:
                with transaction.atomic():

                    selected_car = Car.objects.select_for_update().filter(
                        car_id=form.cleaned_data['car_id']
                    ).first()

                    if selected_car is None:
                        form.add_error(
                            'car_id',
                            'Please select a valid car.'
                        )

                    elif car_has_overlapping_booking(
                        selected_car,
                        form.cleaned_data['pickup_date'],
                        form.cleaned_data['return_date']
                    ):
                        form.add_error(
                            'car_id',
                            'This car is already booked for the selected dates. Please choose another car or different dates.'
                        )

                    else:
                        booking_record = form.save(commit=False)

                        booking_record.user = request.user
                        booking_record.rented_car = selected_car

                        customer, created = Customer.objects.get_or_create(
                            email=form.cleaned_data['email'],
                            phone=form.cleaned_data['phone'],
                            defaults={
                                'customer_id': 'CUST' + uuid.uuid4().hex[:6].upper(),
                                'customer_name': form.cleaned_data['customer_name']
                            }
                        )

                        booking_record.customer = customer
                        booking_record.save()

                        for service, quantity in selected_services:
                            BookingService.objects.create(
                                booking=booking_record,
                                service=service,
                                quantity=quantity
                            )

                        total_amount = calculate_booking_total(
                            booking_record
                        )

                        Payment.objects.create(
                            payment_id='PAY' + uuid.uuid4().hex[:7].upper(),
                            booking=booking_record,
                            amount=total_amount,
                            payment_method=booking_record.payment_method,
                            payment_status='Pending'
                        )

                        messages.success(
                            request,
                            'Booking submitted successfully. Your payment is pending confirmation.'
                        )

                        response = redirect('my_bookings')
                        response.set_cookie(
                            'last_visited',
                            'My Bookings Page'
                        )

                        return response

    else:
        form = BookingForm()

    context = {
        'form': form,
        'cars': Car.objects.all(),
        'services': ExtraService.objects.all(),
        'booking': None,
        'selected_services': [],
        'availability_data': get_car_availability_data(),
        'last_visited': last_visited,
        **session_context(request)
    }

    response = render(request, 'booking.html', context)
    response.set_cookie('last_visited', 'Booking Page')

    return response



# Update Booking - Admin Only
@role_required('Admin')
def update_booking(request, id):
    booking_record = get_object_or_404(Booking, id=id)

    if request.method == 'POST':

        form = BookingForm(
            request.POST,
            request.FILES,
            instance=booking_record
        )

        if form.is_valid():

            selected_service_ids = request.POST.getlist('services')
            selected_services = []
            service_error = None

            for service_id in selected_service_ids:
                try:
                    service = ExtraService.objects.get(
                        id=int(service_id)
                    )

                    quantity = int(
                        request.POST.get(
                            f'quantity_{service.id}',
                            1
                        )
                    )

                    if quantity <= 0:
                        service_error = (
                            'Service quantity must be greater than zero.'
                        )
                        break

                    selected_services.append((service, quantity))

                except (ValueError, TypeError, ExtraService.DoesNotExist):
                    service_error = (
                        'One of the selected extra services is invalid.'
                    )
                    break

            if service_error:
                form.add_error(None, service_error)

            else:
                with transaction.atomic():

                    selected_car = Car.objects.select_for_update().filter(
                        car_id=form.cleaned_data['car_id']
                    ).first()

                    if selected_car is None:
                        form.add_error(
                            'car_id',
                            'Please select a valid car.'
                        )

                    elif car_has_overlapping_booking(
                        selected_car,
                        form.cleaned_data['pickup_date'],
                        form.cleaned_data['return_date'],
                        exclude_booking_id=booking_record.id
                    ):
                        form.add_error(
                            'car_id',
                            'This car is already booked for the selected dates. Please choose another car or different dates.'
                        )

                    else:
                        old_licence_name = (
                            booking_record.driving_licence.name
                            if booking_record.driving_licence
                            else None
                        )

                        old_licence_storage = (
                            booking_record.driving_licence.storage
                            if booking_record.driving_licence
                            else None
                        )

                        new_licence = request.FILES.get('driving_licence')

                        updated_booking = form.save(commit=False)
                        updated_booking.rented_car = selected_car

                        customer, created = Customer.objects.get_or_create(
                            email=form.cleaned_data['email'],
                            phone=form.cleaned_data['phone'],
                            defaults={
                                'customer_id': 'CUST' + uuid.uuid4().hex[:6].upper(),
                                'customer_name': form.cleaned_data['customer_name']
                            }
                        )

                        updated_booking.customer = customer
                        updated_booking.save()

                        BookingService.objects.filter(
                            booking=updated_booking
                        ).delete()

                        for service, quantity in selected_services:
                            BookingService.objects.create(
                                booking=updated_booking,
                                service=service,
                                quantity=quantity
                            )

                        update_booking_payment(updated_booking)

                if not form.errors:
                    if new_licence and old_licence_name:

                        new_licence_name = updated_booking.driving_licence.name

                        if old_licence_name != new_licence_name:
                            old_licence_storage.delete(old_licence_name)

                    messages.success(
                        request,
                        'Booking updated successfully!'
                    )

                    return redirect('manage_database')

    else:
        form = BookingForm(instance=booking_record)

    selected_services = list(
        booking_record.booking_services.values_list(
            'service_id',
            'quantity'
        )
    )

    context = {
        'booking': booking_record,
        'form': form,
        'cars': Car.objects.all(),
        'services': ExtraService.objects.all(),
        'selected_services': selected_services,
        'availability_data': get_car_availability_data(
            exclude_booking_id=booking_record.id
        ),
        'last_visited': request.COOKIES.get('last_visited', 'None'),
        **session_context(request)
    }

    return render(request, 'booking.html', context)


# Delete Booking - Admin Only
@role_required('Admin')
def delete_booking(request, id):
    booking_record = get_object_or_404(Booking, id=id)

    if request.method == 'POST':

        if booking_record.driving_licence:
            booking_record.driving_licence.delete(save=False)

        booking_record.delete()

        messages.success(
            request,
            'Booking deleted successfully!'
        )

    return redirect('manage_database')

# Add Car - Admin Only
@role_required('Admin')
def add_car(request):

    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, 'Car added successfully!')
            return redirect('cars')
        else:
            messages.error(request, 'Please correct the errors in the form.')

    else:
        form = CarForm()

    context = get_cars_context(
        request,
        show_car_form=True,
        car_form=form
    )

    return render(request, 'cars.html', context)


# Edit Car - Admin Only
@role_required('Admin')
def edit_car(request, id):
    car = get_object_or_404(Car, id=id)

    if request.method == 'POST':
        form = CarForm(
            request.POST,
            request.FILES,
            instance=car
        )

        if form.is_valid():

            affected_booking_ids = list(
                Booking.objects.filter(
                    rented_car=car
                ).values_list(
                    'id',
                    flat=True
                )
            )

            with transaction.atomic():

                form.save()

                update_affected_booking_payments(
                    affected_booking_ids
                )

            messages.success(
                request,
                'Car details updated successfully.'
            )

            return redirect('cars')

    else:
        form = CarForm(instance=car)

    context = get_cars_context(
        request,
        car=car,
        show_car_form=True,
        car_form=form
    )

    return render(request, 'cars.html', context)


# Delete Car - Admin Only
def delete_car(request, id):
    car = get_object_or_404(Car, id=id)

    if request.method == 'POST':
        try:
            car.delete()

        except Exception:
            context = get_cars_context(request)
            context['error_message'] = (
                'This car cannot be deleted because it has existing bookings.'
            )
            return render(request, 'cars.html', context)

    return redirect('cars')


# Get All Booking Totals
def get_booking_totals():

    totals = {}

    bookings = Booking.objects.select_related(
        'rented_car'
    ).prefetch_related(
        'booking_services__service'
    ).all()

    for booking_record in bookings:
        total = calculate_booking_total(booking_record)

        if total > 0:
            totals[str(booking_record.id)] = total

    return totals


# Shared Database Management Context
def get_database_context():
    return {
        'branches': Branch.objects.all(),
        'customers': Customer.objects.all(),
        'bookings': Booking.objects.select_related(
            'user',
            'customer',
            'rented_car',
            'payment'
        ).prefetch_related(
            'booking_services__service'
        ).order_by('-id'),
        'payments': Payment.objects.select_related('booking').all(),
        'services': ExtraService.objects.all(),
        'booking_services': BookingService.objects.select_related(
            'booking',
            'service'
        ).all(),
    }


# Manage Database Tables - Admin Only
@role_required('Admin')
def manage_database(request):

    context = get_database_context()

    return render(
        request,
        'manage_database.html',
        context
    )


# Database Table Configuration
def get_database_config(table):

    config = {
        'branch': (Branch, BranchForm, 'Branch'),
        'customer': (Customer, CustomerForm, 'Customer'),
        'payment': (Payment, PaymentForm, 'Payment'),
        'service': (ExtraService, ExtraServiceForm, 'Extra Service'),
        'booking_service': (
            BookingService,
            BookingServiceForm,
            'Booking Service'
        ),
    }

    return config.get(table)


# Add or Edit Database Record - Admin Only
@role_required('Admin')
def database_form(request, table, record_id=None):

    config = get_database_config(table)

    if config is None:
        return redirect('manage_database')

    model, form_class, title = config

    if record_id:
        record = get_object_or_404(model, pk=record_id)
    else:
        record = None

    old_payment_status = (
        record.payment_status
        if table == 'payment' and record is not None
        else None
    )

    booking_totals = get_booking_totals()

    if request.method == 'POST':

        form = form_class(
            request.POST,
            instance=record,
            **(
                {'booking_totals': booking_totals}
                if table == 'payment'
                else {}
            )
        )

        if form.is_valid():

            if table == 'payment':
                payment_record = form.save(commit=False)

                correct_amount = calculate_booking_total(
                    payment_record.booking
                )

                payment_record.amount = correct_amount

                if (
                    record is not None and
                    old_payment_status != payment_record.payment_status
                ):
                    payment_record.payment_date = timezone.now()

                payment_record.save()

            elif table == 'service':

                affected_booking_ids = list(
                    BookingService.objects.filter(
                        service=record
                    ).values_list(
                        'booking_id',
                        flat=True
                    )
                ) if record else []

                with transaction.atomic():

                    form.save()

                    update_affected_booking_payments(
                        affected_booking_ids
                    )

            elif table == 'booking_service':

                old_booking_id = (
                    record.booking_id
                    if record is not None
                    else None
                )

                with transaction.atomic():

                    booking_service_record = form.save()

                    affected_booking_ids = [
                        old_booking_id,
                        booking_service_record.booking_id
                    ]

                    update_affected_booking_payments(
                        [
                            booking_id
                            for booking_id in affected_booking_ids
                            if booking_id is not None
                        ]
                    )

            else:
                form.save()

            messages.success(
                request,
                f'{title} record saved successfully.'
            )

            return redirect('manage_database')

    else:

        form = form_class(
            instance=record,
            **(
                {'booking_totals': booking_totals}
                if table == 'payment'
                else {}
            )
        )

    context = get_database_context()

    context.update({
        'form': form,
        'form_title': title,
        'editing_record': record,
        'active_table': table,
        'show_form': True,
        'booking_totals_json': json.dumps(booking_totals),
        **session_context(request)
    })

    return render(
        request,
        'manage_database.html',
        context
    )


# Delete Database Record - Admin Only
@role_required('Admin')
@require_POST
def database_delete(request, table, record_id):

    config = get_database_config(table)

    if config is None:
        return redirect('manage_database')

    model, form_class, title = config

    record = get_object_or_404(model, pk=record_id)

    try:

        affected_booking_ids = []

        if table == 'booking_service':
            affected_booking_ids.append(record.booking_id)

        elif table == 'service':
            affected_booking_ids = list(
                BookingService.objects.filter(
                    service=record
                ).values_list(
                    'booking_id',
                    flat=True
                )
            )

        with transaction.atomic():

            record.delete()

            if affected_booking_ids:
                update_affected_booking_payments(
                    affected_booking_ids
                )

        messages.success(
            request,
            f'{title} record deleted successfully.'
        )

    except Exception:
        messages.error(
            request,
            f'This {title} record could not be deleted.'
        )

    return redirect('manage_database')
