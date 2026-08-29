from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Campaign(models.Model):
    """A digital marketing campaign record."""

    CHANNEL_CHOICES = [
        ('INSTAGRAM', 'Instagram'),
        ('FACEBOOK', 'Facebook'),
        ('GOOGLE_ADS', 'Google Ads'),
        ('TWITTER', 'Twitter'),
        ('LINKEDIN', 'LinkedIn'),
        ('EMAIL', 'Email Marketing'),
        ('SEO', 'SEO'),
        ('PPC', 'Pay-Per-Click / Ads'),
        ('CONTENT', 'Content Marketing'),
        ('INFLUENCER', 'Influencer Marketing'),
    ]

    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('ACTIVE', 'Active'),
        ('PAUSED', 'Paused'),
        ('COMPLETED', 'Completed'),
    ]

    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    channel = models.CharField(max_length=20, choices=CHANNEL_CHOICES, default='INSTAGRAM')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    target_audience = models.CharField(max_length=255, blank=True, help_text="e.g. Age 18-25, India")
    start_date = models.DateField()
    end_date = models.DateField()

    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='campaigns')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('campaign_detail', kwargs={'pk': self.pk})


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.sender} -> {self.recipient}: {self.body[:30]}'


class Post(models.Model):
    PLATFORM_CHOICES = [
        ('INSTAGRAM', 'Instagram'),
        ('FACEBOOK', 'Facebook'),
        ('TWITTER', 'Twitter'),
        ('LINKEDIN', 'LinkedIn'),
    ]
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SCHEDULED', 'Scheduled'),
        ('PUBLISHED', 'Published'),
    ]

    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='posts')
    caption = models.TextField()
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES, default='INSTAGRAM')
    scheduled_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='posts')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-scheduled_date']

    def __str__(self):
        return f'{self.get_platform_display()} post for {self.campaign.name}'