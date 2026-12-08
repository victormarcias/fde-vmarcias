"""Motor LLM: mensaje de un paciente -> propuesta validada y medida."""

import json
import sys
import time
from pathlib import Path
from typing import Any

import openai
from dotenv import load_dotenv
from openai.types.responses import ResponseInputParam
from pydantic import ValidationError

from llm import Llamada, costo_usd, llamar_modelo
from models import Entrada, Salida, Uso

INTENTOS = 2

PROMPT = Path(__file__).with_name("prompt.txt").read_text(encoding="utf-8")


def campos_fallidos(error: ValidationError) -> list[dict[str, str]]:
    return [
        {
            "campo": ".".join(str(p) for p in e["loc"]) or "(modelo)",
            "detalle": e["msg"],
        }
        for e in error.errors()
    ]


def motor(
    entrada: Entrada, llamar: Llamada = llamar_modelo
) -> dict[str, Any]:
    inicio = time.perf_counter()
    uso = Uso()
    mensajes: ResponseInputParam = [
        {"role": "developer", "content": PROMPT},
        {"role": "user", "content": entrada.mensaje},
    ]
    fallos: list[dict[str, str]] = []

    def resultado(datos: dict[str, Any], intentos: int) -> dict[str, Any]:
        return {
            "id_conversacion": entrada.id_conversacion,
            **datos,
            "intentos": intentos,
            "tokens": uso.model_dump(),
            "costo_usd": round(costo_usd(uso), 8),
            "latencia_ms": round((time.perf_counter() - inicio) * 1000, 1),
        }

    for intento in range(1, INTENTOS + 1):
        try:
            texto, consumo = llamar(mensajes)
        except openai.OpenAIError as e:
            error: dict[str, Any] = {
                "tipo": type(e).__name__,
                "detalle": str(e),
            }
            return resultado({"error": error}, intento)

        uso.tokens_entrada += consumo.tokens_entrada
        uso.tokens_salida += consumo.tokens_salida

        try:
            salida = Salida.model_validate_json(texto)
        except ValidationError as e:
            fallos = campos_fallidos(e)
            print(f"Intento {intento} inválido: {fallos}", file=sys.stderr)
            mensajes += [
                {"role": "assistant", "content": texto},
                {
                    "role": "developer",
                    "content": "Corregí el JSON. Errores: "
                    + json.dumps(fallos, ensure_ascii=False),
                },
            ]
            continue

        return resultado({"salida": salida.model_dump(mode="json")}, intento)

    error = {"tipo": "SalidaInvalida", "campos": fallos}
    return resultado({"error": error}, INTENTOS)


def procesar(id_conversacion: str, mensaje: str) -> dict[str, Any]:
    try:
        entrada = Entrada(id_conversacion=id_conversacion, mensaje=mensaje)
    except ValidationError as e:
        error = {"tipo": "EntradaInvalida", "campos": campos_fallidos(e)}
        return {"id_conversacion": id_conversacion, "error": error}
    return motor(entrada)


if __name__ == "__main__":
    load_dotenv()
    texto_mensaje = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "Hola, quiero un turno con psicología el martes a la tarde."
    )
    id_conv = sys.argv[2] if len(sys.argv) > 2 else "C-0001"
    print(
        json.dumps(
            procesar(id_conv, texto_mensaje), ensure_ascii=False, indent=2
        )
    )
