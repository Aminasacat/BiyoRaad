"""Load the real location structure of the Maroodi Jeex region.

    python manage.py seed_locations

Region:    Maroodi Jeex
Districts: 19 (Hargeisa, Gabiley, Baligubadle, ...)
Towns:     Hargeisa has its 9 neighbourhoods; every other district gets one
           town with the same name so sources and reports can be attached.
Safe to run more than once (nothing is duplicated).
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from biyoraad.locations.models import District, Region, Town

REGION = 'Maroodi Jeex'

DISTRICTS = [
    'Hargeisa', 'Gabiley', 'Baligubadle', 'Salaxley', 'Farawayne',
    'Sabawanaag', 'Cadaadley', 'Daarasalaam', 'Allaybaday', 'Bali-Mataan',
    'Laas Geel', 'Wajaale', 'Agabar', 'Geed-Balaadh', 'Arabsiyo',
    'Dacar-buduq', 'Gumburaha', 'Saylab-barri', 'Bali-cabane',
]

HARGEISA_TOWNS = [
    '26 June', '31 May', 'Ahmed Dhagax', 'Ibraahin Koodbuur',
    'Mohamed Mooge', 'Mohamoud Haybe', 'Gacan Libaax', 'Macalin Haaruun',
    'Gacmo Dheere',
]


def load_locations():
    """Create the region, districts and towns. Returns the Region."""
    region, _ = Region.objects.get_or_create(name=REGION)
    for district_name in DISTRICTS:
        district, _ = District.objects.get_or_create(
            name=district_name, region=region)
        towns = HARGEISA_TOWNS if district_name == 'Hargeisa' else [district_name]
        for town_name in towns:
            Town.objects.get_or_create(name=town_name, district=district)
    return region


class Command(BaseCommand):
    help = 'Load Maroodi Jeex region with its 19 districts and Hargeisa neighbourhoods.'

    @transaction.atomic
    def handle(self, *args, **options):
        region = load_locations()
        self.stdout.write(self.style.SUCCESS(
            f'{region.name}: {region.districts.count()} districts, '
            f'{Town.objects.filter(district__region=region).count()} towns ready.'))
