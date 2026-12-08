"""Landing page pública."""

from django.shortcuts import render

from ..content import STORIES, VALUES, WHATSAPP_DISPLAY, WHATSAPP_URL
from ..forms import BookingForm
from ..models import Booking


def home(request):
    """Renderiza a landing com o catálogo de serviços vindo do model.

    ``booking_gate`` informa ao JavaScript o que fazer ao clicar em
    "Agendar Consulta": pedir login, pedir cadastro ou abrir o modal.
    """
    if not request.user.is_authenticated:
        gate = 'login'
    elif not hasattr(request.user, 'client'):
        gate = 'profile'
    else:
        gate = 'ok'
    return render(request, 'portfolio/index.html', {
        'services': Booking.service_catalog(),
        'values': VALUES,
        'stories': STORIES,
        'form': BookingForm(),
        'whatsapp_url': WHATSAPP_URL,
        'whatsapp_display': WHATSAPP_DISPLAY,
        'booking_gate': gate,
    })
