"""Endpoint de criação de agendamentos.

Aceita POST via fetch (AJAX, responde JSON) ou POST de formulário comum
(fallback sem JavaScript, responde redirect com flag na querystring).
"""

from django.db import IntegrityError
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse

from ..forms import SLOT_TAKEN_MESSAGE, BookingForm


def book(request):
    """Cria um agendamento para o cliente logado.

    Regras de acesso (aplicadas também no servidor, não só no front):
    anônimo -> 401/login; logado sem perfil de cliente -> 403/cadastro.
    O nome do tutor vem do perfil (``Client.full_name``), nunca do POST.
    """
    if request.method != 'POST':
        return redirect('home')

    ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

    if not request.user.is_authenticated:
        if ajax:
            return JsonResponse(
                {'ok': False, 'errors': {'__all__': ['Faça login para agendar.']}},
                status=401,
            )
        return redirect(reverse('login') + '?next=' + reverse('home'))

    client = getattr(request.user, 'client', None)
    if client is None:
        if ajax:
            return JsonResponse(
                {'ok': False, 'errors': {'__all__': ['Complete seu cadastro para agendar.']}},
                status=403,
            )
        return redirect('client_signup')

    form = BookingForm(request.POST)
    if form.is_valid():
        booking = form.save(commit=False)
        booking.owner = client.full_name
        try:
            booking.save()
        except IntegrityError:
            # Corrida entre dois requests no mesmo slot: a constraint
            # unique_booking_slot garante a unicidade no banco.
            if ajax:
                return JsonResponse(
                    {'ok': False, 'errors': {'time': [SLOT_TAKEN_MESSAGE]}}, status=400,
                )
            return redirect(reverse('home') + '?error=1')
        if ajax:
            return JsonResponse({
                'ok': True,
                'message': (
                    f'Obrigada, {booking.owner}! {booking.service} para {booking.pet} '
                    f'solicitado para {booking.date:%d/%m/%Y} às {booking.time:%H:%M}. '
                    'Entrarei em contato em breve para confirmar.'
                ),
            })
        return redirect(reverse('home') + '?booked=1')

    if ajax:
        return JsonResponse({'ok': False, 'errors': form.errors}, status=400)
    return redirect(reverse('home') + '?error=1')
