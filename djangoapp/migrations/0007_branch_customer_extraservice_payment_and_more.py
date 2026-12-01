
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def transfer_existing_data(apps, schema_editor):
    Car = apps.get_model('djangoapp', 'Car')
    Booking = apps.get_model('djangoapp', 'Booking')
    Customer = apps.get_model('djangoapp', 'Customer')

    database = schema_editor.connection.alias

    bookings = Booking.objects.using(database).all()

    for booking in bookings:

        # Create a Customer from existing booking details
        customer, created = Customer.objects.using(database).get_or_create(
            email=booking.email,
            phone=booking.phone,
            defaults={
                'customer_id': f'CUST{booking.pk}',
                'customer_name': booking.customer_name,
            }
        )

        # Connect booking to Customer
        booking.customer_id = customer.pk

        # Connect booking to the existing Car
        car = Car.objects.using(database).filter(
            car_id=booking.car_id
        ).first()

        if car:
            booking.rented_car_id = car.pk

        booking.save(
            using=database,
            update_fields=['customer', 'rented_car']
        )


class Migration(migrations.Migration):

    dependencies = [
        ('djangoapp', '0006_car_image'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Branch',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID'
                )),
                ('branch_id', models.CharField(max_length=10, unique=True)),
                ('branch_name', models.CharField(max_length=100)),
                ('location', models.CharField(max_length=100)),
            ],
        ),

        migrations.CreateModel(
            name='Customer',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID'
                )),
                ('customer_id', models.CharField(max_length=10, unique=True)),
                ('customer_name', models.CharField(max_length=100)),
                ('email', models.EmailField(max_length=254)),
                ('phone', models.CharField(max_length=15)),
            ],
        ),

        migrations.CreateModel(
            name='ExtraService',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID'
                )),
                ('service_id', models.CharField(max_length=10, unique=True)),
                ('service_name', models.CharField(max_length=100)),
                ('price', models.PositiveIntegerField()),
            ],
        ),

        migrations.CreateModel(
            name='Payment',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID'
                )),
                ('payment_id', models.CharField(max_length=10, unique=True)),
                ('amount', models.PositiveIntegerField()),
                ('payment_method', models.CharField(max_length=20)),
                ('payment_status', models.CharField(
                    default='Pending',
                    max_length=20
                )),
                ('payment_date', models.DateTimeField(auto_now_add=True)),
            ],
        ),

        migrations.AddField(
            model_name='booking',
            name='rented_car',
            field=models.ForeignKey(
                blank=True,
                db_column='rented_car_id',
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='bookings',
                to='djangoapp.car'
            ),
        ),

        migrations.AlterField(
            model_name='car',
            name='car_id',
            field=models.CharField(max_length=10, unique=True),
        ),

        migrations.AlterField(
            model_name='car',
            name='car_number',
            field=models.CharField(max_length=20, unique=True),
        ),

        migrations.AlterField(
            model_name='car',
            name='rent_per_day',
            field=models.PositiveIntegerField(),
        ),

        migrations.AlterField(
            model_name='car',
            name='seats',
            field=models.PositiveIntegerField(),
        ),

        migrations.CreateModel(
            name='BookingService',
            fields=[
                ('id', models.BigAutoField(
                    auto_created=True,
                    primary_key=True,
                    serialize=False,
                    verbose_name='ID'
                )),
                ('quantity', models.PositiveIntegerField(default=1)),
                ('booking', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='booking_services',
                    to='djangoapp.booking'
                )),
            ],
        ),

        migrations.AddField(
            model_name='car',
            name='branch',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='cars',
                to='djangoapp.branch'
            ),
        ),

        migrations.AddConstraint(
            model_name='car',
            constraint=models.CheckConstraint(
                condition=models.Q(('seats__gt', 0)),
                name='car_seats_positive'
            ),
        ),

        migrations.AddConstraint(
            model_name='car',
            constraint=models.CheckConstraint(
                condition=models.Q(('rent_per_day__gt', 0)),
                name='car_rent_positive'
            ),
        ),

        migrations.AddField(
            model_name='booking',
            name='customer',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name='bookings',
                to='djangoapp.customer'
            ),
        ),

        migrations.AddConstraint(
            model_name='booking',
            constraint=models.CheckConstraint(
                condition=models.Q(
                    ('return_date__gt', models.F('pickup_date'))
                ),
                name='booking_return_after_pickup'
            ),
        ),

        migrations.AddField(
            model_name='extraservice',
            name='bookings',
            field=models.ManyToManyField(
                related_name='extra_services',
                through='djangoapp.BookingService',
                to='djangoapp.booking'
            ),
        ),

        migrations.AddField(
            model_name='bookingservice',
            name='service',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='booking_services',
                to='djangoapp.extraservice'
            ),
        ),

        migrations.AddField(
            model_name='payment',
            name='booking',
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='payment',
                to='djangoapp.booking'
            ),
        ),

        migrations.AddConstraint(
            model_name='extraservice',
            constraint=models.CheckConstraint(
                condition=models.Q(('price__gt', 0)),
                name='service_price_positive'
            ),
        ),

        migrations.AddConstraint(
            model_name='bookingservice',
            constraint=models.UniqueConstraint(
                fields=('booking', 'service'),
                name='unique_booking_service'
            ),
        ),

        migrations.AddConstraint(
            model_name='bookingservice',
            constraint=models.CheckConstraint(
                condition=models.Q(('quantity__gt', 0)),
                name='booking_service_quantity_positive'
            ),
        ),

        migrations.AddConstraint(
            model_name='payment',
            constraint=models.CheckConstraint(
                condition=models.Q(('amount__gt', 0)),
                name='payment_amount_positive'
            ),
        ),

        migrations.RunPython(
            transfer_existing_data,
            migrations.RunPython.noop
        ),
    ]
