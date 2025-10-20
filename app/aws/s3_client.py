"""
Cliente para interagir com o serviço AWS S3.
"""

import os
import boto3
from botocore.exceptions import ClientError

from app.core import config
from app.core.logger import logger
from app.utils.exceptions import S3DownloadError
from app.aws.aws_utils import parse_s3_url
from app.core.constants import TEMP_AUDIO_DIR

s3_client = boto3.client(
    "s3",
    aws_access_key_id=config.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY,
    region_name=config.AWS_REGION,
)


def download_audio_from_s3(s3_url: str) -> str:
    """
    Baixa um arquivo de áudio do S3 para um diretório local temporário.

    Args:
        s3_url: A URL S3 completa do arquivo de áudio.

    Returns:
        O caminho do arquivo local onde o áudio foi salvo.

    Lança:
        S3DownloadError: Se o download falhar.
        ValueError: Se a URL S3 for inválida.
    """
    logger.info(f"⬇️ Baixando áudio: {s3_url}")
    try:
        bucket_name, object_key = parse_s3_url(s3_url)

        if bucket_name != config.AWS_BUCKET_NAME:
            raise ValueError(
                f"O bucket da URL S3 ({bucket_name}) não corresponde ao bucket configurado ({config.AWS_BUCKET_NAME})."
            )

        file_name = os.path.basename(object_key)
        local_path = os.path.join(TEMP_AUDIO_DIR, file_name)

        s3_client.download_file(bucket_name, object_key, local_path)

        logger.info(f"Áudio salvo localmente em: {local_path}")
        return local_path

    except ClientError as e:
        logger.error(
            f"Erro do cliente S3 ao baixar {s3_url}: {e.response['Error']['Message']}"
        )
        raise S3DownloadError(f"Falha ao baixar o arquivo {s3_url} do S3.") from e
    except (ValueError, TypeError) as e:
        logger.error(f"Erro ao processar URL S3 ou ao baixar arquivo: {e}")
        raise


def delete_audio_from_s3(s3_url: str):
    """
    Deleta um arquivo de áudio do bucket S3.

    Args:
        s3_url: A URL S3 completa do arquivo a ser deletado.

    Lança:
        ValueError: Se a URL S3 for inválida.
    """
    logger.info(f"🗑️ Deletando áudio do bucket (LGPD): {s3_url}")
    try:
        bucket_name, object_key = parse_s3_url(s3_url)

        if bucket_name != config.AWS_BUCKET_NAME:
            raise ValueError(
                f"O bucket da URL S3 ({bucket_name}) não corresponde ao bucket configurado ({config.AWS_BUCKET_NAME})."
            )

        s3_client.delete_object(Bucket=bucket_name, Key=object_key)
        logger.info(f"Áudio {object_key} deletado com sucesso do bucket {bucket_name}.")

    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            logger.warning(
                f"O áudio {object_key} não foi encontrado no bucket {bucket_name} para deleção."
            )
        else:
            logger.error(
                f"Erro do cliente S3 ao deletar {s3_url}: {e.response['Error']['Message']}"
            )
    except (ValueError, TypeError) as e:
        logger.error(f"Erro ao processar URL S3 para deleção: {e}")
