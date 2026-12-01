
from django.contrib import admin
from .models import (
    Branch,
    Car,
    Customer,
    Booking,
    Payment,
    ExtraService,
    BookingService
)

admin.site.register(Branch)
admin.site.register(Car)
admin.site.register(Customer)
admin.site.register(Booking)
admin.site.register(Payment)
admin.site.register(ExtraService)
admin.site.register(BookingService)
