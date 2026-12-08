"""Llamada a OpenAI y precios del modelo."""

from collections.abc import Callable

import openai
from openai.types.responses import ResponseInputParam

from models import Uso

MODELO = "gpt-6-luna"
# USD por 1M de tokens (tarifa estándar publicada)
PRECIO_ENTRADA = 0.10
PRECIO_SALIDA = 0.50

Llamada = Callable[[ResponseInputParam], tuple[str, Uso]]


def llamar_modelo(mensajes: ResponseInputParam) -> tuple[str, Uso]:
    respuesta = openai.OpenAI(timeout=30, max_retries=1).responses.create(
        model=MODELO,
        input=mensajes,
        text={"format": {"type": "json_object"}},
    )
    if respuesta.usage is None:
        return respuesta.output_text, Uso()
    return respuesta.output_text, Uso(
        tokens_entrada=respuesta.usage.input_tokens,
        tokens_salida=respuesta.usage.output_tokens,
    )


def costo_usd(uso: Uso) -> float:
    return (
        uso.tokens_entrada * PRECIO_ENTRADA
        + uso.tokens_salida * PRECIO_SALIDA
    ) / 1_000_000
