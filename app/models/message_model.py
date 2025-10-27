"""
Modelos de dados Pydantic para validação e estruturação das mensagens SQS.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class CategoryModel(BaseModel):
    """Modelo para as categorias."""

    category: str = Field(..., description="Nome da categoria.")
    description: str = Field(..., description="Descrição da categoria.")


class InputMessageModel(BaseModel):
    """Modelo para a mensagem recebida da fila de entrada."""

    user_id: str = Field(..., alias="userId", description="ID do usuário.")
    squad_id: str = Field(..., alias="squadId", description="ID da equipe ou squad.")
    transcription_id: str = Field(
        ..., alias="transcriptionId", description="ID único da transcrição."
    )
    categories: List[CategoryModel] = Field(
        ..., description="Lista de categorias associadas ao áudio."
    )
    audio_url: str = Field(
        ..., alias="audioUrl", description="URL S3 do arquivo de áudio."
    )
    language: str = Field(..., description="Idioma do áudio para a transcrição.")
    token: str = Field(..., description="Token de segurança para validação.")


class OutputMessageModel(BaseModel):
    """Modelo para a mensagem a ser publicada na fila de saída."""

    user_id: str = Field(..., alias="userId", description="ID do usuário.")
    squad_id: str = Field(..., alias="squadId", description="ID da equipe ou squad.")
    transcription_id: str = Field(
        ..., alias="transcriptionId", description="ID único da transcrição."
    )
    categories: List[CategoryModel] = Field(
        ..., description="Lista de categorias associadas ao áudio."
    )
    transcription: str = Field(..., description="Texto transcrito do áudio.")
    duration: float = Field(..., description="Duração do áudio em segundos.")
    language: str = Field(..., description="Idioma em que a transcrição foi realizada.")
    status: Literal["CATEGORIZING"] = Field(
        default="CATEGORIZING", description="Status da transcrição."
    )
