"""
Descargador VOD para iPhone (a-Shell)
YouTube, Twitch e Instagram: vídeo, audio y fotos, descargado en el propio iPhone.

Uso en a-Shell:
    python descargar.py ENLACE            -> vídeo (1080p o lo más cercano)
    python descargar.py ENLACE 720        -> vídeo hasta 720p (también 480, 1440, 2160, max)
    python descargar.py ENLACE mp3        -> solo audio
    python descargar.py archivar          -> mueve lo descargado de "_nuevo" a "Descargas"
    python descargar.py actualizar        -> actualiza los motores (yt-dlp y gallery-dl)

Al terminar un vídeo, abre el atajo "Guardar Vortexs", que pasa lo de Descargas/_nuevo a Fotos
y después ejecuta "archivar". (El Atajo que lanza la descarga no espera a que a-Shell termine,
por eso el guardado va en un segundo atajo.) El audio se queda en Descargas.
"""

import os
import re
import shutil
import sys
import urllib.parse

CARPETA = os.path.join(os.path.expanduser("~"), "Documents", "Descargas")
NUEVO = os.path.join(CARPETA, "_nuevo")
COOKIES = os.path.join(os.path.expanduser("~"), "Documents", "cookies.txt")   # opcional, para Instagram
ATAJO_GUARDAR = "Guardar Vortexs"   # segundo atajo: guarda _nuevo en Fotos y archiva
CALIDADES = {"2160": 2160, "4k": 2160, "1440": 1440, "1080": 1080, "720": 720, "480": 480, "360": 360,
             "max": None, "video": 1080, "vídeo": 1080}


def aviso(txt):
    print(f"\n>> {txt}", flush=True)


def actualizar():
    aviso("Actualizando motores…")
    if os.system("pip install -U yt-dlp gallery-dl") != 0:
        os.system(f'"{sys.executable}" -m pip install -U yt-dlp gallery-dl')
    aviso("Hecho.")


def archivar():
    if not os.path.isdir(NUEVO):
        return
    for f in os.listdir(NUEVO):
        origen, destino = os.path.join(NUEVO, f), os.path.join(CARPETA, f)
        base, ext = os.path.splitext(f)
        n = 2
        while os.path.exists(destino):
            destino = os.path.join(CARPETA, f"{base} ({n}){ext}")
            n += 1
        shutil.move(origen, destino)


def abrir_atajo(nombre):
    """Lanza un atajo de la app Atajos (a-Shell abre las URL shortcuts://)."""
    url = "shortcuts://run-shortcut?name=" + urllib.parse.quote(nombre)
    if os.system(f"open '{url}'") != 0:
        import webbrowser
        webbrowser.open(url)


def hay_ffmpeg(yt_dlp):
    if os.environ.get("DVOD_SIN_FFMPEG"):          # solo para pruebas
        return False
    try:
        from yt_dlp.postprocessor.ffmpeg import FFmpegPostProcessor
        return FFmpegPostProcessor(yt_dlp.YoutubeDL({"quiet": True})).available
    except Exception:
        return False


def es_instagram(url):
    return re.match(r"^(?:https?://)?(?:www\.|m\.)?instagram\.com/", url, re.I) is not None


def opciones_ytdlp(modo, alto, ffmpeg, instagram):
    nombre = "%(channel,uploader_id|instagram)s [%(id)s]" if instagram else "%(title).80s [%(id)s]"
    opts = {
        "outtmpl": os.path.join(NUEVO, nombre + ".%(ext)s"),
        "noplaylist": not instagram,          # en Instagram, todo el carrusel
        "ignore_no_formats_error": instagram,  # posts que solo tienen fotos
        "match_filter": lambda info, *a, **k: (
            "es una foto" if instagram and (info.get("_type") or "video") == "video"
            and not info.get("formats") and not info.get("url") else None),
        "windowsfilenames": True,
        "no_warnings": True,
    }
    if os.path.isfile(COOKIES):
        opts["cookiefile"] = COOKIES
    if modo == "mp3":
        # Nombre distinto: si no, yt-dlp reutilizaría (y luego borraría) un vídeo del mismo título.
        opts["outtmpl"] = os.path.join(NUEVO, nombre + " (audio).%(ext)s")
        if ffmpeg:
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}]
        else:
            # Sin FFmpeg no se puede convertir: M4A, que el iPhone reproduce igual.
            opts["format"] = "bestaudio[ext=m4a]/bestaudio/best"
    else:
        # La app Fotos solo acepta H.264/HEVC: se prioriza H.264 en MP4.
        if ffmpeg:
            opts["format_sort"] = ["vcodec:h264", f"res:{alto}" if alto else "res", "fps", "acodec:aac"]
            opts["format"] = "bv*+ba/b"
            opts["merge_output_format"] = "mp4"
        else:
            # Sin FFmpeg no se pueden unir pistas: solo formatos que ya traen vídeo y audio juntos.
            opts["format_sort"] = ["vcodec:h264", f"res:{alto}" if alto else "res", "ext:mp4"]
            opts["format"] = "b[vcodec!=none][acodec!=none]/b"
    return opts


def bajar_fotos(url):
    """Fotos de un post de Instagram (los vídeos los baja yt-dlp). Devuelve cuántas."""
    try:
        import gallery_dl.config as config
        import gallery_dl.job as job
    except ImportError:
        aviso("Falta gallery-dl (fotos). Ejecuta:  python descargar.py actualizar")
        return 0
    contador = {"n": 0}

    class Salida:
        def start(self, path): pass
        def skip(self, path): contador["n"] += 1
        def success(self, path):
            contador["n"] += 1
            print(f"   foto: {os.path.basename(path)}", flush=True)
        def progress(self, *a): pass

    config.clear()
    config.set(("extractor",), "base-directory", NUEVO)
    config.set(("extractor",), "directory", [])
    config.set(("extractor", "instagram"), "videos", False)
    config.set(("extractor", "instagram"), "filename", "{username} {post_shortcode} foto {num}.{extension}")
    if os.path.isfile(COOKIES):
        config.set(("extractor",), "cookies", COOKIES)
    trabajo = job.DownloadJob(url)
    trabajo.out = Salida()
    trabajo.run()
    return contador["n"]


def bajar_ytdlp(yt_dlp, url, opts):
    """Descarga con yt-dlp. Devuelve (vídeos/audios bajados, texto del error o "")."""
    if os.environ.get("DVOD_FALLA_MP3") and any(pp.get("preferredcodec") == "mp3" for pp in opts.get("postprocessors", [])):
        opts["postprocessor_args"] = {"extractaudio": ["-c:a", "codec_que_no_existe"]}   # solo para pruebas
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True) or {}
        entradas = [e for e in (info.get("entries") or []) if e] if info.get("_type") == "playlist" else [info]
        return sum(1 for e in entradas if e.get("requested_downloads")), ""
    except Exception as e:
        return 0, str(e)


def descargar(url, modo, alto):
    import yt_dlp
    ffmpeg = hay_ffmpeg(yt_dlp)
    instagram = es_instagram(url)
    if instagram and not re.search(r"instagram\.com/(?:share/|stories/|(?:[^/?#]+/)?(?:p|reels?|tv)/)", url, re.I):
        aviso("Es el enlace de un perfil: abre el post o reel concreto y copia su enlace.")
        return False
    if not ffmpeg:
        aviso("Sin FFmpeg: vídeo en el mejor formato que ya trae audio (a veces 720p o menos) y audio en M4A.")
    fotos = 0
    if instagram and modo != "mp3" and not re.search(r"/(?:reels?|tv)/", url, re.I):
        aviso("Buscando fotos…")
        try:
            fotos = bajar_fotos(url)
        except Exception as e:
            print(f"   (fotos: {e})")
    aviso("Buscando vídeos…")
    videos, error = bajar_ytdlp(yt_dlp, url, opciones_ytdlp(modo, alto, ffmpeg, instagram))
    if modo == "mp3" and ffmpeg and not videos and "conver" in error.lower():
        # El FFmpeg de a-Shell no trae el codificador de MP3: se guarda el audio en M4A.
        aviso("Este iPhone no puede convertir a MP3: guardo el audio en M4A (se escucha igual).")
        videos, error = bajar_ytdlp(yt_dlp, url, opciones_ytdlp(modo, alto, False, instagram))
    if not fotos and not videos:
        aviso("No se ha descargado nada.")
        if error:
            print("   " + error[:300])
        if instagram and not any(k in error.lower() for k in ("conver", "postprocess", "ffmpeg")):
            print("   Instagram suele pedir sesión. Mira la guía: «Instagram en el iPhone».")
        return False
    partes = [f"{videos} {'audio' if modo == 'mp3' else 'vídeo'}{'s' if videos != 1 else ''}" if videos else "",
              f"{fotos} foto{'s' if fotos != 1 else ''}" if fotos else ""]
    aviso("Listo: " + " y ".join(p for p in partes if p) + ".")
    return True


def main(args):
    os.makedirs(NUEVO, exist_ok=True)
    if args and args[0].lower() == "actualizar":
        return actualizar()
    if args and args[0].lower() == "archivar":
        return archivar()
    texto = " ".join(args) if args else input("Pega el enlace: ")
    urls = re.findall(r"https?://\S+", texto)
    resto = [p.lower() for p in texto.split() if not p.startswith("http")]
    modo = "mp3" if any(p in ("mp3", "audio", "m4a") for p in resto) else "video"
    alto = next((CALIDADES[p] for p in resto if p in CALIDADES), 1080)
    if not urls:
        aviso("No hay ningún enlace. Ejemplo:  python descargar.py https://youtu.be/xxxx")
        return
    try:
        import yt_dlp  # noqa: F401
    except ImportError:
        aviso("Falta instalar los motores. Ejecuta:  python descargar.py actualizar")
        return
    ok = 0
    for i, url in enumerate(urls, 1):
        aviso(f"[{i}/{len(urls)}] {url}")
        ok += bool(descargar(url.rstrip(".,)"), modo, alto))
    nuevos = [f for f in os.listdir(NUEVO) if not f.startswith(".") and not f.endswith((".part", ".ytdl"))]
    if modo == "mp3" or not nuevos or "nofotos" in resto:
        archivar()
        aviso(f"Terminado: {ok}/{len(urls)}. Archivos en: Archivos > a-Shell > Descargas")
        return
    aviso(f"Terminado: {ok}/{len(urls)}. Guardando en Fotos…")
    abrir_atajo(ATAJO_GUARDAR)


if __name__ == "__main__":
    main(sys.argv[1:])
