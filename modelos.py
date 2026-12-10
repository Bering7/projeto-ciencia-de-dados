from datetime import date
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

Especie = Literal["cachorro", "gato", "ave", "roedor", "outro"]


class Login(BaseModel):
    email: EmailStr
    senha: str = Field(min_length=1)


class NovoTutor(BaseModel):
    nome: str = Field(min_length=2, max_length=100)
    telefone: str = Field(min_length=8, max_length=20)
    email: EmailStr


class NovoPet(BaseModel):
    nome: str = Field(min_length=2, max_length=60)
    especie: Especie
    raca: str | None = Field(default=None, max_length=60)
    data_nascimento: date
    peso_kg: float = Field(gt=0, le=200)
    tutor_id: int = Field(gt=0)

    @field_validator("data_nascimento")
    @classmethod
    def recusar_data_futura(cls, valor: date) -> date:
        if valor > date.today():
            raise ValueError("A data de nascimento não pode estar no futuro")
        return valor
