# 🥋 TKCAP - Character Capture & Recognition

TKCAP es una herramienta en Python para **capturar fotogramas de partidas de juegos de lucha** y reconocer automáticamente el personaje que aparece en cada lado de la pantalla.

Usa **template matching** con OpenCV y referencias de imágenes preetiquetadas para identificar personajes, y permite una **validación manual** mediante una interfaz gráfica en Tkinter cuando el reconocimiento automático no está seguro.

-----

## 🚀 Características

  - **Un capítulo por combate**: el programa lee los capítulos del vídeo y analiza un fotograma de cada uno (inicio del capítulo más un desfase configurable).
  - **Recorte automático** de las zonas de interés (izquierda/derecha, o 2 contra 2) según la configuración del juego.
  - **Reconocimiento por plantillas** con OpenCV, en paralelo para varios capítulos a la vez.
  - **Ventana de inicio** para elegir juego, carpeta de vídeos y carpeta de resultados. Recuerda las últimas carpetas usadas.
  - **Ventana de progreso** con el avance por vídeo y por capítulo, el resumen del reconocimiento y un registro en vivo.
  - **Ventana de revisión** para los capítulos dudosos:
      - indica qué posición se está confirmando y marca la zona analizada sobre el fotograma;
      - propone los personajes más parecidos de las referencias y sugiere nombres al escribir;
      - permite mover el instante de captura (±0,5 s y ±2 s) y reconoce de nuevo al moverlo;
      - guarda el recorte confirmado como nueva referencia (opcional), de modo que el reconocimiento mejora con el uso.
  - **Filtro anti-falsos positivos** para descartar recortes vacíos o negros.
  - **Capítulos especiales**: permite escribir una descripción libre en lugar de los personajes.
  - **Configuración por juego**: perfiles con sus coordenadas y sus imágenes de referencia.

-----

## 📂 Estructura del proyecto

```
TKCAP/
│
├── config/
│   └── JuegoDeLucha*/            # Un perfil por juego
│       ├── config.json           # Coordenadas, carpetas de trabajo y desfase
│       └── personajes_ref/       # Referencias: una subcarpeta por personaje
│           └── NombrePersonaje/*.png
│
├── debug/       # Recortes temporales para validación (ignorado en Git)
├── frames/      # Frames extraídos (ignorado en Git)
├── logs/        # Registros de ejecución (ignorado en Git)
└── venv/        # Entorno virtual Python (ignorado en Git)
│
├── main.py               # Entrada principal del programa
├── config_loader.py      # Carga de archivos de configuración
├── identificador.py      # Lógica de identificación de personajes
├── interfaz_alias.py     # Ventana de revisión manual
├── ventana_inicio.py     # Ventana de inicio (juego y carpetas)
├── ventana_progreso.py   # Ventana de progreso
├── tema.py               # Estilo visual compartido por las ventanas
├── ui.py                 # Selector de carpetas antiguo (ya no lo usa main.py)
├── utils.py              # Funciones auxiliares y helpers
├── video_io.py           # Entrada/salida de vídeo y recortes
├── requirements.txt      # Dependencias del proyecto
├── tkchars.bat           # Lanzador rápido en Windows
└── ajustes_ui.json       # Últimas carpetas usadas (se crea solo; ignorado en Git)
```

-----

## 🛠 Instalación

1.  Clona este repositorio:

    ```bash
    git clone https://github.com/usuario/tkcap.git
    cd tkcap
    ```

2.  Crea y activa un entorno virtual:

    ```bash
    python -m venv venv
    .\venv\Scripts\activate   # En Windows
    # o source venv/bin/activate  # En Linux/Mac
    ```

3.  Instala las dependencias:

    ```bash
    pip install -r requirements.txt
    ```

4.  Instala **FFmpeg** y comprueba que `ffmpeg` y `ffprobe` están en el `PATH`. Se usan para leer los capítulos de los vídeos y extraer los fotogramas, así que el programa no funciona sin ellos.

      * [Descargas de FFmpeg](https://ffmpeg.org/download.html)

5.  En Linux, Tkinter puede no venir con Python. Si falla al importarlo, instala el paquete del sistema (por ejemplo `sudo apt install python3-tk`).

-----

## ▶️ Uso

Hay dos formas de ejecutar el programa:

1.  **Usando el archivo `main.py`**
      * Asegúrate de haber activado el entorno virtual.
      * Ejecuta el script principal:
        ```bash
        python main.py
        ```
2.  **Usando el lanzador `tkchars.bat`** (solo en Windows)
      * Simplemente ejecuta el archivo .bat. Este script se encargará de activar el entorno virtual y lanzar el programa.

En ambos casos:

  * Se abre la **ventana de inicio**. Elige el **juego**, la **carpeta que contiene los vídeos** y la **carpeta donde se guardarán los resultados**, y pulsa *Empezar*.
  * Se abre la **ventana de progreso** y el programa procesa los vídeos uno a uno. Puedes detenerlo tras el vídeo en curso con *Detener tras este vídeo*.
  * Si algún personaje no se reconoce con seguridad, se abre la **ventana de revisión**. Escribe o elige el nombre y confirma con `Enter`. `Esc` omite el personaje, y `Ctrl` + `←` / `→` mueve el instante de captura 0,5 s.
  * Al terminar cada vídeo se escribe un archivo `<nombre>_resultados.txt` en la carpeta de resultados, con una línea por capítulo y en orden cronológico, por ejemplo `12:34 Ryu Vs. Ken`.

**Requisitos de los vídeos:** deben tener **capítulos** incrustados (se leen con `ffprobe`) y estar en formato `.mp4`, `.mkv`, `.avi` o `.mov`. Un vídeo sin capítulos no genera resultados.

Opcionalmente, la variable de entorno `TKCAP_MAX_WORKERS` fija cuántos capítulos se reconocen en paralelo (por defecto, hasta 4).

-----

## ⚙️ Configuración

Cada juego tiene su `config.json` dentro de `config/<Juego>/` con:

  * `coordenadas`: las zonas a recortar, cada una como `[x1, x2, y1, y2]` en píxeles del fotograma. Se admiten dos formatos:
      * **2 jugadores**: claves `izquierda` y `derecha`.
      * **2 contra 2**: claves `izquierda_superior`, `izquierda_inferior`, `derecha_superior` y `derecha_inferior`.
  * `carpeta_frames`: carpeta donde se guardan los fotogramas extraídos.
  * `carpeta_debug`: carpeta donde se guardan los recortes temporales.
  * `offset_segundos`: segundos que se suman al inicio de cada capítulo para elegir el fotograma a analizar.

Las referencias están en `config/<Juego>/personajes_ref/`, con **una subcarpeta por personaje** (el nombre de la carpeta es el nombre del personaje) y varias imágenes `.png`, `.jpg` o `.jpeg` dentro. Puedes añadir imágenes a mano para mejorar la precisión, y las confirmadas en la ventana de revisión se añaden solas.

-----

## 📦 Dependencias principales

  * `numpy`
  * `opencv-python`
  * `pillow`
  * Tkinter (incluido con Python)
  * FFmpeg y ffprobe (programas externos, ver Instalación)

Las librerías Python se instalan con:

```bash
pip install -r requirements.txt
```

-----

## 📄 Licencia

Este proyecto está bajo la **Licencia MIT**. Puedes ver el texto completo en el archivo [`LICENSE.md`](./LICENSE.md) o a continuación.

**MIT License**

Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
