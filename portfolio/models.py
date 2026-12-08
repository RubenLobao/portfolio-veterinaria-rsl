"""Models do domínio: cliente da clínica e agendamentos de atendimento."""

from datetime import time

from django.conf import settings
from django.db import models

from .validators import validate_cpf

# Grade de horários atendidos: 09:00–17:30 de 30 em 30 min, mais 18:00.
BOOKING_SLOTS = [time(h, m) for h in range(9, 18) for m in (0, 30)] + [time(18, 0)]


class Client(models.Model):
    """Dados cadastrais do tutor, vinculados 1:1 ao usuário de autenticação.

    O CPF é guardado somente com dígitos (11 caracteres), validado por
    :func:`portfolio.validators.validate_cpf` e único no banco.
    """

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='client',
    )
    full_name = models.CharField(max_length=120)
    cpf = models.CharField(max_length=11, unique=True, validators=[validate_cpf])
    birth_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name


class Booking(models.Model):
    """Agendamento de um serviço em um slot (data + hora) único.

    ``owner`` é uma cópia desnormalizada do nome do tutor no momento do
    agendamento: mantém o histórico íntegro mesmo se o cliente editar o
    perfil depois, e permite exportar CSV sem juntar outras tabelas.
    """

    SERVICE_CHOICES = [
        ('Exames de Imagem', 'Exames de Imagem'),
        ('Atendimento Domiciliar', 'Atendimento Domiciliar'),
        ('Vacinação', 'Vacinação'),
        ('Consultoria', 'Consultoria'),
        ('Exames Laboratoriais', 'Exames Laboratoriais'),
        ('Inseminação', 'Inseminação'),
    ]

    # Metadados de apresentação de cada serviço (ícone SVG, destaque e copy).
    # Fonte única: a seção "Serviços Veterinários" e o select do modal são
    # gerados a partir de SERVICE_CHOICES + SERVICE_DETAILS.
    SERVICE_DETAILS = {
        'Exames de Imagem': {
            'icon': 'icon-imaging', 'featured': False,
            'text': 'Ultrassonografia e radiologia com laudos precisos para acompanhar gestações, órgãos e estruturas internas.',
            'keywords': 'exames imagem ultrassom ultrassonografia raio x radiologia gestação',
        },
        'Atendimento Domiciliar': {
            'icon': 'icon-boarding', 'featured': True,
            'text': 'Atendo no conforto da sua casa ou na propriedade, reduzindo o estresse e facilitando o manejo de grupos e rebanhos.',
            'keywords': 'atendimento domiciliar casa visita conforto campo curral fazenda propriedade',
        },
        'Vacinação': {
            'icon': 'icon-vaccine', 'featured': False,
            'text': 'Protocolos vacinais atualizados e personalizados para proteger cada animal em todas as fases da vida.',
            'keywords': 'vacinação vacina imunização proteção',
        },
        'Consultoria': {
            'icon': 'icon-consult', 'featured': False,
            'text': 'Orientação técnica para propriedades e criatórios: manejo sanitário, calendário de vacinação e planejamento reprodutivo.',
            'keywords': 'consultoria manejo sanitário planejamento criatório propriedade rebanho',
        },
        'Exames Laboratoriais': {
            'icon': 'icon-lab', 'featured': False,
            'text': 'Coleta e interpretação de exames para diagnósticos rápidos e tratamentos assertivos.',
            'keywords': 'exames laboratoriais sangue coleta diagnóstico',
        },
        'Inseminação': {
            'icon': 'icon-repro', 'featured': False,
            'text': 'Inseminação artificial e acompanhamento reprodutivo com protocolos sincronizados e índices de prenhez monitorados.',
            'keywords': 'inseminação artificial reprodução prenhez protocolo sincronização',
        },
    }

    owner = models.CharField(max_length=120)
    pet = models.CharField(max_length=120)
    service = models.CharField(max_length=40, choices=SERVICE_CHOICES)
    date = models.DateField()
    time = models.TimeField(default=time(9, 0))
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            # Um único agendamento por horário em cada dia, garantido no banco.
            models.UniqueConstraint(fields=['date', 'time'], name='unique_booking_slot'),
        ]

    def __str__(self):
        return f'{self.pet} - {self.service} ({self.date})'

    @classmethod
    def service_catalog(cls):
        """Catálogo ordenado conforme SERVICE_CHOICES para renderizar a landing."""
        return [
            {'title': label, **cls.SERVICE_DETAILS[value]}
            for value, label in cls.SERVICE_CHOICES
        ]
