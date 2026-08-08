from django.contrib import admin
from .models import Destination, TravelPackage, Review, Wishlist, Coupon


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'country', 'is_featured', 'created_at')
    list_filter = ('country', 'is_featured')
    search_fields = ('name', 'city', 'country')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(TravelPackage)
class TravelPackageAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'destination', 'package_type', 'price',
        'discount_price', 'available_seats', 'is_featured',
    )
    list_filter = ('package_type', 'is_featured', 'destination')
    search_fields = ('name', 'destination__name')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('user', 'package', 'rating', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'rating')
    actions = ['approve_reviews']

    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = "Approve selected reviews"


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'package', 'added_at')


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percent', 'valid_from', 'valid_to', 'is_active')
