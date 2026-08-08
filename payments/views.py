from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail

from bookings.models import Booking


def _send_booking_confirmation_email(booking):
    subject = f"Booking Confirmed - {booking.booking_id}"
    message = (
        f"Hi {booking.user.first_name or booking.user.username},\n\n"
        f"Your booking for '{booking.package.name}' is confirmed!\n\n"
        f"Booking ID: {booking.booking_id}\n"
        f"Travel Date: {booking.travel_date}\n"
        f"Travelers: {booking.number_of_travelers}\n"
        f"Total Paid: Rs. {booking.total_amount}\n\n"
        f"Thank you for choosing us. Safe travels!\n"
    )
    try:
        send_mail(
            subject, message, settings.DEFAULT_FROM_EMAIL,
            [booking.user.email], fail_silently=True,
        )
    except Exception:
        # Never let email issues break the payment flow
        pass


@login_required
def initiate_payment(request):
    booking_id = request.session.get('booking_id')
    if not booking_id:
        messages.error(request, 'No pending booking found.')
        return redirect('package_list')

    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    amount_paise = int(booking.total_amount * 100)  # Razorpay expects amount in paise

    context = {
        'booking': booking,
        'amount_paise': amount_paise,
        'razorpay_key': settings.RAZORPAY_KEY_ID,
        'demo_mode': settings.PAYMENTS_DEMO_MODE,
    }

    if settings.PAYMENTS_DEMO_MODE:
        # No real Razorpay keys configured - render a demo "checkout" page
        # so the project remains fully runnable for academic/demo purposes.
        return render(request, 'payments/payment.html', context)

    import razorpay
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    order = client.order.create(data={
        'amount': amount_paise,
        'currency': 'INR',
        'receipt': booking.booking_id,
        'payment_capture': 1,
    })
    context['order_id'] = order['id']
    return render(request, 'payments/payment.html', context)


@login_required
def payment_success(request):
    """Called after successful payment (real Razorpay callback or demo 'Pay Now' button)."""
    booking_id = request.session.get('booking_id')
    if not booking_id:
        messages.error(request, 'No pending booking found.')
        return redirect('package_list')

    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)

    booking.payment_status = True
    booking.status = 'confirmed'
    booking.save()

    package = booking.package
    if package.available_seats >= booking.number_of_travelers:
        package.available_seats -= booking.number_of_travelers
        package.save()

    request.session.pop('booking_id', None)

    _send_booking_confirmation_email(booking)

    messages.success(request, f'Booking confirmed! Your booking ID is {booking.booking_id}.')
    return redirect('my_bookings')


@login_required
def payment_failed(request):
    booking_id = request.session.get('booking_id')
    if booking_id:
        Booking.objects.filter(booking_id=booking_id, user=request.user).update(status='cancelled')
    messages.error(request, 'Payment failed or was cancelled. Please try booking again.')
    return redirect('package_list')
