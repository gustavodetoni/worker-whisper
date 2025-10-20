"""
Cliente para interagir com o serviço AWS SQS.
"""

import boto3
from botocore.exceptions import ClientError
from typing import List, Dict, Any

from app.core import config
from app.core.logger import logger

sqs_client = boto3.client(
    "sqs",
    aws_access_key_id=config.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY,
    region_name=config.AWS_REGION,
)


def receive_messages(
    queue_url: str, max_messages: int = 1, wait_time: int = 20
) -> List[Dict[str, Any]]:
    """
    Recebe mensagens de uma fila SQS.

    Args:
        queue_url: A URL da fila SQS.
        max_messages: O número máximo de mensagens a receber (1-10).
        wait_time: Duração (em segundos) do long polling.

    Returns:
        Uma lista de mensagens, onde cada mensagem é um dicionário.
    """
    try:
        response = sqs_client.receive_message(
            QueueUrl=queue_url,
            MaxNumberOfMessages=max_messages,
            WaitTimeSeconds=wait_time,
            MessageAttributeNames=["All"],
            AttributeNames=["All"],
        )
        return response.get("Messages", [])
    except ClientError as e:
        logger.error(
            f"Erro ao receber mensagens da fila {queue_url}: {e.response['Error']['Message']}"
        )
        return []


def publish_message(queue_url: str, message_body: str):
    """
    Publica uma mensagem em uma fila SQS.

    Args:
        queue_url: A URL da fila SQS de destino.
        message_body: O corpo da mensagem a ser enviada (string JSON).
    """
    logger.info(f"📤 Publicando resultado na fila de saída...")
    try:
        sqs_client.send_message(QueueUrl=queue_url, MessageBody=message_body)
        logger.info("Resultado publicado com sucesso.")
    except ClientError as e:
        logger.error(
            f"Erro ao publicar mensagem na fila {queue_url}: {e.response['Error']['Message']}"
        )
        raise


def delete_message(queue_url: str, receipt_handle: str):
    """
    Deleta uma mensagem de uma fila SQS.

    Args:
        queue_url: A URL da fila SQS.
        receipt_handle: O receipt handle da mensagem a ser deletada.
    """
    logger.debug(f"Deletando mensagem da fila de entrada...")
    try:
        sqs_client.delete_message(QueueUrl=queue_url, ReceiptHandle=receipt_handle)
        logger.debug("Mensagem deletada com sucesso da fila de entrada.")
    except ClientError as e:
        logger.error(
            f"Erro ao deletar mensagem (Receipt: {receipt_handle}): {e.response['Error']['Message']}"
        )
