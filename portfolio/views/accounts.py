"""Cadastro e edição dos dados do cliente (nome completo, CPF, nascimento).

Atende dois públicos na mesma tela:
- visitante: cria conta (e-mail + senha) e o perfil de cliente;
- usuário logado (inclusive via Google): apenas completa/edita o perfil.
"""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.shortcuts import redirect, render

from ..forms import AccountForm, ClientForm


def client_signup(request):
    profile = getattr(request.user, 'client', None) if request.user.is_authenticated else None
    if request.method == 'POST':
        client_form = ClientForm(request.POST, instance=profile)
        account_form = None if request.user.is_authenticated else AccountForm(request.POST)
        if client_form.is_valid() and (account_form is None or account_form.is_valid()):
            if account_form is not None:
                user = User.objects.create_user(
                    username=account_form.cleaned_data['email'],
                    email=account_form.cleaned_data['email'],
                    password=account_form.cleaned_data['password1'],
                )
                login(request, user)
            else:
                user = request.user
            client = client_form.save(commit=False)
            client.user = user
            client.save()
            messages.success(request, 'Cadastro concluído com sucesso.')
            return redirect('home')
    else:
        client_form = ClientForm(instance=profile)
        account_form = None if request.user.is_authenticated else AccountForm()
    return render(request, 'portfolio/signup.html', {
        'client_form': client_form,
        'account_form': account_form,
        'profile': profile,
    })
