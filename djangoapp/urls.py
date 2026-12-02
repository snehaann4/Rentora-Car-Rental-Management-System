
from django.urls import path
from . import views

urlpatterns = [

    # Home and Authentication
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Cars
    path('cars/', views.cars, name='cars'),
    path('search-cars/', views.search_cars, name='search_cars'),
    path('add-car/', views.add_car, name='add_car'),
    path('edit-car/<int:id>/', views.edit_car, name='edit_car'),
    path('delete-car/<int:id>/', views.delete_car, name='delete_car'),

    # Bookings
    path('booking/', views.booking, name='booking'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('update/<int:id>/', views.update_booking, name='update_booking'),
    path('delete/<int:id>/', views.delete_booking, name='delete_booking'),

    # Dashboards
    path(
        'admin-dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),
    path(
        'user-dashboard/',
        views.user_dashboard,
        name='user_dashboard'
    ),

    # User Management
    path(
        'manage-users/',
        views.manage_users,
        name='manage_users'
    ),
    path(
        'delete-user/<int:user_id>/',
        views.delete_user,
        name='delete_user'
    ),

    # Database Management
    path(
        'manage-database/',
        views.manage_database,
        name='manage_database'
    ),

    # Add Database Record
    path(
        'database/<str:table>/add/',
        views.database_form,
        name='database_add'
    ),

    # Edit Database Record
    path(
        'database/<str:table>/<int:record_id>/edit/',
        views.database_form,
        name='database_edit'
    ),

    # Delete Database Record
    path(
        'database/<str:table>/<int:record_id>/delete/',
        views.database_delete,
        name='database_delete'
    ),
]
