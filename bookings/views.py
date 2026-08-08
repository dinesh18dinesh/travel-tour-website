from datetime import datetime

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse

from destinations.models import TravelPackage
from .models import Booking


@login_required
def book_package(request, slug):
    package = get_object_or_404(TravelPackage, slug=slug)

    if request.method == 'POST':
        travel_date = request.POST.get('travel_date')
        number_of_travelers = int(request.POST.get('number_of_travelers', 1))
        special_requests = request.POST.get('special_requests', '')

        if package.available_seats < number_of_travelers:
            messages.error(request, 'Not enough seats available for this package.')
            return redirect('package_detail', slug=package.slug)

        total_amount = package.effective_price * number_of_travelers

        booking = Booking.objects.create(
            user=request.user,
            package=package,
            travel_date=travel_date,
            number_of_travelers=number_of_travelers,
            total_amount=total_amount,
            special_requests=special_requests,
            payment_status=False,
        )

        # Store booking reference in session so the payments app can pick it up
        request.session['booking_id'] = booking.booking_id

        return redirect('initiate_payment')

    return render(request, 'bookings/book_package.html', {'package': package})


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related('package')
    return render(request, 'bookings/my_bookings.html', {'bookings': bookings})


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    if booking.status in ('pending', 'confirmed'):
        booking.status = 'cancelled'
        if booking.payment_status:
            # Restore seats since the trip won't happen
            booking.package.available_seats += booking.number_of_travelers
            booking.package.save()
        booking.save()
        messages.success(request, f'Booking {booking.booking_id} has been cancelled.')
    else:
        messages.warning(request, 'This booking cannot be cancelled.')
    return redirect('my_bookings')


@login_required
def download_invoice(request, booking_id):
    """Generate a simple PDF invoice for a confirmed booking using reportlab."""
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import cm

    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{booking.booking_id}.pdf"'

    p = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    p.setFont("Helvetica-Bold", 18)
    p.drawString(2 * cm, height - 2 * cm, "Travel & Tourism Website")
    p.setFont("Helvetica", 12)
    p.drawString(2 * cm, height - 2.8 * cm, "Booking Invoice")
    p.line(2 * cm, height - 3.1 * cm, width - 2 * cm, height - 3.1 * cm)

    lines = [
        f"Invoice Date: {datetime.now().strftime('%B %d, %Y')}",
        f"Booking ID: {booking.booking_id}",
        f"Customer: {booking.user.get_full_name() or booking.user.username}",
        f"Email: {booking.user.email}",
        "",
        f"Package: {booking.package.name}",
        f"Destination: {booking.package.destination.city}, {booking.package.destination.country}",
        f"Travel Date: {booking.travel_date}",
        f"Travelers: {booking.number_of_travelers}",
        f"Status: {booking.get_status_display()}",
        f"Payment Status: {'Paid' if booking.payment_status else 'Unpaid'}",
        "",
        f"Total Amount: Rs. {booking.total_amount}",
    ]

    y = height - 4 * cm
    for line in lines:
        p.drawString(2 * cm, y, line)
        y -= 0.8 * cm

    p.setFont("Helvetica-Oblique", 9)
    p.drawString(2 * cm, 2 * cm, "Thank you for booking with us! Safe travels.")
    p.showPage()
    p.save()
    return response
