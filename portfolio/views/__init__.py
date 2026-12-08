"""Views do app organizadas por área de responsabilidade.

- ``public``: landing page;
- ``booking``: endpoint de agendamento (AJAX + fallback sem JS);
- ``accounts``: cadastro/edição dos dados do cliente;
- ``panel``: painel restrito a staff (listar/editar/excluir/exportar).

O pacote reexporta tudo para que ``portfolio.urls`` continue importing
``from . import views`` sem conhecer a divisão interna.
"""

from .accounts import client_signup
from .booking import book
from .panel import panel, panel_delete, panel_edit, panel_export
from .public import home

__all__ = [
    'home',
    'book',
    'client_signup',
    'panel',
    'panel_edit',
    'panel_delete',
    'panel_export',
]
