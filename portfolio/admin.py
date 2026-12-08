"""Registro dos models no admin nativo do Django (uso interno/dev)."""

from django.contrib import admin

from .forms import AdminBookingForm
from .models import Booking, Client


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    # AdminBookingForm (e não BookingForm) porque aqui o tutor é editável.
    form = AdminBookingForm
    list_display = ('pet', 'owner', 'service', 'date', 'time', 'created_at')
    list_filter = ('service', 'date')
    search_fields = ('pet', 'owner')


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'cpf', 'birth_date', 'user', 'created_at')
    search_fields = ('full_name', 'cpf', 'user__username')
    raw_id_fields = ('user',)
