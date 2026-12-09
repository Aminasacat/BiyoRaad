from django.contrib.auth.models import User
from django.db import models
from biyoraad.locations.models import Town


class Report(models.Model):
    TYPE_CHOICES = [
        ('water_shortage', 'Water Shortage'),
        ('broken_water_point', 'Broken Water Point'),
        ('other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('under_review', 'Under Review'),
        ('resolved', 'Resolved'),
        ('rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    report_type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    location = models.ForeignKey(
        Town,
        on_delete=models.PROTECT,
        related_name='reports',
    )
    water_source = models.ForeignKey(
        'water_sources.WaterSource',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reports',
    )
    submitted_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='water_reports',
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
    )
    date_submitted = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
