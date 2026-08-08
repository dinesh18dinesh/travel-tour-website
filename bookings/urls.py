from django.urls import path
from . import views

urlpatterns = [
    path('book/<slug:slug>/', views.book_package, name='book_package'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel/<str:booking_id>/', views.cancel_booking, name='cancel_booking'),
    path('invoice/<str:booking_id>/', views.download_invoice, name='download_invoice'),
]
