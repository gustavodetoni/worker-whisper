"""
Utilitários para processamento de arquivos de áudio.
"""

import ffmpeg
from app.core.logger import logger


def get_audio_duration(file_path: str) -> float:
    """
    Calcula a duração de um arquivo de áudio usando ffmpeg.

    Args:
        file_path: O caminho para o arquivo de áudio local.

    Returns:
        A duração do áudio em segundos (float).

    Lança:
        ffmpeg.Error: Se houver um erro ao processar o arquivo com ffmpeg.
    """
    try:
        logger.debug(f"Calculando duração do áudio para: {file_path}")
        probe = ffmpeg.probe(file_path)
        duration = float(probe["format"]["duration"])
        logger.debug(f"Duração calculada: {duration:.2f}s")
        return duration
    except ffmpeg.Error as e:
        logger.error(
            f"Erro do ffmpeg ao obter a duração do áudio {file_path}: {e.stderr}"
        )
        raise
    except (KeyError, ValueError) as e:
        logger.error(f"Formato de probe inesperado para o arquivo {file_path}: {e}")
        raise ValueError(
            "Não foi possível extrair a duração do arquivo de áudio."
        ) from e
