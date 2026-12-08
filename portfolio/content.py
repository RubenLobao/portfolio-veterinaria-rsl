"""Conteúdo institucional estático do site (textos, valores e depoimentos).

Mantido separado das views para que edição de copy não toque em lógica.
Os serviços, por serem domínio do banco (choices do Booking), vivem em
``portfolio.models.Booking`` e não aqui.
"""

from urllib.parse import quote

# Contato oficial exibido na seção "Vamos conversar?" e usado no link wa.me.
WHATSAPP_NUMBER = '5585997286911'
WHATSAPP_MESSAGE = (
    'Olá, eu vim através do site, gostaria de saber mais informações '
    'acerca dos seus serviços.'
)
WHATSAPP_URL = f'https://wa.me/{WHATSAPP_NUMBER}?text={quote(WHATSAPP_MESSAGE)}'
WHATSAPP_DISPLAY = f'({WHATSAPP_NUMBER[2:4]}) {WHATSAPP_NUMBER[4:9]}-{WHATSAPP_NUMBER[9:]}'

# Cards da seção "Meus Valores"; `slug` define a classe CSS de cor/layout.
VALUES = [
    {'slug': 'compassion', 'label': 'Empatia',
     'text': 'Cada atendimento começa com escuta: entender a rotina do tutor e o temperamento do pet para cuidar sem medo e sem pressa.'},
    {'slug': 'excellence', 'label': 'Excelência',
     'text': 'Medicina veterinária baseada em evidências, com atualização constante e protocolos seguros.'},
    {'slug': 'trust', 'label': 'Confiança',
     'text': 'Comunicação clara e transparente em cada etapa do tratamento, para decisões compartilhadas com o tutor.'},
    {'slug': 'community', 'label': 'Comunidade',
     'text': 'Educação em saúde animal para tutores e apoio a projetos de proteção e adoção responsável.'},
]

# Depoimentos da seção "O que dizem os tutores"; `avatar` escolhe o gradiente CSS.
STORIES = [
    {'name': 'Mariana S.', 'avatar': 1,
     'text': 'A Dra. Rebeca atendeu minha égua em uma emergência com calma e precisão do início ao fim. Hoje a Aurora está recuperada e trotando como nunca.'},
    {'name': 'Rafael M.', 'avatar': 2,
     'text': 'Meu rebanho nelore era difícil de manejar. Com o atendimento no curral, tudo flui sem estresse. Um cuidado que respeita o tempo do animal.'},
    {'name': 'Juliana P.', 'avatar': 3,
     'text': 'Acompanha meus dois cavalos há anos. Explica cada exame com paciência e nunca indica nada desnecessário. Confiança total.'},
]
