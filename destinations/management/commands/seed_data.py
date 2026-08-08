from django.core.management.base import BaseCommand
from destinations.models import Destination, TravelPackage


SAMPLE_DESTINATIONS = [
    {
        'name': 'Goa Beaches', 'city': 'Goa', 'country': 'India',
        'description': 'Golden beaches, vibrant nightlife, and Portuguese heritage.',
        'latitude': 15.2993, 'longitude': 74.1240, 'best_time_to_visit': 'Nov - Feb',
        'is_featured': True,
    },
    {
        'name': 'Manali Hills', 'city': 'Manali', 'country': 'India',
        'description': 'Snow-capped mountains, adventure sports, and scenic valleys.',
        'latitude': 32.2432, 'longitude': 77.1892, 'best_time_to_visit': 'Mar - Jun',
        'is_featured': True,
    },
    {
        'name': 'Kerala Backwaters', 'city': 'Alleppey', 'country': 'India',
        'description': 'Serene houseboats gliding through lush green backwaters.',
        'latitude': 9.4981, 'longitude': 76.3388, 'best_time_to_visit': 'Sep - Mar',
        'is_featured': True,
    },
    {
        'name': 'Jaipur Heritage', 'city': 'Jaipur', 'country': 'India',
        'description': 'The Pink City, home to majestic forts and royal palaces.',
        'latitude': 26.9124, 'longitude': 75.7873, 'best_time_to_visit': 'Oct - Mar',
        'is_featured': False,
    },
    {
        'name': 'Bali Paradise', 'city': 'Denpasar', 'country': 'Indonesia',
        'description': 'Tropical beaches, ancient temples, and lush rice terraces.',
        'latitude': -8.6500, 'longitude': 115.2167, 'best_time_to_visit': 'Apr - Oct',
        'is_featured': True,
    },
    {
        'name': 'Swiss Alps', 'city': 'Interlaken', 'country': 'Switzerland',
        'description': 'Dramatic alpine scenery, lakes, and world-class skiing.',
        'latitude': 46.6863, 'longitude': 7.8632, 'best_time_to_visit': 'Jun - Sep',
        'is_featured': False,
    },
]

SAMPLE_PACKAGES = [
    {
        'name': 'Goa Beach Getaway', 'destination_city': 'Goa', 'duration_days': 4,
        'price': 15999, 'discount_price': 12999, 'package_type': 'beach',
        'inclusions': 'Hotel stay, Breakfast, Airport transfer, Beach activities',
        'exclusions': 'Flights, Alcohol, Personal expenses',
        'itinerary': 'Day 1: Arrival & beach relaxation\nDay 2: Water sports\nDay 3: Old Goa churches tour\nDay 4: Departure',
        'is_featured': True,
    },
    {
        'name': 'Manali Adventure Trek', 'destination_city': 'Manali', 'duration_days': 5,
        'price': 18999, 'discount_price': None, 'package_type': 'adventure',
        'inclusions': 'Camping, Trekking guide, All meals, Equipment',
        'exclusions': 'Personal gear, Travel insurance',
        'itinerary': 'Day 1: Arrival & acclimatization\nDay 2-3: Trekking\nDay 4: River rafting\nDay 5: Departure',
        'is_featured': True,
    },
    {
        'name': 'Kerala Houseboat Bliss', 'destination_city': 'Alleppey', 'duration_days': 3,
        'price': 13999, 'discount_price': 10999, 'package_type': 'cultural',
        'inclusions': 'Houseboat stay, All meals, Village tour',
        'exclusions': 'Flights, Tips',
        'itinerary': 'Day 1: Houseboat check-in & backwater cruise\nDay 2: Village visit\nDay 3: Departure',
        'is_featured': True,
    },
    {
        'name': 'Royal Jaipur Tour', 'destination_city': 'Jaipur', 'duration_days': 3,
        'price': 11999, 'discount_price': None, 'package_type': 'cultural',
        'inclusions': 'Hotel, Breakfast, Fort entry tickets, Guide',
        'exclusions': 'Lunch/Dinner, Shopping',
        'itinerary': 'Day 1: Amber Fort & City Palace\nDay 2: Hawa Mahal & local bazaars\nDay 3: Departure',
        'is_featured': False,
    },
    {
        'name': 'Bali Island Escape', 'destination_city': 'Denpasar', 'duration_days': 6,
        'price': 45999, 'discount_price': 39999, 'package_type': 'beach',
        'inclusions': 'Resort stay, Breakfast, Airport transfer, Temple tour',
        'exclusions': 'International flights, Visa fees',
        'itinerary': 'Day 1: Arrival\nDay 2-3: Beach & water sports\nDay 4: Ubud rice terraces\nDay 5: Temple tour\nDay 6: Departure',
        'is_featured': True,
    },
    {
        'name': 'Swiss Alps Wildlife & Scenery', 'destination_city': 'Interlaken', 'duration_days': 7,
        'price': 89999, 'discount_price': None, 'package_type': 'wildlife',
        'inclusions': 'Hotel stay, Breakfast, Cable car passes, Alpine hikes',
        'exclusions': 'Flights, Visa, Travel insurance',
        'itinerary': 'Day 1: Arrival\nDay 2-3: Jungfraujoch excursion\nDay 4-5: Lake cruises & hiking\nDay 6: Free day\nDay 7: Departure',
        'is_featured': False,
    },
]


class Command(BaseCommand):
    help = 'Seeds the database with sample destinations and travel packages for demo purposes.'

    def handle(self, *args, **options):
        created_destinations = 0
        for dest_data in SAMPLE_DESTINATIONS:
            _, created = Destination.objects.get_or_create(
                name=dest_data['name'],
                defaults=dest_data,
            )
            if created:
                created_destinations += 1

        created_packages = 0
        for pkg_data in SAMPLE_PACKAGES:
            city = pkg_data.pop('destination_city')
            destination = Destination.objects.filter(city=city).first()
            if not destination:
                continue
            _, created = TravelPackage.objects.get_or_create(
                name=pkg_data['name'],
                defaults={**pkg_data, 'destination': destination},
            )
            if created:
                created_packages += 1

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {created_destinations} destinations and {created_packages} packages.'
        ))
