"""Contrato de datos del motor."""

from enum import Enum

from pydantic import BaseModel, Field, model_validator


class Intencion(str, Enum):
    consulta = "consulta"
    alta_turno = "alta_turno"
    cambio_turno = "cambio_turno"
    cancelacion_turno = "cancelacion_turno"
    fuera_de_tema = "fuera_de_tema"


class Especialidad(str, Enum):
    psicologia = "psicologia"
    psiquiatria = "psiquiatria"
    no_indicada = "no_indicada"


class Motivo(str, Enum):
    ninguno = "ninguno"
    riesgo_crisis = "riesgo_crisis"
    criterio_clinico = "criterio_clinico"
    sin_informacion = "sin_informacion"
    autorizacion = "autorizacion"
    mensaje_confuso = "mensaje_confuso"


class Entrada(BaseModel):
    id_conversacion: str = Field(pattern=r"^C-\d{4}$")
    mensaje: str = Field(min_length=5, max_length=1000)


class Salida(BaseModel):
    intencion: Intencion
    especialidad: Especialidad
    obra_social: str | None
    preferencia_horaria: str | None
    respuesta_sugerida: str = Field(min_length=10, max_length=600)
    requiere_humano: bool
    motivo_derivacion: Motivo
    confianza: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def derivacion_coherente(self) -> "Salida":
        tiene_motivo = self.motivo_derivacion != Motivo.ninguno
        if self.requiere_humano != tiene_motivo:
            raise ValueError(
                "requiere_humano no coincide con motivo_derivacion"
            )
        return self


class Uso(BaseModel):
    tokens_entrada: int = 0
    tokens_salida: int = 0
