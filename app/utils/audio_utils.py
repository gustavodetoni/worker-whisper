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
        A duração do áudio em segundos (float). Retorna 0.0 se a duração
        não puder ser determinada.
    """
    try:
        logger.debug(f"Calculando duração do áudio para: {file_path}")
        probe = ffmpeg.probe(file_path)
        duration = float(probe["format"]["duration"])
        logger.debug(f"Duração calculada: {duration:.2f}s")
        return duration
    except ffmpeg.Error as e:
        logger.warning(
            f"Não foi possível calcular a duração do áudio para {file_path}. "
            f"Retornando 0.0. Erro FFmpeg: {e.stderr.decode('utf-8', errors='ignore')}"
        )
        return 0.0
    except (KeyError, ValueError) as e:
        logger.warning(
            f"Formato de probe inesperado para {file_path}. Retornando 0.0. Erro: {e}"
        )
        return 0.0
