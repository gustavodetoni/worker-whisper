"""
Módulo para armazenar constantes globais da aplicação.
"""

import os

TEMP_AUDIO_DIR = "/tmp/audio_files"

os.makedirs(TEMP_AUDIO_DIR, exist_ok=True)
