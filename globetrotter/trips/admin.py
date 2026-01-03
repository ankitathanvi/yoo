from django.contrib import admin
from .models import Trip, Stop, Activity

# Register your models here.

@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'start_date', 'end_date', 'created_at')
    list_filter = ('start_date', 'end_date', 'user')
    search_fields = ('name', 'description', 'user__username')
    readonly_fields = ('public_id', 'created_at')

@admin.register(Stop)
class StopAdmin(admin.ModelAdmin):
    list_display = ('city', 'country', 'trip', 'arrival_date', 'departure_date', 'order')
    list_filter = ('country', 'trip__user')
    search_fields = ('city', 'country', 'trip__name')

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ('name', 'stop', 'category', 'cost', 'time')
    list_filter = ('category', 'stop__trip__user')
    search_fields = ('name', 'description', 'stop__city')
