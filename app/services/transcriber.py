"""
Módulo responsável pela lógica de transcrição de áudio com FasterWhisper.
"""

import torch
from faster_whisper import WhisperModel

from app.core import config
from app.core.logger import logger
from app.utils.exceptions import TranscriptionError
from app.utils.time_utils import timer


if torch.cuda.is_available():
    DEVICE = "cuda"
    COMPUTE_TYPE = "float16"
    logger.info("GPU detectada. Usando 'cuda' com compute_type 'float16'.")
else:
    DEVICE = "cpu"
    COMPUTE_TYPE = "int8"
    logger.info("Nenhuma GPU detectada. Usando 'cpu' com compute_type 'int8'.")

try:
    logger.info(f"Carregando modelo Whisper '{config.WHISPER_MODEL}'...")
    model = WhisperModel(config.WHISPER_MODEL, device=DEVICE, compute_type=COMPUTE_TYPE)
    logger.info("Modelo Whisper carregado com sucesso.")
except Exception as e:
    logger.error(f"Falha ao carregar o modelo Whisper: {e}")
    raise RuntimeError(
        f"Não foi possível inicializar o modelo Whisper '{config.WHISPER_MODEL}'."
    ) from e


def transcribe_audio(file_path: str, language: str) -> str:
    """
    Transcreve um arquivo de áudio usando o modelo FasterWhisper carregado.

    Args:
        file_path: O caminho para o arquivo de áudio local.
        language: O idioma do áudio (ex: 'pt', 'en').

    Returns:
        O texto transcrito.

    Lança:
        TranscriptionError: Se a transcrição falhar.
    """
    logger.info(f"🎙️ Iniciando transcrição com modelo {config.WHISPER_MODEL} ({DEVICE})")

    try:
        with timer(logger, "Transcrição concluída"):
            segments, _ = model.transcribe(
                file_path,
                language=language,
                beam_size=5,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500),
            )

            transcription = " ".join([segment.text for segment in segments])

        logger.info("✅ Transcrição finalizada.")
        return transcription.strip()

    except Exception as e:
        logger.error(
            f"Erro inesperado durante a transcrição do arquivo {file_path}: {e}"
        )
        raise TranscriptionError(f"Falha ao transcrever o arquivo {file_path}.") from e
