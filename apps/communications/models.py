from django.conf import settings
from django.db import models

from apps.classes.models import Class
from apps.tenants.models import Tenant


class Announcement(models.Model):
    """School announcements and notices."""

    AUDIENCE_CHOICES = [
        ('all_users', 'All Users'),
        ('students', 'Students'),
        ('teachers', 'Teachers'),
        ('parents', 'Parents'),
        ('class', 'Specific Class'),
    ]

    CHANNEL_CHOICES = [
        ('in_app', 'In App'),
        ('sms', 'SMS'),
        ('email', 'Email'),
    ]

    school = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='announcements')
    title = models.CharField(max_length=150)
    message = models.TextField()
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default='all_users')
    class_assigned = models.ForeignKey(
        Class,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='announcements',
    )
    delivery_channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES, default='in_app')
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_announcements',
    )
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'announcements'
        ordering = ['-created_at']

    def __str__(self):
        return self.title
