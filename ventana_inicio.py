"""Ventana de inicio: elige juego, carpeta de vídeos y carpeta de resultados."""
import json
import os
import tkinter as tk
from tkinter import filedialog, ttk

import tema

FICHERO_AJUSTES = "ajustes_ui.json"
EXTENSIONES_VIDEO = (".mp4", ".mkv", ".avi", ".mov")


def _leer_ajustes():
    try:
        with open(FICHERO_AJUSTES, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _guardar_ajustes(datos):
    try:
        with open(FICHERO_AJUSTES, "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def _resumen_perfil(ruta_perfil):
    """Texto corto con el modo del perfil y cuántos personajes tiene."""
    try:
        with open(os.path.join(ruta_perfil, "config.json"), "r", encoding="utf-8") as f:
            coord = json.load(f).get("coordenadas", {})
    except (OSError, ValueError):
        return "No se pudo leer config.json de este perfil."

    modo = "4 personajes (2 contra 2)" if "izquierda_superior" in coord else "2 jugadores"
    ref = os.path.join(ruta_perfil, "personajes_ref")
    n = 0
    if os.path.isdir(ref):
        n = sum(1 for e in os.scandir(ref) if e.is_dir())
    return f"{modo}. {n} personajes con imágenes de referencia."


def _contar_videos(carpeta):
    try:
        return sum(1 for v in os.listdir(carpeta) if v.lower().endswith(EXTENSIONES_VIDEO))
    except OSError:
        return 0


def pedir_configuracion(config_dir="config"):
    """
    Muestra la ventana de inicio. Devuelve
    {"juego": str, "videos": str, "resultados": str} o None si se cancela.

    La ventana no se destruye al empezar, solo se oculta: sigue siendo la raíz
    de Tk y las ventanas de revisión posteriores cuelgan de ella.
    """
    juegos = []
    if os.path.isdir(config_dir):
        juegos = sorted(
            d for d in os.listdir(config_dir)
            if os.path.isdir(os.path.join(config_dir, d))
        )

    ajustes = _leer_ajustes()
    root = tk.Tk()
    root.title("TKCAP")
    root.resizable(False, False)
    tema.aplicar(root)

    salida = {"valor": None}
    var_juego = tk.StringVar(value=ajustes.get("juego", juegos[0] if juegos else ""))
    if juegos and var_juego.get() not in juegos:
        var_juego.set(juegos[0])
    var_videos = tk.StringVar(value=ajustes.get("videos", ""))
    var_resultados = tk.StringVar(value=ajustes.get("resultados", ""))
    var_resumen = tk.StringVar()
    var_estado = tk.StringVar()

    marco = ttk.Frame(root, padding=(32, 28, 32, 24))
    marco.pack(fill="both", expand=True)
    marco.columnconfigure(0, weight=1)

    ttk.Label(marco, text="TKCAP", style="Titulo.TLabel").grid(row=0, column=0, columnspan=2, sticky="w")
    ttk.Label(
        marco, text="Detecta los personajes de cada capítulo de tus vídeos.",
        style="Subtitulo.TLabel",
    ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(2, 22))

    # --- Juego ---
    ttk.Label(marco, text="Juego").grid(row=2, column=0, sticky="w")
    combo = ttk.Combobox(marco, textvariable=var_juego, values=juegos,
                         state="readonly", width=44, font=(tema.FUENTE, 11))
    combo.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(4, 2))
    ttk.Label(marco, textvariable=var_resumen, style="Tenue.TLabel").grid(
        row=4, column=0, columnspan=2, sticky="w", pady=(0, 18))

    # --- Carpetas ---
    def fila_carpeta(fila, titulo, variable, titulo_dialogo):
        ttk.Label(marco, text=titulo).grid(row=fila, column=0, sticky="w")
        ttk.Entry(marco, textvariable=variable, width=46).grid(
            row=fila + 1, column=0, sticky="ew", pady=(4, 14))

        def elegir():
            inicial = variable.get() if os.path.isdir(variable.get()) else os.getcwd()
            ruta = filedialog.askdirectory(title=titulo_dialogo, initialdir=inicial, parent=root)
            if ruta:
                variable.set(ruta)

        ttk.Button(marco, text="Elegir…", command=elegir).grid(
            row=fila + 1, column=1, padx=(8, 0), pady=(4, 14))

    fila_carpeta(5, "Carpeta de vídeos", var_videos, "Selecciona la carpeta de vídeos")
    fila_carpeta(7, "Carpeta de resultados", var_resultados, "Selecciona la carpeta de resultados")

    ttk.Label(marco, textvariable=var_estado, style="Tenue.TLabel").grid(
        row=9, column=0, columnspan=2, sticky="w", pady=(0, 18))

    # --- Acciones ---
    botones = ttk.Frame(marco)
    botones.grid(row=10, column=0, columnspan=2, sticky="e")

    def cancelar():
        root.destroy()

    def empezar():
        datos = {
            "juego": var_juego.get(),
            "videos": var_videos.get().strip(),
            "resultados": var_resultados.get().strip(),
        }
        try:
            os.makedirs(datos["resultados"], exist_ok=True)
        except OSError:
            var_estado.set("No se puede crear la carpeta de resultados.")
            return
        _guardar_ajustes(datos)
        salida["valor"] = datos
        root.withdraw()
        root.quit()

    ttk.Button(botones, text="Cancelar", command=cancelar).pack(side="left", padx=(0, 8))
    boton_empezar = ttk.Button(botones, text="Empezar", style="Primario.TButton", command=empezar)
    boton_empezar.pack(side="left")

    def validar(*_):
        if juegos and var_juego.get():
            var_resumen.set(_resumen_perfil(os.path.join(config_dir, var_juego.get())))
        else:
            var_resumen.set(f"No hay perfiles en '{config_dir}'.")

        videos = var_videos.get().strip()
        resultados = var_resultados.get().strip()
        n = _contar_videos(videos) if os.path.isdir(videos) else 0

        if not juegos:
            var_estado.set("Añade un perfil de juego a la carpeta config para continuar.")
            listo = False
        elif not os.path.isdir(videos):
            var_estado.set("Elige la carpeta donde están los vídeos.")
            listo = False
        elif n == 0:
            var_estado.set("No hay vídeos (.mp4, .mkv, .avi, .mov) en esa carpeta.")
            listo = False
        elif not resultados:
            var_estado.set(f"{n} vídeo(s) encontrados. Elige dónde guardar los resultados.")
            listo = False
        else:
            var_estado.set(f"{n} vídeo(s) listos para procesar.")
            listo = True
        boton_empezar.state(["!disabled"] if listo else ["disabled"])

    for v in (var_juego, var_videos, var_resultados):
        v.trace_add("write", validar)
    validar()

    root.bind("<Return>", lambda e: empezar() if "disabled" not in boton_empezar.state() else None)
    root.bind("<Escape>", lambda e: cancelar())
    root.protocol("WM_DELETE_WINDOW", cancelar)

    root.update_idletasks()
    x = (root.winfo_screenwidth() - root.winfo_reqwidth()) // 2
    y = (root.winfo_screenheight() - root.winfo_reqheight()) // 3
    root.geometry(f"+{x}+{y}")

    root.mainloop()
    return salida["valor"]
