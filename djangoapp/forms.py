
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import (
    Booking,
    Car,
    Customer,
    Branch,
    Payment,
    ExtraService,
    BookingService
)


# Signup Form
class SignupForm(UserCreationForm):
    email = forms.EmailField()

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2'
        ]


# Booking Form
class BookingForm(forms.ModelForm):

    PAYMENT_CHOICES = [
        ('UPI', 'UPI'),
        ('Card', 'Card'),
        ('Cash', 'Cash'),
    ]

    customer_name = forms.CharField(max_length=100)
    email = forms.EmailField()
    phone = forms.CharField(max_length=15)

    car_id = forms.ChoiceField(
        choices=[],
        label='Select Car'
    )

    payment_method = forms.ChoiceField(
        choices=PAYMENT_CHOICES
    )

    class Meta:
        model = Booking
        fields = [
            'pickup_date',
            'return_date',
            'pickup_location',
            'payment_method',
            'requirements',
            'driving_licence'
        ]

        widgets = {
            'pickup_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'return_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'requirements': forms.Textarea(
                attrs={'rows': 3}
            ),
            'driving_licence': forms.FileInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        today = timezone.localdate()

        self.fields['pickup_date'].widget.attrs['min'] = (
            today.isoformat()
        )

        self.fields['return_date'].widget.attrs['min'] = (
            today.isoformat()
        )

        # Display all cars.
        # Availability will be checked using booking dates.
        self.fields['car_id'].choices = [
            ('', 'Select Car')
        ] + [
            (
                car.car_id,
                f'{car.brand} {car.model} - ₹{car.rent_per_day}/day'
            )
            for car in Car.objects.all()
        ]

        if self.instance and self.instance.pk:

            if self.instance.customer:
                self.fields['customer_name'].initial = (
                    self.instance.customer.customer_name
                )
                self.fields['email'].initial = (
                    self.instance.customer.email
                )
                self.fields['phone'].initial = (
                    self.instance.customer.phone
                )

            if self.instance.rented_car:
                self.fields['car_id'].initial = (
                    self.instance.rented_car.car_id
                )

            if self.instance.driving_licence:
                self.fields['driving_licence'].required = False

        else:
            self.fields['driving_licence'].required = True

    def clean_pickup_date(self):
        pickup = self.cleaned_data.get('pickup_date')
        today = timezone.localdate()

        if pickup and pickup < today:
            raise forms.ValidationError(
                'Pickup date cannot be earlier than today.'
            )

        return pickup

    def clean_driving_licence(self):
        file = self.cleaned_data.get('driving_licence')

        if file:
            allowed_extensions = ['.jpg', '.jpeg', '.png', '.pdf']
            extension = '.' + file.name.rsplit('.', 1)[-1].lower()

            if extension not in allowed_extensions:
                raise forms.ValidationError(
                    'Only JPG, JPEG, PNG and PDF files are allowed.'
                )

            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    'File size must not exceed 5 MB.'
                )

        return file

    def clean(self):
        cleaned_data = super().clean()

        pickup = cleaned_data.get('pickup_date')
        return_date = cleaned_data.get('return_date')

        if pickup and return_date and return_date <= pickup:
            self.add_error(
                'return_date',
                'Return date must be after pickup date.'
            )

        selected_car = cleaned_data.get('car_id')

        if selected_car:
            car = Car.objects.filter(car_id=selected_car).first()

            if car is None:
                self.add_error(
                    'car_id',
                    'Please select a valid car.'
                )

        return cleaned_data


# Car Form
class CarForm(forms.ModelForm):

    class Meta:
        model = Car
        fields = [
            'car_id',
            'car_number',
            'brand',
            'model',
            'car_type',
            'seats',
            'rent_per_day',
            'image',
            'branch'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['image'].required = False

        self.fields['branch'].required = True
        self.fields['branch'].empty_label = 'Select a Branch'


# Customer Form
class CustomerForm(forms.ModelForm):

    class Meta:
        model = Customer
        fields = [
            'customer_id',
            'customer_name',
            'email',
            'phone'
        ]


# Branch Form
class BranchForm(forms.ModelForm):

    class Meta:
        model = Branch
        fields = [
            'branch_id',
            'branch_name',
            'location'
        ]


# Payment Form
class PaymentForm(forms.ModelForm):

    PAYMENT_METHOD_CHOICES = [
        ('UPI', 'UPI'),
        ('Card', 'Card'),
        ('Cash', 'Cash'),
        ('Net Banking', 'Net Banking'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Completed', 'Completed'),
        ('Failed', 'Failed'),
    ]

    booking = forms.ModelChoiceField(
        queryset=Booking.objects.all(),
        empty_label='Select Booking',
        label='Booking'
    )

    amount = forms.TypedChoiceField(
        choices=[('', 'Select Booking First')],
        coerce=int,
        label='Amount'
    )

    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHOD_CHOICES
    )

    payment_status = forms.ChoiceField(
        choices=PAYMENT_STATUS_CHOICES
    )

    class Meta:
        model = Payment
        fields = [
            'payment_id',
            'booking',
            'amount',
            'payment_method',
            'payment_status'
        ]

    def __init__(self, *args, **kwargs):

        self.booking_totals = kwargs.pop(
            'booking_totals',
            {}
        )

        super().__init__(*args, **kwargs)

        self.fields['booking'].label_from_instance = (
            lambda booking: (
                f"Booking {booking.id} - "
                f"{booking.customer.customer_name if booking.customer else 'Unknown Customer'}"
            )
        )

        self.fields['amount'].widget.attrs.update({
            'id': 'id_amount'
        })

        selected_booking_id = None

        if self.is_bound:
            selected_booking_id = self.data.get('booking')

        elif self.instance and self.instance.pk:
            selected_booking_id = self.instance.booking_id

        amount_choices = [
            ('', 'Select Booking First')
        ]

        if selected_booking_id:
            total = self.booking_totals.get(
                str(selected_booking_id)
            )

            if total is not None:
                amount_choices.append(
                    (str(total), f'₹{total}')
                )

        self.fields['amount'].choices = amount_choices

    def clean(self):

        cleaned_data = super().clean()

        selected_booking = cleaned_data.get('booking')
        entered_amount = cleaned_data.get('amount')

        if selected_booking and entered_amount is not None:

            expected_amount = self.booking_totals.get(
                str(selected_booking.id)
            )

            if expected_amount is None:
                self.add_error(
                    'booking',
                    'The total for this booking could not be calculated.'
                )

            elif entered_amount != expected_amount:
                self.add_error(
                    'amount',
                    'The payment amount must match the calculated booking total.'
                )

        return cleaned_data


# Extra Service Form
class ExtraServiceForm(forms.ModelForm):

    class Meta:
        model = ExtraService
        fields = [
            'service_id',
            'service_name',
            'price'
        ]


# Booking Service Form
class BookingServiceForm(forms.ModelForm):

    class Meta:
        model = BookingService
        fields = [
            'booking',
            'service',
            'quantity'
        ]
