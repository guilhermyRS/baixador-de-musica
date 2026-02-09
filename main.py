import argparse
import os
import platform
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from typing import Optional
from yt_dlp import YoutubeDL
try:
    from tqdm import tqdm
except Exception:
    tqdm = None


def download_audio(url: str, outdir: str = "downloads", cookies: str = None, ffmpeg_location: str = None):
    os.makedirs(outdir, exist_ok=True)
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(outdir, "%(title)s.%(ext)s"),
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "noplaylist": True,
        "quiet": True,
        "progress_hooks": [],
    }

    if cookies:
        ydl_opts["cookiefile"] = cookies
    if ffmpeg_location:
        ydl_opts["ffmpeg_location"] = ffmpeg_location

    # Setup progress hook using tqdm if available
    progress_bars = {}

    def _progress_hook(d):
        status = d.get('status')
        info = d.get('info_dict', {}) or {}
        vid = info.get('id') or d.get('filename') or str(id(d))
        title = info.get('title') or os.path.basename(d.get('filename') or vid)

        if status == 'downloading':
            downloaded = d.get('downloaded_bytes') or 0
            total = d.get('total_bytes') or d.get('total_bytes_estimate')

            bar = progress_bars.get(vid)
            if tqdm and bar is None:
                try:
                    bar = tqdm(total=total, unit='B', unit_scale=True, desc=title, leave=False)
                except Exception:
                    bar = None
                progress_bars[vid] = (bar, downloaded)

            if bar:
                current_bar, last = progress_bars.get(vid, (None, 0))
                delta = downloaded - last
                if current_bar and delta > 0:
                    try:
                        current_bar.update(delta)
                    except Exception:
                        pass
                progress_bars[vid] = (current_bar, downloaded)
            else:
                # fallback: print percentage
                if total:
                    pct = downloaded * 100 / total
                    sys.stdout.write(f"\r{title}: {pct:5.1f}%")
                    sys.stdout.flush()

        elif status == 'finished':
            bar = progress_bars.get(vid)
            if bar:
                current_bar, _ = bar
                if current_bar:
                    try:
                        # ensure complete
                        current_bar.total = current_bar.n
                        current_bar.close()
                    except Exception:
                        pass
                del progress_bars[vid]
            else:
                try:
                    sys.stdout.write('\rConcluído download.\n')
                except Exception:
                    pass

    # attach hook
    ydl_opts['progress_hooks'] = [_progress_hook]

    # If ffmpeg_location is None, yt-dlp will use PATH. We try to detect local ffmpeg folder.

    with YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])


def main():
    parser = argparse.ArgumentParser(description="Baixa um vídeo do YouTube e converte para MP3")
    parser.add_argument("url", nargs="?", help="URL do vídeo do YouTube (opcional)")
    parser.add_argument("-o", "--output", default="downloads", help="Pasta de saída (padrão: downloads)")
    parser.add_argument("--cookies", help="Caminho para arquivo de cookies (Netscape) para vídeos restritos")
    parser.add_argument("--ffmpeg-location", help="Caminho para o diretório contendo ffmpeg/ffprobe (opcional)")
    args = parser.parse_args()

    # Try to auto-detect or provide local ffmpeg folder
    def detect_or_offer_ffmpeg(provided_path=None):
        base = os.path.dirname(os.path.abspath(__file__))
        cache_file = os.path.join(base, '.ffmpeg_path')

        # use cached path if available
        if os.path.exists(cache_file):
            try:
                cached = open(cache_file, 'r', encoding='utf-8').read().strip()
                if cached and os.path.exists(os.path.join(cached, 'ffmpeg.exe')) and os.path.exists(os.path.join(cached, 'ffprobe.exe')):
                    return cached
            except Exception:
                pass

        # if user provided path, use it
        if provided_path:
            bin_path = provided_path
            if os.path.isdir(bin_path) and os.path.exists(os.path.join(bin_path, 'ffmpeg.exe')):
                try:
                    open(cache_file, 'w', encoding='utf-8').write(bin_path)
                except Exception:
                    pass
                return bin_path
            # maybe user provided full exe path
            if os.path.exists(provided_path) and provided_path.lower().endswith('ffmpeg.exe'):
                p = os.path.dirname(provided_path)
                try:
                    open(cache_file, 'w', encoding='utf-8').write(p)
                except Exception:
                    pass
                return p

        # check PATH
        if shutil.which('ffmpeg') and shutil.which('ffprobe'):
            return None

        # check local project folder 'ffmpeg' recursively
        ff_root = os.path.join(base, 'ffmpeg')
        if os.path.exists(ff_root):
            for root, dirs, files in os.walk(ff_root):
                if 'ffmpeg.exe' in files and 'ffprobe.exe' in files:
                    try:
                        open(cache_file, 'w', encoding='utf-8').write(root)
                    except Exception:
                        pass
                    return root
            # also check ff_root/bin
            binpath = os.path.join(ff_root, 'bin')
            if os.path.exists(os.path.join(binpath, 'ffmpeg.exe')) and os.path.exists(os.path.join(binpath, 'ffprobe.exe')):
                try:
                    open(cache_file, 'w', encoding='utf-8').write(binpath)
                except Exception:
                    pass
                return binpath

        # if on Windows, offer to download a build into ./ffmpeg
        if platform.system() == 'Windows':
            answer = None
            try:
                answer = input("`ffmpeg` não encontrado. Deseja baixar automaticamente o FFmpeg para a pasta './ffmpeg'? [y/N]: ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                return None
            if answer == 'y':
                try:
                    path = download_ffmpeg_windows(os.path.join(base, 'ffmpeg'))
                    try:
                        open(cache_file, 'w', encoding='utf-8').write(path)
                    except Exception:
                        pass
                    return path
                except Exception as e:
                    print('Falha ao baixar/extrair ffmpeg:', e)
                    return None
        return None

    def download_ffmpeg_windows(dest_dir: str) -> str:
        os.makedirs(dest_dir, exist_ok=True)
        url = 'https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip'
        print('Baixando FFmpeg (pode demorar alguns segundos)...')
        # download to temp file
        fd, tmpzip = tempfile.mkstemp(suffix='.zip')
        os.close(fd)
        try:
            urllib.request.urlretrieve(url, tmpzip)
            print('Extraindo...')
            with zipfile.ZipFile(tmpzip, 'r') as zf:
                # extract into dest_dir
                zf.extractall(dest_dir)
            # find inner folder containing bin
            for root, dirs, files in os.walk(dest_dir):
                if 'ffmpeg.exe' in files and 'ffprobe.exe' in files:
                    return root
                if 'bin' in dirs:
                    binpath = os.path.join(root, 'bin')
                    if os.path.exists(os.path.join(binpath, 'ffmpeg.exe')):
                        return binpath
            # fallback: scan for exe anywhere
            for root, dirs, files in os.walk(dest_dir):
                if 'ffmpeg.exe' in files:
                    return root
            raise RuntimeError('Não foi possível localizar ffmpeg extraído')
        finally:
            try:
                os.remove(tmpzip)
            except Exception:
                pass

    url = args.url
    if not url:
        try:
            url = input("Cole a URL do YouTube (ou 'q' para sair): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("Entrada cancelada.")
            return

    if not url or url.lower() == "q":
        print("Nenhuma URL fornecida. Saindo.")
        return

    # determine ffmpeg location to pass to yt-dlp (None means use PATH)
    ffmpeg_loc = None
    if getattr(args, 'ffmpeg_location', None):
        ffmpeg_loc = args.ffmpeg_location
    else:
        ffmpeg_loc = detect_or_offer_ffmpeg(None)

    print(f"Iniciando download de: {url}")
    try:
        download_audio(url, args.output, cookies=getattr(args, "cookies", None), ffmpeg_location=ffmpeg_loc)
        print("Concluído: arquivo salvo em", os.path.abspath(args.output))
    except Exception as e:
        print("Erro ao baixar/converter:", e)


if __name__ == "__main__":
    main()
