from django.contrib import admin
from .models import Booking, Coupon


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'booking_id', 'user', 'package', 'travel_date',
        'number_of_travelers', 'total_amount', 'status', 'payment_status',
    )
    list_filter = ('status', 'payment_status', 'travel_date')
    search_fields = ('booking_id', 'user__username', 'package__name')
    actions = ['mark_confirmed', 'mark_cancelled', 'mark_completed']

    def mark_confirmed(self, request, queryset):
        queryset.update(status='confirmed')
    mark_confirmed.short_description = "Mark selected bookings as Confirmed"

    def mark_cancelled(self, request, queryset):
        queryset.update(status='cancelled')
    mark_cancelled.short_description = "Mark selected bookings as Cancelled"

    def mark_completed(self, request, queryset):
        queryset.update(status='completed')
    mark_completed.short_description = "Mark selected bookings as Completed"


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'booking', 'discount_amount')
