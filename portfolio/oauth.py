"""Login com Google via OAuth 2.0 (authorization code flow).

Implementado com a biblioteca padrão (sem dependências extras):
``google_login`` redireciona ao consentimento do Google e ``google_callback``
troca o code por token, lê o perfil e cria/autentica o usuário local.

Requer ``GOOGLE_CLIENT_ID`` e ``GOOGLE_CLIENT_SECRET`` no ambiente e a URI
de callback cadastrada no Google Cloud Console (ver README).
"""

import json
import secrets
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.shortcuts import redirect
from django.urls import reverse

AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN_URL = 'https://oauth2.googleapis.com/token'
USERINFO_URL = 'https://www.googleapis.com/oauth2/v3/userinfo'


def google_login(request):
    """Inicia o fluxo: gera ``state`` anti-CSRF e redireciona ao Google."""
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        messages.error(request, 'Login com Google ainda não configurado neste ambiente.')
        return redirect('login')
    state = secrets.token_urlsafe(32)
    request.session['google_oauth_state'] = state
    params = {
        'client_id': settings.GOOGLE_CLIENT_ID,
        'redirect_uri': request.build_absolute_uri(reverse('google_callback')),
        'response_type': 'code',
        'scope': 'openid email profile',
        'state': state,
        'prompt': 'select_account',
    }
    return redirect(f'{AUTH_URL}?{urlencode(params)}')


def google_callback(request):
    """Conclui o fluxo: valida state, troca code por token e autentica."""
    state = request.session.pop('google_oauth_state', None)
    if not state or request.GET.get('state') != state:
        messages.error(request, 'Falha na validação do login com Google.')
        return redirect('login')
    code = request.GET.get('code')
    if not code:
        messages.error(request, 'Login com Google cancelado.')
        return redirect('login')
    payload = urlencode({
        'code': code,
        'client_id': settings.GOOGLE_CLIENT_ID,
        'client_secret': settings.GOOGLE_CLIENT_SECRET,
        'redirect_uri': request.build_absolute_uri(reverse('google_callback')),
        'grant_type': 'authorization_code',
    }).encode()
    try:
        with urlopen(Request(
            TOKEN_URL, data=payload,
            headers={'Content-Type': 'application/x-www-form-urlencoded'},
        ), timeout=15) as response:
            access_token = json.load(response)['access_token']
        with urlopen(Request(
            USERINFO_URL, headers={'Authorization': f'Bearer {access_token}'},
        ), timeout=15) as response:
            info = json.load(response)
    except Exception:
        messages.error(request, 'Não foi possível concluir o login com Google.')
        return redirect('login')
    email = info.get('email')
    if not email or not info.get('email_verified', False):
        messages.error(request, 'Conta Google sem e-mail verificado.')
        return redirect('login')
    # Username = e-mail verificado; contas Google nascem sem is_staff.
    user, _ = User.objects.get_or_create(
        username=email,
        defaults={
            'email': email,
            'first_name': info.get('given_name') or info.get('name', ''),
        },
    )
    login(request, user)
    return redirect('panel' if user.is_staff else 'home')
