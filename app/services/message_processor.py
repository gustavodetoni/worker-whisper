"""
Módulo principal do worker, responsável por orquestrar o processamento de mensagens.
"""

import os
import time
from concurrent.futures import ThreadPoolExecutor

from app.aws import s3_client, sqs_client
from app.core import config
from app.core.logger import logger
from app.core.security import validate_security_token
from app.models.message_model import InputMessageModel, OutputMessageModel
from app.services import post_processor, transcriber, webhook_service
from app.utils import audio_utils, json_utils
from app.utils.exceptions import S3DownloadError, SecurityTokenError, TranscriptionError


def process_single_message(message: dict):
    """
    Processa uma única mensagem SQS.

    Args:
        message: O objeto da mensagem recebido do SQS.
    """
    receipt_handle = message["ReceiptHandle"]
    local_audio_path = None
    transcription_id = "N/A"

    try:
        body = json_utils.parse_json(message["Body"])
        input_data = InputMessageModel.model_validate(body)
        transcription_id = input_data.transcription_id
        logger.info(f"Processando mensagem para transcriptionId: {transcription_id}")

        webhook_service.send_webhook_update(
            transcription_id=transcription_id, status="TRANSCRIBING"
        )

        validate_security_token(input_data.token)

        local_audio_path = s3_client.download_audio_from_s3(input_data.audio_url)

        transcription_text = transcriber.transcribe_audio(
            file_path=local_audio_path, language=input_data.language
        )

        duration = audio_utils.get_audio_duration(local_audio_path)

        output_data = OutputMessageModel(
            userId=input_data.user_id,
            squadId=input_data.squad_id,
            transcriptionId=input_data.transcription_id,
            categories=input_data.categories,
            transcription=transcription_text,
            duration=duration,
            language=input_data.language,
            status="CATEGORIZING",
        )

        webhook_service.send_webhook_update(
            transcription_id=output_data.transcription_id, status=output_data.status
        )

        post_processor.handle_successful_processing(
            output_data=output_data,
            original_s3_url=input_data.audio_url,
            local_audio_path=local_audio_path,
            receipt_handle=receipt_handle,
        )

    except (ValueError, TypeError, SecurityTokenError) as e:
        logger.error(
            f"Erro de validação irrecuperável para a mensagem. Mensagem será deletada. Erro: {e}"
        )
        sqs_client.delete_message(config.INPUT_SQS_QUEUE_URL, receipt_handle)

    except (S3DownloadError, TranscriptionError, Exception) as e:
        logger.error(
            f"Erro operacional ao processar transcriptionId '{transcription_id}'. A mensagem será mantida na fila. Erro: {e}"
        )
        webhook_service.send_error_webhook(
            transcription_id=transcription_id, status="ERROR", error=e
        )

    finally:
        if local_audio_path and os.path.exists(local_audio_path):
            try:
                os.remove(local_audio_path)
                logger.debug(f"Arquivo local de cleanup removido: {local_audio_path}")
            except OSError as e:
                logger.warning(f"Falha ao remover arquivo local no cleanup: {e}")


MAX_CONCURRENT_TASKS = int(os.getenv("MAX_CONCURRENT_TASKS", 4))


def start_processing_loop():
    """
    Inicia o loop para consumir e processar mensagens da fila SQS de forma concorrente.
    """
    logger.info(
        f"🚀 Aguardando mensagens na fila... (Processamento concorrente: {MAX_CONCURRENT_TASKS} tasks)"
    )
    with ThreadPoolExecutor(max_workers=MAX_CONCURRENT_TASKS) as executor:
        while True:
            try:
                max_messages_to_fetch = min(MAX_CONCURRENT_TASKS, 10)
                messages = sqs_client.receive_messages(
                    config.INPUT_SQS_QUEUE_URL, max_messages=max_messages_to_fetch
                )

                if not messages:
                    logger.debug("Nenhuma mensagem recebida, aguardando...")
                    time.sleep(5)
                    continue

                logger.info(
                    f"Recebido {len(messages)} mensagens. Enviando para processamento..."
                )
                for message in messages:
                    executor.submit(process_single_message, message)

            except Exception as e:
                logger.critical(
                    f"Erro inesperado no loop principal: {e}. Reiniciando em 10 segundos..."
                )
                time.sleep(10)
