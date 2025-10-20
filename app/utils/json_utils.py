"""
Utilitários para manipulação de JSON.
"""

import json
from pydantic import BaseModel


def parse_json(json_string: str) -> dict:
    """
    Analisa uma string JSON e a converte em um dicionário Python.

    Args:
        json_string: A string JSON a ser analisada.

    Returns:
        Um dicionário representando o JSON.

    Lança:
        ValueError: Se a string JSON for inválida.
    """
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        raise ValueError(f"Erro ao decodificar JSON: {e}") from e


def to_json(model: BaseModel) -> str:
    """
    Converte um modelo Pydantic em uma string JSON.

    Args:
        model: A instância do modelo Pydantic.

    Returns:
        Uma string formatada em JSON.
    """
    return model.model_dump_json(by_alias=True)
