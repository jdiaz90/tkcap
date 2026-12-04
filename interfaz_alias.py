import os
import tkinter as tk
from tkinter import ttk

import cv2
from PIL import Image, ImageTk

import tema
from video_io import extraer_frame, recortar_imagen

# Clave de posición -> (lado, fila). La clave sale del nombre del PNG de debug.
POSICIONES = {
    "izquierda": ("Izquierda", None),
    "derecha": ("Derecha", None),
    "izq_sup": ("Izquierda", "arriba"),
    "izq_inf": ("Izquierda", "abajo"),
    "der_sup": ("Derecha", "arriba"),
    "der_inf": ("Derecha", "abajo"),
}
FRAME_MAX = (620, 349)
CROP_MAX = (300, 190)
ESPERA_RECONOCIDO_MS = 800


def _formatear_tiempo(t):
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def lanzar_interfaz(detalle_detectado, sugerencia, frame_path, img_debug_path,
                    video_nombre, capitulo_idx, ruta_perfil,
                    start_time, video_path, coords, identificador):
    """
    Ventana de revisión de un personaje. Devuelve (alias, guardar).

    - Marca sobre el fotograma la zona que se analiza y rotula el lado/posición.
    - Ofrece los personajes más parecidos de las referencias.
    - Permite mover el instante de captura; si al moverlo se reconoce el
      personaje, la ventana se cierra con ese nombre y guardar=False.
    """
    resultado = {"alias": None, "guardar": True}
    tiempo = [float(start_time)]
    estado = {"candidatos": [], "cerrando": False, "foto_frame": None, "foto_crop": None}

    # img_debug_path es "<idx>_<lado>.png": de ahí sale la posición que se pregunta.
    clave_lado = os.path.splitext(os.path.basename(img_debug_path))[0].split("_", 1)[-1]
    lado_txt, fila_txt = POSICIONES.get(clave_lado, (clave_lado, None))
    color_lado = tema.IZQ if clave_lado.startswith("izq") else tema.DER
    texto_pos = f"{lado_txt}, {fila_txt}" if fila_txt else lado_txt

    todos = sorted(identificador.referencias.keys(), key=str.lower)

    win = tk.Toplevel()
    tema.aplicar(win)
    win.title(f"Confirmar personaje - {video_nombre} (capítulo {capitulo_idx})")
    win.geometry("1000x700")
    win.minsize(960, 660)

    # ---------- Cabecera ----------
    cab = ttk.Frame(win, style="Panel.TFrame", padding=(20, 14))
    cab.pack(fill="x")
    ttk.Label(cab, text=video_nombre, style="PanelTitulo.TLabel").pack(side="left")
    ttk.Label(cab, text=f"Capítulo {capitulo_idx}", style="PanelTenue.TLabel").pack(
        side="left", padx=(14, 0))
    tk.Label(cab, text=texto_pos, bg=color_lado, fg="#0b0f14",
             font=(tema.FUENTE, 12, "bold"), padx=14, pady=4).pack(side="right")

    # ---------- Pie (se empaqueta antes que el cuerpo para quedar abajo) ----------
    pie = ttk.Frame(win, style="Panel.TFrame", padding=(20, 14))
    pie.pack(fill="x", side="bottom")
    pie.columnconfigure(0, weight=1)

    # ---------- Cuerpo ----------
    cuerpo = ttk.Frame(win, padding=(20, 16))
    cuerpo.pack(fill="both", expand=True)

    col_frame = ttk.Frame(cuerpo)
    col_frame.grid(row=0, column=0, sticky="n")
    canvas = tk.Canvas(col_frame, width=FRAME_MAX[0], height=FRAME_MAX[1],
                       bg="#000000", highlightthickness=0)
    canvas.pack()

    barra = ttk.Frame(col_frame)
    barra.pack(fill="x", pady=(10, 0))
    label_tiempo = ttk.Label(barra, anchor="center", font=(tema.FUENTE, 11))

    col_info = ttk.Frame(cuerpo, padding=(22, 0, 0, 0))
    col_info.grid(row=0, column=1, sticky="n")

    ttk.Label(col_info, text="Zona analizada", style="Tenue.TLabel").pack(anchor="w")
    label_crop = tk.Label(col_info, bg=tema.PANEL, padx=8, pady=8,
                          highlightthickness=2, highlightbackground=color_lado)
    label_crop.pack(fill="x", pady=(4, 4))
    ttk.Label(col_info, text=detalle_detectado, style="Tenue.TLabel").pack(anchor="w")

    ttk.Label(col_info, text="Más parecidos en tus referencias").pack(anchor="w", pady=(18, 4))
    frame_cand = ttk.Frame(col_info)
    frame_cand.pack(fill="x")

    # ---------- Pie: nombre y acciones ----------
    ttk.Label(pie, text="Nombre del personaje", style="PanelTenue.TLabel").grid(
        row=0, column=0, sticky="w")
    var_alias = tk.StringVar(value="" if sugerencia in (None, "", "?") else sugerencia)
    entrada = ttk.Entry(pie, textvariable=var_alias, font=(tema.FUENTE, 13))
    entrada.grid(row=1, column=0, sticky="ew", pady=(4, 6))
    var_guardar = tk.BooleanVar(value=True)
    ttk.Checkbutton(pie, text="Guardar este recorte como referencia",
                    variable=var_guardar).grid(row=1, column=1, padx=(16, 0))

    fr_coinc = ttk.Frame(pie, style="Panel.TFrame")
    fr_coinc.grid(row=2, column=0, columnspan=2, sticky="w")

    aviso = ttk.Label(pie, text="", style="Aviso.TLabel")
    aviso.grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))

    acciones = ttk.Frame(pie, style="Panel.TFrame")
    acciones.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(8, 0))

    # ---------- Lógica ----------
    def avisar(texto, color=tema.AVISO):
        aviso.configure(text=texto, foreground=color)

    def cerrar(alias, guardar):
        if estado["cerrando"]:
            return
        estado["cerrando"] = True
        resultado["alias"] = alias
        resultado["guardar"] = guardar
        win.destroy()

    def elegir(nombre):
        var_alias.set(nombre)
        entrada.focus_set()
        entrada.icursor("end")

    def confirmar(_evento=None):
        alias = var_alias.get().strip()
        if not alias:
            avisar("Escribe un nombre o elige uno de los parecidos. También puedes omitir.")
            return
        cerrar(alias, var_guardar.get())

    def omitir(_evento=None):
        cerrar("DESCONOCIDO", True)

    def capitulo_especial():
        alias = var_alias.get().strip()
        if not alias:
            avisar("Escribe una descripción en el campo de nombre para el capítulo especial.")
            return
        cerrar(f"__CAPITULO_ESPECIAL__:{alias}", True)

    def actualizar_coincidencias(*_):
        for w in fr_coinc.winfo_children():
            w.destroy()
        txt = var_alias.get().strip().lower()
        if not txt:
            return
        coinc = [n for n in todos if txt in n.lower() and n.lower() != txt][:6]
        for n in coinc:
            ttk.Button(fr_coinc, text=n, style="Chip.TButton",
                       command=lambda n=n: elegir(n)).pack(side="left", padx=(0, 6))

    def actualizar_candidatos(recorte):
        for w in frame_cand.winfo_children():
            w.destroy()
        estado["candidatos"] = identificador.mejores(recorte, 4) if recorte is not None else []
        if not estado["candidatos"]:
            ttk.Label(frame_cand, text="Ninguna referencia se le parece.",
                      style="Tenue.TLabel").pack(anchor="w")
            return
        for nombre, score in estado["candidatos"]:
            ttk.Button(frame_cand, text=f"{nombre}    {score * 100:.0f} %",
                       style="Chip.TButton",
                       command=lambda n=nombre: elegir(n)).pack(fill="x", pady=2)

    def dibujar_frame(frame):
        canvas.delete("all")
        if frame is None:
            canvas.configure(width=FRAME_MAX[0], height=FRAME_MAX[1])
            canvas.create_text(FRAME_MAX[0] // 2, FRAME_MAX[1] // 2,
                               text="Sin imagen en este instante", fill=tema.TENUE)
            return
        alto, ancho = frame.shape[:2]
        esc = min(FRAME_MAX[0] / ancho, FRAME_MAX[1] / alto)
        w, h = max(1, int(ancho * esc)), max(1, int(alto * esc))
        img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).resize((w, h), Image.LANCZOS)
        estado["foto_frame"] = ImageTk.PhotoImage(img)
        canvas.configure(width=w, height=h)
        canvas.create_image(0, 0, anchor="nw", image=estado["foto_frame"])
        x1, x2, y1, y2 = map(int, coords)
        canvas.create_rectangle(x1 * esc, y1 * esc, x2 * esc, y2 * esc,
                                outline=color_lado, width=3)

    def dibujar_recorte(recorte):
        if recorte is None:
            label_crop.configure(image="", text="Zona fuera del fotograma", fg=tema.TENUE)
            return
        alto, ancho = recorte.shape[:2]
        esc = min(CROP_MAX[0] / ancho, CROP_MAX[1] / alto, 2.0)
        w, h = max(1, int(ancho * esc)), max(1, int(alto * esc))
        img = Image.fromarray(cv2.cvtColor(recorte, cv2.COLOR_BGR2RGB)).resize((w, h), Image.LANCZOS)
        estado["foto_crop"] = ImageTk.PhotoImage(img)
        label_crop.configure(image=estado["foto_crop"], text="")

    def refrescar(extraer=True):
        label_tiempo.configure(text=f"Instante {_formatear_tiempo(tiempo[0])}")
        if extraer and not extraer_frame(video_path, tiempo[0], frame_path, log=None):
            estado["candidatos"] = []
            dibujar_frame(None)
            dibujar_recorte(None)
            avisar("No se pudo extraer el fotograma en ese instante.")
            return

        frame = cv2.imread(frame_path)
        recorte = recortar_imagen(frame, coords)
        if recorte is not None:
            cv2.imwrite(img_debug_path, recorte)  # main.py guarda desde este archivo
        dibujar_frame(frame)
        dibujar_recorte(recorte)
        actualizar_candidatos(recorte)
        avisar("")

    def mover(delta):
        if estado["cerrando"]:
            return
        tiempo[0] = max(0.0, tiempo[0] + delta)
        refrescar(extraer=True)
        cand = estado["candidatos"]
        if cand and cand[0][1] >= identificador.umbral:
            nombre, score = cand[0]
            estado["cerrando"] = True  # bloquea más entradas mientras se muestra el aviso
            resultado["alias"] = nombre
            resultado["guardar"] = False
            var_alias.set(nombre)
            avisar(f"Reconocido: {nombre} ({score * 100:.0f} %). Continuando…", tema.OK)
            win.after(ESPERA_RECONOCIDO_MS, win.destroy)

    # ---------- Controles de tiempo ----------
    for texto, delta in (("−2 s", -2), ("−0,5 s", -0.5)):
        ttk.Button(barra, text=texto, command=lambda d=delta: mover(d)).pack(side="left", padx=(0, 6))
    for texto, delta in (("+2 s", 2), ("+0,5 s", 0.5)):
        ttk.Button(barra, text=texto, command=lambda d=delta: mover(d)).pack(side="right", padx=(6, 0))
    label_tiempo.pack(side="left", fill="x", expand=True)

    # ---------- Acciones ----------
    ttk.Button(acciones, text="Confirmar", style="Primario.TButton",
               command=confirmar).pack(side="left")
    ttk.Button(acciones, text="Omitir", command=omitir).pack(side="left", padx=(10, 0))
    ttk.Button(acciones, text="Capítulo especial",
               command=capitulo_especial).pack(side="left", padx=(10, 0))
    ttk.Label(acciones, text="Enter confirma. Esc omite. Ctrl + ← → mueve 0,5 s.",
              style="PanelTenue.TLabel").pack(side="right")

    var_alias.trace_add("write", actualizar_coincidencias)
    win.bind("<Return>", confirmar)
    win.bind("<Escape>", omitir)
    win.bind("<Control-Left>", lambda e: mover(-0.5))
    win.bind("<Control-Right>", lambda e: mover(0.5))
    win.protocol("WM_DELETE_WINDOW", omitir)

    # El frame inicial ya lo extrajo el flujo principal: no repetir FFmpeg.
    refrescar(extraer=False)
    actualizar_coincidencias()

    # La raíz está oculta: asegurar que la ventana aparece delante y con foco.
    win.lift()
    win.attributes("-topmost", True)
    win.after(300, lambda: win.attributes("-topmost", False) if win.winfo_exists() else None)
    entrada.focus_force()

    win.wait_window()
    return resultado["alias"], resultado["guardar"]
