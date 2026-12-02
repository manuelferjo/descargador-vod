# Descargador VOD en el iPhone

Descarga vídeos de **YouTube**, **Twitch** e **Instagram** (reels, vídeos y fotos) **en el propio iPhone**, sin ordenador. Gratis.

Funciona con **a-Shell**, una app gratuita de la App Store que ejecuta Python, y un **Atajo** que pone el descargador en el botón **Compartir** de YouTube e Instagram.

> La primera vez hay que configurarlo (unos 10 minutos). Después, es: **Compartir → Descargar Vortexs → Vídeo o Audio**, y aparece en tu app **Fotos**.

---

## 1. Instalar a-Shell y el descargador (una sola vez)

1. Instala **a-Shell** desde la App Store (la normal, no "a-Shell mini").
2. Ábrela. Verás una pantalla negra para escribir comandos.
3. Copia y pega esta línea y pulsa Intro. Tarda un minuto:

   ```
   pip install yt-dlp gallery-dl
   ```

4. Copia y pega esta otra y pulsa Intro:

   ```
   curl -L -o descargar.py https://raw.githubusercontent.com/manuelferjo/descargador-vod/main/iphone/descargar.py
   ```

5. Pruébalo con cualquier vídeo, cambiando el enlace:

   ```
   python descargar.py https://youtu.be/xxxxxxxx
   ```

   Si pone **Listo: 1 vídeo**, todo funciona. El archivo está en **Archivos → En mi iPhone → a-Shell → Descargas → _nuevo**.

## 2. Crear los dos Atajos (una sola vez)

El Atajo que lanza la descarga no espera a que a-Shell termine, así que se usan dos: **Descargar Vortexs** lanza la descarga y, al acabar, el descargador abre solo **Guardar Vortexs**, que lo pasa a Fotos.

### Atajo 1: "Descargar Vortexs"

1. En **Atajos**, pulsa **+** y ponle de nombre `Descargar Vortexs`.
2. Pulsa **ⓘ** (en la barra de abajo; si no la ves, baja el panel de acciones) y activa **Mostrar en hoja de compartir**. En la tarjeta "Recibir…" deja **Texto**, **URL** y **Páginas web de Safari**, y en "Si no hay datos de entrada" elige **Obtener portapapeles**.
3. Añade **Seleccionar en el menú** (busca `menú`) con las opciones `Vídeo` y `Solo audio`.
4. Debajo de **Vídeo**, una acción **Texto** con `video`. Debajo de **Solo audio**, otra **Texto** con `mp3`.
5. Debajo de **Terminar menú**, la acción de a-Shell **Execute Command** con este comando, **en una sola línea y sin pulsar Intro**:

   `python ~/Documents/descargar.py` (espacio) **Resultado del menú** (espacio) **Entrada de atajo**

   Las palabras en negrita son variables: se tocan en la fila de botones de encima del teclado.

### Atajo 2: "Guardar Vortexs"

Tiene que llamarse **exactamente** así.

1. **+** → nombre `Guardar Vortexs`.
2. **Obtener contenido de la carpeta** → **En mi iPhone → a-Shell → Descargas → _nuevo**.
3. **Guardar en álbum de fotos** (con **Contenido de la carpeta**).
4. a-Shell **Execute Command** con: `python ~/Documents/descargar.py archivar`

El audio no pasa por Fotos: se queda en **Archivos → a-Shell → Descargas**.

## 3. Uso diario

- En **YouTube**, **Instagram** o **Twitch**: botón **Compartir** → **Descargar Vortexs** → **Vídeo** o **Solo audio**.
- O copia el enlace y ejecuta el Atajo desde la app Atajos (lo coge del portapapeles).
- Los vídeos y las fotos van a **Fotos**. El audio queda en **Archivos → a-Shell → Descargas**.
- En un post de Instagram con varias fotos se guardan todas, y también los vídeos del carrusel.

Para elegir la calidad, en a-Shell puedes añadir al final `720`, `1440`, `2160` o `max` (por defecto, 1080p):

```
python descargar.py https://youtu.be/xxxxxxxx 720
```

## 4. Instagram en el iPhone

Instagram suele pedir **iniciar sesión** para descargar, y en el iPhone a-Shell no puede leer la sesión de Safari. Si los enlaces de Instagram fallan:

1. En un **ordenador** con **Firefox**, inicia sesión en Instagram.
2. Instala la extensión **"Get cookies.txt LOCALLY"** y, con Instagram abierto, exporta el archivo **cookies.txt**.
3. Pásalo al iPhone (AirDrop, Drive, correo a ti mismo…) y guárdalo en **Archivos → En mi iPhone → a-Shell** con el nombre exacto `cookies.txt`.

El descargador lo usará solo. **Ese archivo da acceso a tu cuenta: no lo compartas con nadie.** Cuando caduque (semanas o meses), repite los pasos.

Los perfiles enteros no se admiten: comparte cada post o reel.

## 5. Mantenerlo al día

YouTube e Instagram cambian a menudo. Si algo deja de funcionar, abre a-Shell y escribe:

```
python descargar.py actualizar
```

Si hay una versión nueva del propio descargador, repite el paso 4 del apartado 1 (la línea de `curl`).

## 6. Limitaciones

- Hay que tener **a-Shell** instalada; el Atajo la usa por detrás.
- Si a-Shell no puede usar FFmpeg en tu iPhone, el descargador lo detecta y baja formatos que no lo necesitan: el vídeo a veces llega como mucho a 720p y el audio sale en **M4A** en vez de MP3 (el iPhone lo reproduce igual).
- En YouTube puede faltar alguna calidad, porque en el iPhone no hay el motor de JavaScript que yt-dlp usa en los ordenadores.
- Descargas muy largas (VODs de horas) pueden cortarse si iOS cierra a-Shell en segundo plano: déjala abierta.

## 7. Pasárselo a otra persona

- **El Atajo:** en la app Atajos, mantén pulsado **Descargar Vortexs** → **Compartir** → **Copiar enlace de iCloud** y envíaselo. Así no tiene que crearlo a mano.
- **Esta guía:** pásale el enlace de esta página. Tendrá que hacer el apartado 1 (instalar a-Shell y el descargador).

## Uso responsable

Úsalo para tu propio contenido o material que tengas permiso para guardar. Descargar contenido con derechos de autor sin permiso va contra las normas de YouTube e Instagram y puede ser ilegal.
