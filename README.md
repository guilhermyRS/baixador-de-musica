# yt-music-cli

Descrição

- CLI simples para baixar áudio de vídeos do YouTube e convertê-los para MP3 usando `yt-dlp` e `ffmpeg`.

**Principais características**

- Baixa o melhor áudio disponível e converte para MP3 (192 kbps).
- Detecta `ffmpeg` no `PATH` ou em `./ffmpeg` e oferece baixar automaticamente no Windows.
- Suporte a `cookies` (formato Netscape) para vídeos restritos.
- Barra de progresso com `tqdm` quando disponível.

Requisitos

- Python 3.8+
- `ffmpeg` (binários no sistema ou em `./ffmpeg`).
- Dependências Python em `requirements.txt` ([requirements.txt](requirements.txt)).

Instalação

1. Clone este repositório ou copie os arquivos para uma pasta local.
2. Crie e ative um ambiente virtual (recomendado):

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Windows (cmd):

```cmd
python -m venv .venv
.\.venv\Scripts\activate.bat
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Instale as dependências:

```bash
pip install -r requirements.txt
```

Instalando o FFmpeg

- O utilitário `ffmpeg` é necessário para a conversão. Você pode:
  - Instalar globalmente no sistema (Linux: `sudo apt install ffmpeg`, macOS: `brew install ffmpeg`).
  - Colocar os binários dentro da pasta `ffmpeg/` no projeto (o script procura e pode detectar automaticamente).
  - No Windows, se não houver `ffmpeg`, o script oferece baixar automaticamente uma build e extrair em `./ffmpeg`.

Uso

- Executar passando a URL diretamente:

```bash
python main.py "https://youtu.be/XXXXX" -o minha_pasta_de_saida
```

- Executar sem argumentos (o script pedirá a URL):

```bash
python main.py
# cole a URL quando solicitado
```

- Opções principais:
- `-o`, `--output`: pasta de saída (padrão: `downloads`).
- `--cookies`: caminho para arquivo de cookies (formato Netscape) para vídeos que exigem login.
- `--ffmpeg-location`: caminho para o diretório contendo `ffmpeg`/`ffprobe` (ou caminho completo para `ffmpeg.exe`).

Exemplos

- Baixar um vídeo e salvar em `downloads` (padrão):

```bash
python main.py "https://youtu.be/XXXXX"
```

- Baixar usando cookies e pasta personalizada:

```bash
python main.py "https://youtu.be/XXXXX" --cookies /caminho/cookies.txt -o musicas
```

- Forçar um `ffmpeg` local:

```bash
python main.py "https://youtu.be/XXXXX" --ffmpeg-location ./ffmpeg/bin
```

Observações

- O script grava o caminho detectado do `ffmpeg` em `.ffmpeg_path` para evitar novas detecções.
- A barra de progresso depende do pacote `tqdm`. Se não estiver instalado, o script ainda mostra um progresso simples.
- O diretório `downloads/` e os binários `ffmpeg/` estão no `.gitignore` por padrão para evitar subir arquivos pesados.

Arquivos importantes

- `main.py` (script principal) — [main.py](main.py)
- `requirements.txt` — [requirements.txt](requirements.txt)
- `.gitignore` — [.gitignore](.gitignore)

Suporte

- Se quiser, eu posso fazer o commit das mudanças e criar um branch pronto para push.

# yt-music-cli

Ferramenta simples para baixar um vídeo do YouTube e converter para MP3.

Requisitos:

- Python 3.8+
- `ffmpeg` instalado e disponível no `PATH` (necessário para conversão para MP3)
- Dependências Python: ver `requirements.txt`

Instalação:

```bash
python -m pip install -r requirements.txt
```

Instalar `ffmpeg` no Windows:

1. Baixe um build estático em https://ffmpeg.org/download.html (ex.: gyan.dev)
2. Extraia e adicione a pasta `bin` do `ffmpeg` ao `PATH` do sistema.
3. Verifique com `ffmpeg --version` no PowerShell.

Se preferir não alterar o `PATH`, você pode informar o diretório do `ffmpeg` ao script usando a opção `--ffmpeg-location`:

```bash
python main.py <URL_DO_VIDEO> --ffmpeg-location "C:\caminho\para\ffmpeg\bin"
```

Uso:

```bash
python main.py <URL_DO_VIDEO>
# Exemplo
python main.py https://www.youtube.com/watch?v=XXXXXXXXXXX
```

O MP3 será salvo na pasta `downloads` (padrão) com o título do vídeo como nome de arquivo.

Observações:

- O script usa `yt-dlp` para baixar e o `ffmpeg` para extrair/converter o áudio.
- Respeite os termos de uso do YouTube e direitos autorais ao baixar conteúdo.
