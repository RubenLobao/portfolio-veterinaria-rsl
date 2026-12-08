from django.apps import AppConfig


class PortfolioConfig(AppConfig):
    """App do portfólio/site da médica veterinária Rebeca Lobão."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'portfolio'
    verbose_name = 'Portfólio Veterinária'
