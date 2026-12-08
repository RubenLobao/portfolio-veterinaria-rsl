# Portfólio Veterinária — Rebeca Lobão

Site/portfólio da médica veterinária **Rebeca Lobão**, com agendamento de
atendimentos online, cadastro de clientes com validação de CPF, login local
e com Google, e painel administrativo para gestão e exportação dos
agendamentos.

Construído em **Django 6.1** no back-end e **HTML/CSS/JavaScript puros** no
front-end (sem frameworks JS). Layout original inspirado em landing pages
de pet care, adaptado para a identidade e os serviços da profissional.

---

## Funcionalidades

- **Landing page** com hero, catálogo de serviços, valores, depoimentos e
  seção de contato com link direto para o WhatsApp (mensagem pré-preenchida).
- **Catálogo de serviços como fonte única no banco**: os cards da landing e
  o select do agendamento são gerados a partir de `Booking.SERVICE_CHOICES`
  (+ `SERVICE_DETAILS` para ícones/textos). Alterar um choice altera o site.
- **Agendamento com dia e hora**: grade de slots de 30 em 30 minutos entre
  **09:00 e 18:00**; descrição opcional do caso/serviço.
- **Um agendamento por horário/dia**: validação no formulário *e* constraint
  `UNIQUE(date, time)` no banco (protege contra corridas entre requests).
- **Login obrigatório para agendar**, aplicado no servidor (401/403) e no
  front (gate que redireciona para login ou cadastro).
- **Cadastro de cliente**: nome completo (nome + sobrenome), **CPF validado**
  (11 dígitos, dígitos verificadores, rejeição de sequências repetidas,
  unicidade no banco) e data de nascimento (não futura).
- **Login com Google** (OAuth 2.0 authorization code flow, sem dependências
  extras) e login local (e-mail + senha). Contas Google completam o perfil
  de cliente na mesma tela de cadastro.
- **Painel staff** (`/painel/`): listar, editar e excluir agendamentos;
  **exportar CSV contendo apenas dados da tabela de agendamento** (nenhum
  dado de usuário, CPF ou de outras tabelas é exportado).
- **Admin nativo do Django** (`/admin/`) para gestão interna de bookings e
  clientes.
- Acessibilidade e UX: menu mobile, scroll-spy, animações de entrada com
  `prefers-reduced-motion`, hover elegante nos cards, modal com foco e ESC.

## Stack

| Camada     | Tecnologia                          |
| ---------- | ----------------------------------- |
| Back-end   | Python 3.14 / Django 6.1.4           |
| Banco      | SQLite (dev) — trocável via settings |
| Front-end  | HTML5, CSS3 e JavaScript vanilla     |
| Fontes     | Playfair Display + Jost (Google Fonts) |
| OAuth      | Google OAuth 2.0 (stdlib `urllib`)   |

## Estrutura do projeto

```
.
├── core/                  # Projeto Django (settings, urls, wsgi/asgi)
│   ├── settings.py        # Config por variáveis de ambiente + defaults dev
│   └── urls.py            # Admin nativo + include do app
├── portfolio/             # App do site (domínio veterinária)
│   ├── models.py          # Client, Booking, BOOKING_SLOTS, catálogo de serviços
│   ├── forms.py           # BookingForm, AdminBookingForm, ClientForm, AccountForm
│   ├── validators.py      # Validação de CPF (dígitos verificadores)
│   ├── content.py         # Copy institucional: WhatsApp, valores, depoimentos
│   ├── oauth.py           # Fluxo OAuth Google (login + callback)
│   ├── views/             # Views por área: public, booking, accounts, panel
│   ├── admin.py           # Registro de Booking e Client no admin
│   ├── urls.py            # Rotas do app (site, auth, painel)
│   ├── tests.py           # 37 testes (models, forms, views, auth, painel, CSV)
│   ├── migrations/        # Migrações versionadas
│   ├── templates/portfolio/
│   │   ├── base.html      # Layout das páginas internas (login/cadastro/painel)
│   │   ├── index.html     # Landing page
│   │   ├── _auth.html     # Bloco de autenticação do banner
│   │   ├── login.html     # Tela de login (local + Google)
│   │   ├── signup.html    # Cadastro/edição de dados do cliente
│   │   ├── panel.html     # Painel staff: tabela + export CSV
│   │   └── panel_edit.html# Edição manual de agendamento
│   └── static/portfolio/
│       ├── styles.css     # Folha de estilos única, organizada por seções
│       ├── script.js      # Interações da landing e envio AJAX do modal
│       └── img/           # Fotos do hero (nelore e cavalo)
├── manage.py
├── requirements.txt
└── README.md
```

Convenções seguidas: templates e statics namespaced por app
(`portfolio/templates/portfolio/…`), views separadas por responsabilidade,
conteúdo institucional isolado de lógica (`content.py`), validações de
domínio em `validators.py`, settings sensíveis via ambiente, docstrings e
comentários nos pontos não óbvios.

## Rodando localmente

```bash
git clone git@github.com:RubenLobao/portfolio-veterinaria-rsl.git
cd portfolio-veterinaria-rsl

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser   # conta staff para o painel/admin
python manage.py runserver 8000
```

Acesse `http://localhost:8000`. O banco SQLite (`db.sqlite3`) **não é
versionado**; cada ambiente cria o seu via `migrate`.

### Variáveis de ambiente

| Variável               | Default (dev)              | Uso                                  |
| ---------------------- | -------------------------- | ------------------------------------ |
| `DJANGO_SECRET_KEY`    | chave insecure de dev      | Obrigatória em produção              |
| `DJANGO_DEBUG`         | `1`                        | `0` em produção                      |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1`      | Domínios separados por vírgula       |
| `GOOGLE_CLIENT_ID`     | vazio                      | OAuth Google (botão desativado sem ela) |
| `GOOGLE_CLIENT_SECRET` | vazio                      | OAuth Google                         |

### Habilitando o login com Google

1. No [Google Cloud Console](https://console.cloud.google.com/), crie um
   projeto e configure a **tela de consentimento OAuth** (External; nome do
   app e e-mail de suporte). Scopes usados: `openid email profile`.
   Enquanto estiver em "Testing", cadastre os e-mails como usuários de
   teste; publique para liberar qualquer conta.
2. Em **Credenciais → Criar credencial → ID do cliente OAuth → Aplicativo
   Web**, adicione as **URIs de redirecionamento autorizadas**:
   - dev: `http://localhost:8000/entrar/google/callback/`
   - produção: `https://SEU-DOMINIO/entrar/google/callback/`
   (a porta/host devem bater exatamente com o servidor em uso).
3. Exporte as credenciais antes de subir o servidor:

   ```bash
   export GOOGLE_CLIENT_ID="xxxx.apps.googleusercontent.com"
   export GOOGLE_CLIENT_SECRET="xxxx"
   python manage.py runserver 8000
   ```

Sem as variáveis, o botão "Entrar com Google" informa que o login não está
configurado naquele ambiente (o restante do site funciona normalmente).

## Fluxos principais

### Agendar (cliente)

1. Clique em **Agendar Consulta** → se deslogado, vai para `/entrar/`;
   se logado sem perfil, vai para `/cadastro/`.
2. Com conta + perfil, o modal abre identificado ("Agendando como …").
3. Escolha pet, serviço, data, hora (09:00–18:00) e descrição opcional.
4. O servidor valida slot livre, intervalo e CSRF; o nome do tutor vem do
   perfil, nunca do formulário.

### Cadastrar / editar dados (cliente)

`/cadastro/` cria conta (visitante) ou completa/edita o perfil (logado,
inclusive via Google). CPF aceita máscara (`000.000.000-00`) e é normalizado
para 11 dígitos antes de validar e gravar.

### Gerir (staff)

`/painel/` lista os agendamentos em ordem cronológica, permite **editar**
(inclusive tutor/horário), **excluir** e **exportar CSV** com as colunas:
`data, hora, tutor, pet, servico, descricao, criado_em` — apenas dados de
agendamento. Acesso restrito a `is_staff` (promova usuários pelo admin ou
por shell).

## Testes

```bash
python manage.py test portfolio
```

37 testes cobrindo: render da landing e gates de agendamento, unicidade de
slot (form + banco), validação de CPF/nascimento/nome, cadastro local e
complemento de perfil, login/logout, proteção do painel, edição/exclusão e
conteúdo do CSV (garante que não vaza dados de outras tabelas).

## Produção (checklist)

- `DJANGO_DEBUG=0`, `DJANGO_SECRET_KEY` forte e `DJANGO_ALLOWED_HOSTS` com o
  domínio real; sirva via WSGI (`core.wsgi`) atrás de HTTPS.
- `python manage.py collectstatic` e sirva `staticfiles/` pelo servidor web.
- Cadastre a URI de callback HTTPS no Google Cloud Console.
- Troque o SQLite por PostgreSQL/MySQL se o volume exigir (apenas
  `DATABASES` no settings).
- Crie o superuser no ambiente de produção; não reutilize credenciais de dev.

## Notas

- As fotos do hero são assets fornecidos pela profissional; substitua em
  `portfolio/static/portfolio/img/` mantendo os nomes `nelore.jpg` e
  `cavalo.jpg` (ou ajuste o template).
- O símbolo de ferradura e os ícones SVG vivem inline nos templates
  (`<symbol>`), sem dependência de bibliotecas de ícones.
