from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .models import Booking, Client
from .validators import validate_cpf


def make_client(username='cliente', email='cliente@example.com', cpf='52998224725'):
    user = User.objects.create_user(username, email, 'senha-forte-123')
    return Client.objects.create(
        user=user, full_name='Maria Souza', cpf=cpf, birth_date='1990-01-01',
    )


class HomeTests(TestCase):
    def test_home_renders_landing(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'portfolio/index.html')
        self.assertContains(response, 'Rebeca Lobão')
        self.assertContains(response, 'Serviços Veterinários')
        self.assertContains(response, 'Meus Valores')

    def test_contact_whatsapp_link(self):
        from .content import WHATSAPP_DISPLAY, WHATSAPP_URL
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'id="contact"')
        self.assertContains(response, WHATSAPP_URL)
        self.assertContains(response, WHATSAPP_DISPLAY)

    def test_brand_links_to_home(self):
        response = self.client.get(reverse('home'))
        self.assertContains(response, '<a class="brand" href="/">')
        self.assertContains(response, '<a class="brand brand-light" href="/">')

    def test_services_match_booking_choices(self):
        response = self.client.get(reverse('home'))
        for value, label in Booking.SERVICE_CHOICES:
            self.assertContains(response, label)
        self.assertEqual(
            [s['title'] for s in response.context['services']],
            [label for _, label in Booking.SERVICE_CHOICES],
        )

    def test_booking_gate_for_anonymous(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.context['booking_gate'], 'login')
        self.assertNotContains(response, 'id="service-search"')

    def test_booking_gate_for_user_without_profile(self):
        User.objects.create_user('semperfil', 'sem@example.com', 'senha-forte-123')
        self.client.force_login(User.objects.get(username='semperfil'))
        response = self.client.get(reverse('home'))
        self.assertEqual(response.context['booking_gate'], 'profile')


class BookTests(TestCase):
    def setUp(self):
        self.client_profile = make_client()
        self.client.force_login(self.client_profile.user)

    valid = {
        'pet': 'Rex', 'service': 'Atendimento Domiciliar',
        'date': '2026-12-10', 'time': '09:00',
    }

    def test_ajax_booking_creates_record_with_profile_name(self):
        response = self.client.post(
            reverse('book'), self.valid, HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['ok'])
        self.assertEqual(Booking.objects.count(), 1)
        booking = Booking.objects.first()
        self.assertEqual(booking.owner, 'Maria Souza')
        self.assertEqual(booking.pet, 'Rex')
        self.assertEqual(booking.time.strftime('%H:%M'), '09:00')

    def test_anonymous_booking_rejected(self):
        self.client.logout()
        response = self.client.post(
            reverse('book'), self.valid, HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(Booking.objects.count(), 0)

    def test_booking_without_profile_rejected(self):
        user = User.objects.create_user('semperfil', 'sem@example.com', 'senha-forte-123')
        self.client.force_login(user)
        response = self.client.post(
            reverse('book'), self.valid, HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Booking.objects.count(), 0)

    def test_description_optional_and_saved(self):
        response = self.client.post(
            reverse('book'), {**self.valid, 'description': 'Égua prenhe, check-up.'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertTrue(response.json()['ok'])
        self.assertEqual(Booking.objects.first().description, 'Égua prenhe, check-up.')

    def test_time_out_of_range_rejected(self):
        response = self.client.post(
            reverse('book'), {**self.valid, 'time': '08:00'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)

    def test_duplicate_slot_rejected(self):
        Booking.objects.create(
            owner='Outro', pet='Bolt', service='Vacinação',
            date='2026-12-10', time='09:00',
        )
        response = self.client.post(
            reverse('book'), self.valid, HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('time', response.json()['errors'])

    def test_duplicate_slot_rejected_at_database_level(self):
        from django.db import IntegrityError, transaction
        Booking.objects.create(
            owner='Outro', pet='Bolt', service='Vacinação',
            date='2026-12-10', time='09:00',
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Booking.objects.create(
                    owner='Mais um', pet='Thor', service='Cirurgias',
                    date='2026-12-10', time='09:00',
                )

    def test_ajax_invalid_booking_returns_errors(self):
        response = self.client.post(
            reverse('book'), {'pet': '', 'service': 'Nope', 'date': '', 'time': ''},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()['ok'])
        self.assertEqual(Booking.objects.count(), 0)

    def test_non_ajax_booking_redirects_with_flag(self):
        response = self.client.post(reverse('book'), self.valid)
        self.assertRedirects(response, reverse('home') + '?booked=1', fetch_redirect_response=False)
        self.assertEqual(Booking.objects.count(), 1)

    def test_get_book_redirects_home(self):
        response = self.client.get(reverse('book'))
        self.assertRedirects(response, reverse('home'), fetch_redirect_response=False)


class ValidatorTests(TestCase):
    def test_valid_cpf_accepted(self):
        self.assertEqual(validate_cpf('529.982.247-25'), '52998224725')

    def test_bad_check_digits_rejected(self):
        with self.assertRaises(ValidationError):
            validate_cpf('529.982.247-24')

    def test_repeated_sequence_rejected(self):
        with self.assertRaises(ValidationError):
            validate_cpf('111.111.111-11')

    def test_wrong_length_rejected(self):
        with self.assertRaises(ValidationError):
            validate_cpf('123456')


class SignupTests(TestCase):
    payload = {
        'email': 'nova@example.com',
        'password1': 'senha-forte-123',
        'password2': 'senha-forte-123',
        'full_name': 'Ana Pereira Lima',
        'cpf': '529.982.247-25',
        'birth_date': '1992-05-10',
    }

    def test_signup_creates_user_and_client(self):
        response = self.client.post(reverse('client_signup'), self.payload)
        self.assertRedirects(response, reverse('home'))
        user = User.objects.get(username='nova@example.com')
        self.assertEqual(user.client.full_name, 'Ana Pereira Lima')
        self.assertEqual(user.client.cpf, '52998224725')

    def test_invalid_cpf_blocks_signup(self):
        response = self.client.post(reverse('client_signup'), {**self.payload, 'cpf': '123.456.789-00'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='nova@example.com').exists())

    def test_repeated_cpf_blocks_signup(self):
        response = self.client.post(reverse('client_signup'), {**self.payload, 'cpf': '111.111.111-11'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='nova@example.com').exists())

    def test_duplicate_cpf_blocks_signup(self):
        make_client()
        response = self.client.post(reverse('client_signup'), self.payload)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='nova@example.com').exists())

    def test_future_birth_date_rejected(self):
        response = self.client.post(reverse('client_signup'), {**self.payload, 'birth_date': '2030-01-01'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='nova@example.com').exists())

    def test_single_word_name_rejected(self):
        response = self.client.post(reverse('client_signup'), {**self.payload, 'full_name': 'Ana'})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='nova@example.com').exists())

    def test_logged_user_completes_profile(self):
        user = User.objects.create_user('googleuser', 'g@example.com', 'senha-forte-123')
        self.client.force_login(user)
        response = self.client.post(reverse('client_signup'), {
            'full_name': 'Ana Pereira Lima', 'cpf': '529.982.247-25', 'birth_date': '1992-05-10',
        })
        self.assertRedirects(response, reverse('home'))
        self.assertEqual(user.client.cpf, '52998224725')


class AuthTests(TestCase):
    def test_login_page_has_google_option(self):
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Entrar com Google')
        self.assertContains(response, reverse('google_login'))

    def test_login_page_has_no_login_button_in_banner(self):
        response = self.client.get(reverse('login'))
        self.assertNotContains(response, 'btn-login')

    def test_signup_page_has_no_login_button_in_banner(self):
        response = self.client.get(reverse('client_signup'))
        self.assertNotContains(response, 'btn-login')

    def test_google_login_unconfigured_redirects(self):
        response = self.client.get(reverse('google_login'))
        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)

    def test_login_and_logout_flow(self):
        User.objects.create_user('admin', 'admin@example.com', 'senha-forte-123')
        response = self.client.post(reverse('login'), {'username': 'admin', 'password': 'senha-forte-123'})
        self.assertRedirects(response, reverse('home'), fetch_redirect_response=False)
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'), fetch_redirect_response=False)


class PanelTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user('admin', 'admin@example.com', 'senha-forte-123', is_staff=True)
        self.client_user = User.objects.create_user('cliente', 'cliente@example.com', 'senha-forte-123')
        self.booking = Booking.objects.create(
            owner='Maria Souza', pet='Rex', service='Vacinação',
            date='2026-12-10', time='09:00', description='Primeira dose.',
        )

    def test_panel_requires_staff(self):
        response = self.client.get(reverse('panel'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)
        self.client.force_login(self.client_user)
        response = self.client.get(reverse('panel'))
        self.assertEqual(response.status_code, 302)

    def test_panel_lists_bookings(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('panel'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Maria Souza')
        self.assertContains(response, 'Primeira dose.')

    def test_panel_edit_updates_booking(self):
        self.client.force_login(self.staff)
        response = self.client.post(reverse('panel_edit', args=[self.booking.pk]), {
            'owner': 'Maria Souza', 'pet': 'Rex', 'service': 'Consultoria',
            'date': '2026-12-11', 'time': '10:30', 'description': 'Remarcado.',
        })
        self.assertRedirects(response, reverse('panel'))
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.service, 'Consultoria')
        self.assertEqual(self.booking.time.strftime('%H:%M'), '10:30')

    def test_panel_delete(self):
        self.client.force_login(self.staff)
        response = self.client.post(reverse('panel_delete', args=[self.booking.pk]))
        self.assertRedirects(response, reverse('panel'))
        self.assertEqual(Booking.objects.count(), 0)

    def test_export_contains_only_booking_data(self):
        self.client.force_login(self.staff)
        response = self.client.get(reverse('panel_export'))
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response['Content-Type'])
        self.assertIn('agendamentos.csv', response['Content-Disposition'])
        content = response.content.decode('utf-8-sig')
        self.assertIn('data,hora,tutor,pet,servico,descricao,criado_em', content)
        self.assertIn('Maria Souza', content)
        self.assertNotIn('password', content)
        self.assertNotIn('senha-forte-123', content)
        self.assertNotIn('52998224725', content)
