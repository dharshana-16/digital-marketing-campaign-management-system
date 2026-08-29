from django.contrib import admin
from .models import Campaign


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display = ('name', 'channel', 'status', 'budget', 'start_date', 'end_date', 'created_by')
    list_filter = ('channel', 'status')
    search_fields = ('name', 'description')
