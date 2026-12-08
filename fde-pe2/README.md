# Pre-Entrega 2: motor LLM

Motor LLM para la recepción de un centro de salud mental. Recibe un mensaje de
WhatsApp y devuelve una propuesta validada, con tokens, costo y latencia. Una
persona revisa cada respuesta antes de enviarla.

## Cómo correrlo

Requiere Python 3.11 o superior y una API key de OpenAI.

```bash
git clone https://github.com/victormarcias/fde-vmarcias
cd fde-vmarcias/fde-pe2
./setup.sh             # crea .venv, instala y prepara .env
```

Después de completar `OPENAI_API_KEY` en `.env`:

```bash
.venv/bin/python src/motor.py
# mensaje propio e id de conversación
.venv/bin/python src/motor.py "¿Atienden por OSDE?" C-0002
# entrada inválida: error estructurado
.venv/bin/python src/motor.py "ok" 12
# las 5 consultas de la medición
.venv/bin/python src/medir.py
# chequeo de tipos
.venv/bin/mypy --strict src
```

## Contrato

| Modelo | Campo | Regla |
| --- | --- | --- |
| `Entrada` | `id_conversacion` | patrón `C-0000` |
| `Entrada` | `mensaje` | 5 a 1000 caracteres |
| `Salida` | `intencion`, `especialidad`, `motivo_derivacion` | `Enum` |
| `Salida` | `respuesta_sugerida` | 10 a 600 caracteres |
| `Salida` | `confianza` | 0 a 1 |
| `Salida` | `requiere_humano` | coherente con `motivo_derivacion` |

`obra_social` y `preferencia_horaria` son opcionales.

## Errores

- Salida inválida: registra los campos, reintenta una vez y devuelve
  `SalidaInvalida`.
- Error de la API: devuelve el tipo y el detalle.
- Entrada inválida: devuelve `EntradaInvalida` sin llamar al modelo.

## Decisiones

- **Un archivo por responsabilidad.** El contrato (`models.py`), la llamada a
  OpenAI y sus precios (`llm.py`) y el flujo (`motor.py`) cambian por motivos
  distintos. Cambiar de proveedor toca `llm.py` y el tipo de los mensajes.
- **Modelo `gpt-6-luna`.** Es el más barato de los modelos chicos vigentes, y
  alcanza para clasificar un mensaje y redactar una respuesta corta.
- **Prompt en su propio archivo.** `prompt.txt` se edita sin tocar el código.
  Prohíbe inventar precios, coberturas u horarios, porque el motor todavía no
  tiene documentos ni agenda.
- **Una salida inválida no pasa.** Se registran los campos, se reintenta una vez
  con esos errores y, si vuelve a fallar, se devuelve un error estructurado.
- **Instalación en un paso.** `setup.sh` deja el proyecto listo desde un clon
  limpio.
- **Repo publicado con un script.** El trabajo se hace en un repo privado y un
  script copia a este solo el código. El material del curso, las notas del
  relevamiento y la API key quedan afuera.
