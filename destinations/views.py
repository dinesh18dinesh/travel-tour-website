from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Q
from django.core.paginator import Paginator

from .models import Destination, TravelPackage, Review, Wishlist


def home(request):
    """Homepage: hero banner, featured destinations, featured packages."""
    featured_destinations = Destination.objects.filter(is_featured=True)[:6] \
        or Destination.objects.all()[:6]
    featured_packages = TravelPackage.objects.filter(is_featured=True)[:6]

    context = {
        'featured_destinations': featured_destinations,
        'featured_packages': featured_packages,
    }
    return render(request, 'destinations/home.html', context)


def destination_list(request):
    """Grid of all destinations with optional search."""
    destinations = Destination.objects.all()
    query = request.GET.get('q')
    if query:
        destinations = destinations.filter(
            Q(name__icontains=query) | Q(city__icontains=query) | Q(country__icontains=query)
        )

    paginator = Paginator(destinations, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'destinations/destination_list.html', {
        'page_obj': page_obj,
        'query': query or '',
    })


def destination_detail(request, slug):
    destination = get_object_or_404(Destination, slug=slug)
    packages = destination.packages.all()
    return render(request, 'destinations/destination_detail.html', {
        'destination': destination,
        'packages': packages,
    })


def package_list(request):
    """Browse & filter travel packages."""
    packages = TravelPackage.objects.select_related('destination').all()

    package_type = request.GET.get('type')
    if package_type:
        packages = packages.filter(package_type=package_type)

    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        packages = packages.filter(price__gte=min_price)
    if max_price:
        packages = packages.filter(price__lte=max_price)

    duration = request.GET.get('duration')
    if duration:
        packages = packages.filter(duration_days=duration)

    query = request.GET.get('q')
    if query:
        packages = packages.filter(
            Q(name__icontains=query) | Q(destination__name__icontains=query)
        )

    paginator = Paginator(packages, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'package_types': TravelPackage.PACKAGE_TYPES,
        'selected_type': package_type or '',
    }
    return render(request, 'destinations/package_list.html', context)


def package_detail(request, slug):
    package = get_object_or_404(TravelPackage, slug=slug)
    reviews = package.reviews.filter(is_approved=True)

    user_has_booked = False
    is_wishlisted = False
    if request.user.is_authenticated:
        from bookings.models import Booking
        user_has_booked = Booking.objects.filter(
            user=request.user, package=package, status='confirmed'
        ).exists()
        is_wishlisted = Wishlist.objects.filter(user=request.user, package=package).exists()

    if request.method == 'POST' and request.user.is_authenticated:
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        if rating and comment:
            Review.objects.update_or_create(
                user=request.user,
                package=package,
                defaults={'rating': rating, 'comment': comment, 'is_approved': False},
            )
            messages.success(request, 'Thanks! Your review has been submitted for approval.')
            return redirect('package_detail', slug=slug)

    context = {
        'package': package,
        'reviews': reviews,
        'avg_rating': reviews.aggregate(Avg('rating'))['rating__avg'],
        'user_has_booked': user_has_booked,
        'is_wishlisted': is_wishlisted,
    }
    return render(request, 'destinations/package_detail.html', context)


@login_required
def toggle_wishlist(request, slug):
    package = get_object_or_404(TravelPackage, slug=slug)
    wishlist_item, created = Wishlist.objects.get_or_create(user=request.user, package=package)
    if not created:
        wishlist_item.delete()
        messages.info(request, 'Removed from wishlist.')
    else:
        messages.success(request, 'Added to wishlist!')
    return redirect('package_detail', slug=slug)


@login_required
def wishlist_view(request):
    items = Wishlist.objects.filter(user=request.user).select_related('package')
    return render(request, 'destinations/wishlist.html', {'items': items})


def blog(request):
    """Simple static travel-tips blog section."""
    posts = [
        {
            'title': 'Top 10 Packing Tips for Every Traveler',
            'excerpt': 'Pack light, pack smart — here is how seasoned travelers do it.',
        },
        {
            'title': 'Best Time to Visit Popular Destinations',
            'excerpt': 'Weather, crowds and prices all change with the seasons.',
        },
        {
            'title': 'Budget Travel: See More, Spend Less',
            'excerpt': 'Practical tricks to stretch your travel budget further.',
        },
    ]
    return render(request, 'destinations/blog.html', {'posts': posts})
