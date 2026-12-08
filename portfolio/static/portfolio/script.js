/* Interações da landing: menu mobile, scroll-spy, reveal, modal de
   agendamento (com gate de login/cadastro) e envio AJAX do formulário. */

const header = document.querySelector('.site-header');
const navToggle = document.getElementById('nav-toggle');
const siteNav = document.getElementById('site-nav');
const modal = document.getElementById('book-modal');
const bookForm = document.getElementById('book-form');
const formView = document.getElementById('modal-form-view');
const successView = document.getElementById('modal-success-view');
const successMessage = document.getElementById('success-message');
const formError = document.getElementById('form-error');
const dateInput = bookForm.querySelector('input[name="date"]');
const toast = document.getElementById('toast');

document.getElementById('year').textContent = new Date().getFullYear();
// Não permite agendar em datas passadas pelo calendário nativo.
dateInput.min = new Date().toISOString().split('T')[0];

if (toast) {
  setTimeout(() => toast.classList.add('hide'), 5000);
  setTimeout(() => toast.remove(), 5600);
}

window.addEventListener('scroll', () => {
  header.classList.toggle('scrolled', window.scrollY > 10);
}, { passive: true });

/* Menu mobile */
navToggle.addEventListener('click', () => {
  const open = siteNav.classList.toggle('open');
  navToggle.setAttribute('aria-expanded', String(open));
});

siteNav.addEventListener('click', (event) => {
  if (event.target.matches('a')) {
    siteNav.classList.remove('open');
    navToggle.setAttribute('aria-expanded', 'false');
  }
});

/* Scroll-spy: destaca o link da seção visível */
const navLinks = Array.from(siteNav.querySelectorAll('a'));
const sections = navLinks
  .map((link) => document.querySelector(link.getAttribute('href')))
  .filter(Boolean);

const sectionObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      navLinks.forEach((link) => {
        link.classList.toggle('active', link.getAttribute('href') === '#' + entry.target.id);
      });
    }
  });
}, { rootMargin: '-40% 0px -55% 0px' });

sections.forEach((section) => sectionObserver.observe(section));

/* Animação de entrada dos blocos ao rolar */
const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.classList.add('visible');
      revealObserver.unobserve(entry.target);
    }
  });
}, { threshold: 0.15 });

document.querySelectorAll('.reveal').forEach((el) => revealObserver.observe(el));

/* Modal de agendamento */
let lastFocused = null;

function openModal() {
  lastFocused = document.activeElement;
  formView.hidden = false;
  successView.hidden = true;
  formError.hidden = true;
  modal.classList.add('open');
  modal.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';
  bookForm.querySelector('input[name="pet"]').focus();
}

function closeModal() {
  modal.classList.remove('open');
  modal.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';
  bookForm.reset();
  bookForm.querySelectorAll('.invalid').forEach((el) => el.classList.remove('invalid'));
  formError.hidden = true;
  if (lastFocused) lastFocused.focus();
}

// Gate definido pelo servidor no template: login -> cadastro -> modal.
const gateConfig = window.PORTFOLIO || { gate: 'ok' };
document.querySelectorAll('[data-book]').forEach((btn) => btn.addEventListener('click', () => {
  if (gateConfig.gate === 'login') {
    window.location.href = gateConfig.loginUrl + '?next=' + encodeURIComponent(window.location.pathname);
  } else if (gateConfig.gate === 'profile') {
    window.location.href = gateConfig.signupUrl;
  } else {
    openModal();
  }
}));
modal.querySelectorAll('[data-close]').forEach((el) => el.addEventListener('click', closeModal));

document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && modal.classList.contains('open')) closeModal();
});

/* Envio AJAX: o servidor responde JSON {ok, message|errors}. */
bookForm.addEventListener('submit', async (event) => {
  event.preventDefault();
  let valid = true;
  bookForm.querySelectorAll('[required]').forEach((field) => {
    const ok = field.value.trim() !== '';
    field.classList.toggle('invalid', !ok);
    if (!ok) valid = false;
  });
  if (!valid) {
    formError.textContent = 'Preencha o nome do pet e a data.';
    formError.hidden = false;
    return;
  }

  const submitBtn = bookForm.querySelector('button[type="submit"]');
  submitBtn.disabled = true;
  try {
    const response = await fetch(bookForm.action, {
      method: 'POST',
      body: new FormData(bookForm),
      headers: { 'X-Requested-With': 'XMLHttpRequest' },
    });
    const data = await response.json();
    if (data.ok) {
      successMessage.textContent = data.message;
      formView.hidden = true;
      successView.hidden = false;
    } else {
      Object.keys(data.errors || {}).forEach((name) => {
        const field = bookForm.querySelector('[name="' + name + '"]');
        if (field) field.classList.add('invalid');
      });
      const first = Object.values(data.errors || {})[0];
      formError.textContent = first ? first[0] : 'Algo deu errado. Tente novamente.';
      formError.hidden = false;
    }
  } catch (error) {
    formError.textContent = 'Erro de conexão. Tente novamente.';
    formError.hidden = false;
  } finally {
    submitBtn.disabled = false;
  }
});

bookForm.addEventListener('input', (event) => {
  event.target.classList.remove('invalid');
});
