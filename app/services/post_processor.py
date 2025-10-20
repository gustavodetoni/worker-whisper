"""
Módulo para lidar com as ações de pós-processamento após uma transcrição bem-sucedida.
"""

import os
from app.core import config
from app.core.logger import logger
from app.aws import sqs_client, s3_client
from app.models.message_model import OutputMessageModel
from app.utils import json_utils


def handle_successful_processing(
    output_data: OutputMessageModel,
    original_s3_url: str,
    local_audio_path: str,
    receipt_handle: str,
):
    """
    Executa as etapas após o sucesso do processamento da mensagem.

    1. Publica o resultado na fila de saída.
    2. Deleta o áudio original do S3 (LGPD).
    3. Remove o arquivo de áudio temporário local.
    4. Deleta a mensagem da fila de entrada.

    Args:
        output_data: O objeto com os dados de saída da transcrição.
        original_s3_url: A URL S3 do áudio original para deleção.
        local_audio_path: O caminho do arquivo de áudio local para remoção.
        receipt_handle: O handle da mensagem SQS original para deleção.
    """
    try:
        output_json = json_utils.to_json(output_data)
        sqs_client.publish_message(
            queue_url=config.OUTPUT_SQS_QUEUE_URL, message_body=output_json
        )

        s3_client.delete_audio_from_s3(original_s3_url)

        try:
            os.remove(local_audio_path)
            logger.debug(f"Arquivo local removido: {local_audio_path}")
        except OSError as e:
            logger.warning(
                f"Não foi possível remover o arquivo local {local_audio_path}: {e}"
            )

        sqs_client.delete_message(
            queue_url=config.INPUT_SQS_QUEUE_URL, receipt_handle=receipt_handle
        )

        logger.info(
            f"✅ Mensagem para transcriptionId '{output_data.transcription_id}' processada com sucesso."
        )

    except Exception as e:
        logger.critical(
            f"Falha crítica no pós-processamento para transcriptionId '{output_data.transcription_id}'. "
            f"A mensagem NÃO será deletada para permitir reprocessamento. Erro: {e}"
        )
        raise
