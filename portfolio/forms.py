"""Formulários do app: agendamento (público e staff), cliente e conta."""

from datetime import date

from django import forms
from django.contrib.auth.models import User

from .models import BOOKING_SLOTS, Booking, Client
from .validators import normalize_cpf, validate_cpf

SLOT_TAKEN_MESSAGE = 'Este horário já está reservado nesta data. Escolha outro.'


class SlotValidationMixin:
    """Regras de horário compartilhadas pelos forms público e do painel."""

    def clean_time(self):
        slot = self.cleaned_data['time']
        if slot not in BOOKING_SLOTS:
            raise forms.ValidationError('Horário fora do intervalo de 09h às 18h.')
        return slot

    def clean(self):
        cleaned = super().clean()
        date_value, slot = cleaned.get('date'), cleaned.get('time')
        if date_value and slot:
            conflicts = Booking.objects.filter(date=date_value, time=slot)
            if self.instance.pk:
                conflicts = conflicts.exclude(pk=self.instance.pk)
            if conflicts.exists():
                self.add_error('time', SLOT_TAKEN_MESSAGE)
        return cleaned


class BookingForm(SlotValidationMixin, forms.ModelForm):
    """Agendamento feito pelo cliente logado.

    O tutor não é um campo: a view preenche ``owner`` a partir do perfil
    (``Client.full_name``), evitando impersonação via POST.
    """

    class Meta:
        model = Booking
        fields = ['pet', 'service', 'date', 'time', 'description']
        labels = {
            'pet': 'Nome do pet',
            'service': 'Serviço',
            'date': 'Data',
            'time': 'Hora',
            'description': 'Descrição (opcional)',
        }
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'time': forms.Select(),
            'description': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Detalhes do caso ou do serviço solicitado',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service'].choices = Booking.SERVICE_CHOICES
        self.fields['date'].input_formats = ['%Y-%m-%d']
        self.fields['time'].input_formats = ['%H:%M']
        self.fields['time'].widget.choices = [
            (slot.strftime('%H:%M'), slot.strftime('%H:%M')) for slot in BOOKING_SLOTS
        ]
        self.fields['description'].required = False


class AdminBookingForm(BookingForm):
    """Versão do painel/admin: permite corrigir também o nome do tutor."""

    class Meta(BookingForm.Meta):
        fields = ['owner', 'pet', 'service', 'date', 'time', 'description']
        labels = dict(BookingForm.Meta.labels, owner='Nome do tutor')


class ClientForm(forms.ModelForm):
    """Dados cadastrais do tutor, com validação forte de CPF e nascimento."""

    cpf = forms.CharField(
        max_length=14,
        label='CPF',
        widget=forms.TextInput(attrs={'placeholder': '000.000.000-00'}),
    )

    class Meta:
        model = Client
        fields = ['full_name', 'cpf', 'birth_date']
        labels = {
            'full_name': 'Nome completo',
            'birth_date': 'Data de nascimento',
        }
        widgets = {
            'birth_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['birth_date'].input_formats = ['%Y-%m-%d']

    def clean_full_name(self):
        name = self.cleaned_data['full_name'].strip()
        if len(name.split()) < 2:
            raise forms.ValidationError('Informe nome e sobrenome.')
        return name

    def clean_cpf(self):
        digits = normalize_cpf(self.cleaned_data['cpf'])
        validate_cpf(digits)
        return digits

    def clean_birth_date(self):
        birth = self.cleaned_data['birth_date']
        if birth >= date.today():
            raise forms.ValidationError('A data de nascimento deve estar no passado.')
        if birth.year < 1900:
            raise forms.ValidationError('Data de nascimento inválida.')
        return birth


class AccountForm(forms.Form):
    """Criação de conta local (e-mail como username) para visitantes."""

    email = forms.EmailField(label='E-mail')
    password1 = forms.CharField(label='Senha', min_length=8, widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirmar senha', widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password1') and cleaned.get('password2'):
            if cleaned['password1'] != cleaned['password2']:
                self.add_error('password2', 'As senhas não conferem.')
        email = cleaned.get('email')
        if email and User.objects.filter(username=email).exists():
            self.add_error('email', 'Já existe uma conta com este e-mail.')
        return cleaned
