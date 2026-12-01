
from django.db import models
from django.db.models import Q
from django.conf import settings
from django.utils import timezone
from django.db.models.functions import Now


# 1. Branch Table
class Branch(models.Model):
    branch_id = models.CharField(max_length=10, unique=True)
    branch_name = models.CharField(max_length=100)
    location = models.CharField(max_length=100)

    def __str__(self):
        return self.branch_name


# 2. Car Table
class Car(models.Model):
    car_id = models.CharField(max_length=10, unique=True)
    car_number = models.CharField(max_length=20, unique=True)
    brand = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    car_type = models.CharField(max_length=30)
    seats = models.PositiveIntegerField()
    rent_per_day = models.PositiveIntegerField()
    status = models.CharField(max_length=20)

    image = models.ImageField(
        upload_to='car_images/',
        blank=True,
        null=True
    )

    branch = models.ForeignKey(
        Branch,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cars'
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(seats__gt=0),
                name='car_seats_positive'
            ),
            models.CheckConstraint(
                condition=Q(rent_per_day__gt=0),
                name='car_rent_positive'
            ),
        ]

    def __str__(self):
        return self.brand + " " + self.model


# 3. Customer Table
class Customer(models.Model):
    customer_id = models.CharField(max_length=10, unique=True)
    customer_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)

    def __str__(self):
        return self.customer_name


# 4. Booking Table
class Booking(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='bookings'
    )

    rented_car = models.ForeignKey(
        Car,
        on_delete=models.PROTECT,
        related_name='bookings',
        db_column='rented_car_id'
    )

    pickup_date = models.DateField()
    return_date = models.DateField()
    pickup_location = models.CharField(max_length=100)
    payment_method = models.CharField(max_length=20)
    requirements = models.TextField(blank=True)

    driving_licence = models.FileField(
        upload_to='licences/',
        blank=True,
        null=True
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(return_date__gt=models.F('pickup_date')),
                name='booking_return_after_pickup'
            ),
        ]

    def __str__(self):
        return self.customer.customer_name


# 5. Payment Table
class Payment(models.Model):
    payment_id = models.CharField(max_length=10, unique=True)

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='payment'
    )

    amount = models.PositiveIntegerField()
    payment_method = models.CharField(max_length=20)

    payment_status = models.CharField(
        max_length=20,
        default='Pending',
        db_default='Pending'
    )

    payment_date = models.DateTimeField(
        default=timezone.now,
        db_default=Now()
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gt=0),
                name='payment_amount_positive'
            ),
        ]

    def __str__(self):
        return self.payment_id


# 6. Extra Service Table
class ExtraService(models.Model):
    service_id = models.CharField(max_length=10, unique=True)
    service_name = models.CharField(max_length=100)
    price = models.PositiveIntegerField()

    bookings = models.ManyToManyField(
        Booking,
        through='BookingService',
        related_name='extra_services'
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(price__gt=0),
                name='service_price_positive'
            ),
        ]

    def __str__(self):
        return self.service_name


# 7. Booking-Service Junction Table
class BookingService(models.Model):

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='booking_services'
    )

    service = models.ForeignKey(
        ExtraService,
        on_delete=models.CASCADE,
        related_name='booking_services'
    )

    quantity = models.PositiveIntegerField(
        default=1,
        db_default=1
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['booking', 'service'],
                name='unique_booking_service'
            ),
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name='booking_service_quantity_positive'
            ),
        ]

    def __str__(self):
        return str(self.booking.id) + " - " + self.service.service_name
