"""
Módulo para lidar com chamadas de webhook.
"""

from typing import Union

import requests

from app.core import config
from app.core.logger import logger


def send_webhook_update(transcription_id: str, status: str):
    """
    Envia uma atualização de status para o webhook configurado.

    Args:
        transcription_id: O ID da transcrição.
        status: O novo status a ser enviado.
    """
    if not config.WEBHOOK_URL or not config.WEBHOOK_SECRET:
        logger.warning(
            "URL do webhook ou segredo não configurado. Pulando a chamada do webhook."
        )
        return

    headers = {
        "Content-Type": "application/json",
        "x-webhook-secret": config.WEBHOOK_SECRET,
    }
    payload = {"transcriptionId": transcription_id, "status": status}

    try:
        logger.info(
            f"Enviando atualização de webhook para transcriptionId: {transcription_id}, status: {status}"
        )
        response = requests.post(config.WEBHOOK_URL, json=payload, headers=headers)
        response.raise_for_status()
        logger.info(
            f"Webhook para transcriptionId: {transcription_id} enviado com sucesso."
        )
    except requests.exceptions.RequestException as e:
        logger.error(
            f"Falha ao enviar webhook para transcriptionId: {transcription_id}. Erro: {e}"
        )


def send_error_webhook(
    transcription_id: str, status: str, error: Union[str, Exception]
):
    """
    Envia uma notificação de erro detalhada para o webhook.

    Args:
        transcription_id: O ID da transcrição.
        status: O status de erro (ex: 'ERROR').
        error: A mensagem de erro ou exceção.
    """
    if not config.WEBHOOK_URL or not config.WEBHOOK_SECRET:
        logger.warning(
            "URL do webhook ou segredo não configurado. Pulando a chamada do webhook de erro."
        )
        return

    headers = {
        "Content-Type": "application/json",
        "x-webhook-secret": config.WEBHOOK_SECRET,
    }
    payload = {
        "transcriptionId": transcription_id,
        "title": "Erro ao processar transcrição",
        "resume": str(error),
        "status": status,
    }

    try:
        logger.info(
            f"Enviando webhook de ERRO para transcriptionId: {transcription_id}"
        )
        response = requests.post(config.WEBHOOK_URL, json=payload, headers=headers)
        response.raise_for_status()
        logger.info(
            f"Webhook de ERRO para transcriptionId: {transcription_id} enviado com sucesso."
        )
    except requests.exceptions.RequestException as e:
        logger.error(
            f"Falha ao enviar webhook de ERRO para transcriptionId: {transcription_id}. Erro: {e}"
        )
