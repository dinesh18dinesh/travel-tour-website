import random
from datetime import datetime

from django.db import models
from django.contrib.auth.models import User
from destinations.models import TravelPackage


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]

    booking_id = models.CharField(max_length=30, unique=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    package = models.ForeignKey(TravelPackage, on_delete=models.CASCADE, related_name='bookings')
    travel_date = models.DateField()
    number_of_travelers = models.PositiveIntegerField(default=1)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    special_requests = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_status = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.booking_id:
            self.booking_id = (
                f"TRV{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return self.booking_id


class Coupon(models.Model):
    """Simple coupon usage record tied to a booking (optional feature)."""
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='coupon_used')
    code = models.CharField(max_length=30)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.code} on {self.booking.booking_id}"
