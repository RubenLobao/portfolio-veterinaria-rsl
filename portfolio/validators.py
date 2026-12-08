"""Validações de domínio reutilizáveis (CPF brasileiro)."""

import re

from django.core.exceptions import ValidationError


def normalize_cpf(value):
    """Remove máscara/pontuação, mantendo apenas dígitos."""
    return re.sub(r'\D', '', value or '')


def validate_cpf(value):
    """Valida tamanho, sequências repetidas e os dois dígitos verificadores.

    Aceita CPF com ou sem máscara; retorna apenas os 11 dígitos.
    Levanta ``ValidationError`` para qualquer entrada inválida, impedindo
    que sequências arbitrárias de números cheguem ao banco.
    """
    digits = normalize_cpf(value)
    if len(digits) != 11:
        raise ValidationError('CPF deve conter 11 dígitos.')
    if digits == digits[0] * 11:
        raise ValidationError('CPF com sequência de dígitos repetidos não é válido.')
    # DV1 usa os 9 primeiros dígitos com pesos 10..2; DV2 usa 10 com pesos 11..2.
    for size, weights in ((9, range(10, 1, -1)), (10, range(11, 1, -1))):
        total = sum(int(d) * w for d, w in zip(digits[:size], weights))
        check = (total * 10) % 11
        if check == 10:
            check = 0
        if check != int(digits[size]):
            raise ValidationError('CPF inválido: dígitos verificadores não conferem.')
    return digits
