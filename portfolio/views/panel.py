"""Painel administrativo do produto (restrito a ``is_staff``).

Permite listar, editar e excluir agendamentos e exportar CSV contendo
exclusivamente colunas da tabela de booking — nenhum dado de usuário,
CPF ou de outras tabelas sai neste arquivo.
"""

import csv

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import IntegrityError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from ..forms import SLOT_TAKEN_MESSAGE, AdminBookingForm
from ..models import Booking

# Colunas do CSV: apenas atributos do próprio Booking.
EXPORT_COLUMNS = ['data', 'hora', 'tutor', 'pet', 'servico', 'descricao', 'criado_em']


@staff_member_required(login_url='login')
def panel(request):
    """Lista agendamentos em ordem cronológica de atendimento."""
    return render(request, 'portfolio/panel.html', {
        'bookings': Booking.objects.order_by('date', 'time'),
    })


@staff_member_required(login_url='login')
def panel_edit(request, pk):
    """Edição manual de um agendamento (inclusive tutor e horário)."""
    booking = get_object_or_404(Booking, pk=pk)
    form = AdminBookingForm(request.POST or None, instance=booking)
    if request.method == 'POST' and form.is_valid():
        try:
            form.save()
        except IntegrityError:
            form.add_error('time', SLOT_TAKEN_MESSAGE)
        else:
            messages.success(request, 'Agendamento atualizado com sucesso.')
            return redirect('panel')
    return render(request, 'portfolio/panel_edit.html', {'form': form, 'booking': booking})


@staff_member_required(login_url='login')
def panel_delete(request, pk):
    """Exclusão via POST (nunca por GET, para evitar CSRF acidental)."""
    if request.method == 'POST':
        get_object_or_404(Booking, pk=pk).delete()
        messages.success(request, 'Agendamento excluído.')
    return redirect('panel')


@staff_member_required(login_url='login')
def panel_export(request):
    """Gera CSV apenas com dados de agendamento (ver ``EXPORT_COLUMNS``)."""
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="agendamentos.csv"'
    response.write('﻿')  # BOM UTF-8 para acentuação correta no Excel.
    writer = csv.writer(response)
    writer.writerow(EXPORT_COLUMNS)
    for booking in Booking.objects.order_by('date', 'time'):
        writer.writerow([
            booking.date.isoformat(),
            booking.time.strftime('%H:%M'),
            booking.owner,
            booking.pet,
            booking.service,
            booking.description,
            booking.created_at.isoformat(),
        ])
    return response
