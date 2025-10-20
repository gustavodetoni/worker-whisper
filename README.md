# Whisper Transcriber Service

Este é um microsserviço em Python para transcrição de áudio assíncrona usando `faster-whisper`, AWS SQS e S3.

O serviço foi projetado para ser robusto, escalável e seguro, processando uma fila de trabalhos de transcrição, publicando os resultados e tratando os dados de acordo com a LGPD.

## Diagrama de Arquitetura

O diagrama abaixo ilustra o fluxo de processamento do serviço:

```mermaid
sequenceDiagram
    participant InputSQS as Fila de Entrada (SQS)
    participant WorkerWhisper as Worker (Este Serviço)
    participant S3Bucket as Bucket de Áudios (S3)
    participant OutputSQS as Fila de Saída (SQS)

    InputSQS->>+WorkerWhisper: 1. Nova mensagem com URL do áudio
    WorkerWhisper->>+S3Bucket: 2. Baixar áudio do S3
    S3Bucket-->>-WorkerWhisper: 3. Retorna o arquivo de áudio
    
    WorkerWhisper->>WorkerWhisper: 4. Transcreve o áudio com Faster Whisper
    
    WorkerWhisper->>+OutputSQS: 5. Publica o resultado (transcrição)
    
    WorkerWhisper->>+S3Bucket: 6. Deleta o áudio original (LGPD)
    S3Bucket-->>-WorkerWhisper: 7. Confirmação de deleção
    
    WorkerWhisper->>+InputSQS: 8. Deleta a mensagem original da fila
    InputSQS-->>-WorkerWhisper: 9. Confirmação de deleção
```

## Funcionalidades

- **Processamento Assíncrono**: Consome mensagens de uma fila SQS de entrada.
- **Transcrição com IA**: Utiliza `faster-whisper` para transcrições rápidas e precisas, com suporte a GPU.
- **Integração com AWS**: Baixa áudios do S3 e publica resultados em outra fila SQS.
- **Conformidade com LGPD**: Deleta o áudio original do S3 após o processamento bem-sucedido.
- **Segurança**: Valida um token de segurança interno para cada mensagem.
- **Monitoramento**: Logs estruturados e detalhados com `loguru`.
- **Configuração Flexível**: Todas as configurações são gerenciadas via variáveis de ambiente (`.env`).
- **Containerizado**: Pronto para deploy com Docker.

## Estrutura do Projeto

O projeto segue uma estrutura modular para facilitar a manutenção e o desenvolvimento:

```
whisper-transcriber-service/
│
├── app/
│   ├── core/         # Configurações, logs, segurança
│   ├── aws/          # Clientes para S3 e SQS
│   ├── services/     # Lógica de negócio (processador, transcritor)
│   ├── models/       # Modelos de dados (Pydantic)
│   ├── utils/        # Utilitários (áudio, exceções)
│   └── tests/        # Testes unitários
│
├── Dockerfile
├── requirements.txt
├── .env
├── .env.example
├── docker-compose.yml
└── README.md
```

## Pré-requisitos

- Docker
- Docker Compose
- Conta na AWS com credenciais configuradas

## Como Executar

1.  **Clone o repositório:**
    ```bash
    git clone <url-do-repositorio>
    cd whisper-transcriber-service
    ```

2.  **Configure as variáveis de ambiente:**
    - Renomeie o arquivo `.env.example` para `.env`.
    - Preencha todas as variáveis com suas credenciais e URLs da AWS.

    ```ini
    AWS_REGION=us-east-1
    INPUT_SQS_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/XXXX/sua-fila-de-entrada
    OUTPUT_SQS_QUEUE_URL=https://sqs.us-east-1.amazonaws.com/XXXX/sua-fila-de-saida
    AWS_ACCESS_KEY_ID=SUA_ACCESS_KEY
    AWS_SECRET_ACCESS_KEY=SUA_SECRET_KEY
    AWS_BUCKET_NAME=seu-bucket-de-audios
    SECURITY_TOKEN=uma-chave-secreta-forte
    WHISPER_MODEL=small # ou base, medium, large-v2, etc.
    ```

3.  **Construa e execute o container Docker:**

    - **Usando Docker Compose (recomendado):**
      ```bash
      docker-compose up --build
      ```

    - **Usando Docker:**
      ```bash
      # Construa a imagem
      docker build -t whisper-transcriber .

      # Execute o container
      docker run --env-file .env whisper-transcriber
      ```

4.  **Envie uma mensagem para a fila de entrada (INPUT_SQS_QUEUE_URL):**

    A mensagem deve ter o seguinte formato JSON:

    ```json
    {
      "userId": "user-123",
      "squadId": "squad-456",
      "transcriptionId": "transcription-abc",
      "categories": ["atendimento", "suporte"],
      "audioUrl": "s3://seu-bucket-de-audios/caminho/para/audio.mp3",
      "language": "pt",
      "token": "uma-chave-secreta-forte"
    }
    ```

5.  **Monitore os Logs:**

    O serviço exibirá logs detalhados no console, informando cada etapa do processo.

    ```
    [2025-10-15 12:00:00] [INFO] Configuração validada com sucesso.
    [2025-10-15 12:00:01] [INFO] 🚀 Aguardando mensagens na fila...
    [2025-10-15 12:00:05] [INFO] ⬇️ Baixando áudio: s3://seu-bucket-de-audios/caminho/para/audio.mp3
    [2025-10-15 12:00:06] [INFO] 🎙️ Iniciando transcrição com modelo small (GPU)
    [2025-10-15 12:00:09] [INFO] ✅ Transcrição concluída em 3.12s
    [2025-10-15 12:00:09] [INFO] 🗑️ Deletando áudio do bucket (LGPD)
    [2025-10-15 12:00:10] [INFO] 📤 Publicando resultado na fila de saída
    [2025-10-15 12:00:10] [INFO] ✅ Mensagem processada com sucesso
    ```

## Fluxo de Processamento Detalhado

1.  **Consumo da Fila de Entrada**: O serviço monitora continuamente a `INPUT_SQS_QUEUE_URL` para novas mensagens.
2.  **Validação da Mensagem**: Ao receber uma mensagem, o serviço:
    - Valida o corpo da mensagem contra o modelo `InputMessageModel`.
    - Verifica o `token` de segurança para garantir que a mensagem é de uma fonte confiável.
3.  **Download do Áudio**: O áudio especificado no campo `audioUrl` é baixado do S3 para um diretório temporário no container.
4.  **Transcrição com Faster Whisper**: O arquivo de áudio é processado pelo modelo `faster-whisper`. O serviço é otimizado para usar GPU (`cuda`) se disponível, caso contrário, recorre à CPU.
5.  **Cálculo de Duração**: A duração do áudio é extraída usando `ffmpeg`.
6.  **Pós-processamento**:
    - Uma nova mensagem, formatada segundo o modelo `OutputMessageModel`, é criada contendo a transcrição, a duração e outros metadados.
    - O resultado é publicado na `OUTPUT_SQS_QUEUE_URL`.
    - O arquivo de áudio original é deletado do bucket S3 para conformidade com a LGPD.
    - A mensagem original é deletada da `INPUT_SQS_QUEUE_URL` para evitar reprocessamento.
7.  **Tratamento de Erros**:
    - **Erros de Validação**: Se a mensagem for inválida (JSON mal formatado, token incorreto), ela é imediatamente deletada da fila de entrada para evitar bloqueios.
    - **Erros Operacionais**: Se ocorrer um erro durante o download, transcrição ou publicação, a mensagem **não** é deletada da fila de entrada. Ela permanecerá visível para ser reprocessada após o tempo de visibilidade da fila expirar, garantindo a robustez do sistema.