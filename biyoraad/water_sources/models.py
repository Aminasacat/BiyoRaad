from django.db import models
from biyoraad.locations.models import District, Region, Town


class WaterSource(models.Model):
    TYPE_CHOICES = [
        ('well', 'Well'),
        ('borehole', 'Borehole'),
        ('spring', 'Spring'),
    ]
    AVAILABILITY_CHOICES = [
        ('available', 'Available'),
        ('low', 'Low'),
        ('empty', 'Empty'),
        ('under_maintenance', 'Under Maintenance'),
    ]

    name = models.CharField(max_length=200)
    source_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT,
        related_name='water_sources',
    )
    district = models.ForeignKey(
        District,
        on_delete=models.PROTECT,
        related_name='water_sources',
    )
    town = models.ForeignKey(
        Town,
        on_delete=models.PROTECT,
        related_name='water_sources',
    )
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    availability_status = models.CharField(
        max_length=20,
        choices=AVAILABILITY_CHOICES,
        default='available',
    )
    description = models.TextField(blank=True)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
