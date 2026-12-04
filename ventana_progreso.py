"""
Ventana de progreso de TKCAP.

Regla de hilos: todos los métodos públicos se llaman desde el hilo principal.
Los hilos de trabajo no tocan Tk; solo escriben en el logging, y el manejador
de esta ventana deja los mensajes en una cola que `refrescar()` vuelca.
"""
import logging
import queue
import tkinter as tk
from tkinter import ttk

import tema

MAX_LINEAS_LOG = 400


class _ManejadorCola(logging.Handler):
    """Copia los mensajes de logging (nivel INFO o más) a una cola segura entre hilos."""

    def __init__(self, cola):
        super().__init__(level=logging.INFO)
        self.cola = cola
        self.setFormatter(logging.Formatter("%(asctime)s  %(message)s", "%H:%M:%S"))

    def emit(self, record):
        try:
            self.cola.put_nowait((record.levelno, self.format(record)))
        except Exception:
            self.handleError(record)


class VentanaProgreso:
    def __init__(self, total_videos):
        self.total_videos = max(1, total_videos)
        self.cancelado = False
        self._indice = 0
        self._terminado = False

        self._cola = queue.SimpleQueue()
        self._manejador = _ManejadorCola(self._cola)
        logging.getLogger().addHandler(self._manejador)

        self.win = win = tk.Toplevel()
        tema.aplicar(win)
        win.title("TKCAP - Progreso")
        win.geometry("700x580+40+40")
        win.minsize(620, 480)
        win.protocol("WM_DELETE_WINDOW", self._intento_cerrar)

        # Cabecera
        cab = ttk.Frame(win, style="Panel.TFrame", padding=(20, 14))
        cab.pack(fill="x")
        self.cab_nombre = ttk.Label(cab, text="Preparando…", style="PanelTitulo.TLabel")
        self.cab_nombre.pack(side="left")
        self.cab_idx = ttk.Label(cab, text=f"Vídeo 0 de {self.total_videos}",
                                 style="PanelTenue.TLabel")
        self.cab_idx.pack(side="right")

        # Pie (antes que el cuerpo para quedar abajo)
        pie = ttk.Frame(win, style="Panel.TFrame", padding=(20, 12))
        pie.pack(fill="x", side="bottom")
        self.btn_cerrar = ttk.Button(pie, text="Cerrar", command=win.destroy, state="disabled")
        self.btn_cerrar.pack(side="right")
        self.btn_detener = ttk.Button(pie, text="Detener tras este vídeo", command=self._detener)
        self.btn_detener.pack(side="right", padx=(0, 10))

        # Cuerpo
        cuerpo = ttk.Frame(win, padding=(20, 16))
        cuerpo.pack(fill="both", expand=True)

        self.fase = ttk.Label(cuerpo, text="", font=(tema.FUENTE, 12, "bold"))
        self.fase.pack(anchor="w")
        self.barra = ttk.Progressbar(cuerpo, mode="determinate")
        self.barra.pack(fill="x", pady=(8, 4))
        self.barra_texto = ttk.Label(cuerpo, text="", style="Tenue.TLabel")
        self.barra_texto.pack(anchor="w")
        self.stats = ttk.Label(cuerpo, text="", wraplength=640)
        self.stats.pack(anchor="w", pady=(10, 0))

        ttk.Label(cuerpo, text="Vídeos completados", style="Tenue.TLabel").pack(
            anchor="w", pady=(16, 4))
        self.barra_videos = ttk.Progressbar(cuerpo, mode="determinate",
                                            maximum=self.total_videos)
        self.barra_videos.pack(fill="x")

        ttk.Label(cuerpo, text="Registro", style="Tenue.TLabel").pack(anchor="w", pady=(16, 4))
        marco_log = ttk.Frame(cuerpo)
        marco_log.pack(fill="both", expand=True)
        self.texto = tk.Text(marco_log, height=10, bg=tema.PANEL, fg=tema.TEXTO,
                             relief="flat", highlightthickness=0, wrap="word",
                             font=("Consolas", 9), state="disabled", padx=10, pady=8)
        scroll = ttk.Scrollbar(marco_log, command=self.texto.yview)
        self.texto.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.texto.pack(side="left", fill="both", expand=True)
        self.texto.tag_configure("warn", foreground=tema.AVISO)
        self.texto.tag_configure("err", foreground="#ff6b6b")

        self.refrescar()

    # ---------- Estado, llamado desde el flujo principal ----------
    def iniciar_video(self, indice, nombre):
        self._indice = indice
        self.cab_idx.configure(text=f"Vídeo {indice} de {self.total_videos}")
        self.cab_nombre.configure(text=nombre)
        self.barra_videos.configure(value=indice - 1)
        self.fase.configure(text="Leyendo los capítulos del vídeo…")
        self._barra(0, 0, "")
        self.stats.configure(text="")
        self.refrescar()

    def auto(self, hechos, total):
        self.fase.configure(text="Reconocimiento automático")
        self._barra(hechos, total, f"{hechos} de {total} capítulos")

    def fin_auto(self, total, resueltos, pendientes):
        sin_fotograma = max(0, total - resueltos - pendientes)
        texto = f"{resueltos} capítulos resueltos sin ayuda, {pendientes} por revisar."
        if sin_fotograma:
            texto += f" {sin_fotograma} sin fotograma extraíble."
        self.stats.configure(text=texto)
        self.refrescar()

    def revision(self, actual, total, capitulo):
        self.fase.configure(text=f"Revisión manual: capítulo {capitulo}")
        self._barra(actual - 1, total, f"Revisando {actual} de {total}")
        self.refrescar()

    def video_terminado(self, n_resultados):
        self.barra_videos.configure(value=self._indice)
        self.fase.configure(text="Vídeo terminado")
        total = self.barra["maximum"]
        self.barra.configure(value=total)
        if n_resultados:
            self.barra_texto.configure(text=f"{n_resultados} resultados guardados.")
        else:
            self.barra_texto.configure(
                text="No se generaron resultados (¿el vídeo tiene capítulos?).")
        self.refrescar()

    def finalizar(self):
        """Marca el fin del proceso y espera a que la persona cierre la ventana."""
        self._terminado = True
        self.fase.configure(text="Proceso detenido" if self.cancelado else "Proceso terminado")
        self.btn_detener.configure(state="disabled")
        self.btn_cerrar.configure(state="normal")
        self.win.protocol("WM_DELETE_WINDOW", self.win.destroy)
        self.refrescar()
        try:
            self.win.wait_window()
        except tk.TclError:
            pass
        logging.getLogger().removeHandler(self._manejador)

    # ---------- Interno ----------
    def _barra(self, valor, total, texto):
        self.barra.configure(maximum=max(1, total), value=valor)
        self.barra_texto.configure(text=texto)

    def _detener(self):
        self.cancelado = True
        self.btn_detener.configure(state="disabled", text="Deteniendo…")
        self.fase.configure(text="Se detendrá al terminar este vídeo")

    def _intento_cerrar(self):
        if not self._terminado:
            self.stats.configure(
                text="Aún se está procesando. Usa «Detener tras este vídeo» si quieres parar.")

    def _volcar_log(self):
        hubo = False
        try:
            while True:
                nivel, linea = self._cola.get_nowait()
                if not hubo:
                    self.texto.configure(state="normal")
                    hubo = True
                etiqueta = "err" if nivel >= logging.ERROR else "warn" if nivel >= logging.WARNING else ""
                self.texto.insert("end", linea + "\n", etiqueta or ())
        except queue.Empty:
            pass
        if hubo:
            n = int(self.texto.index("end-1c").split(".")[0])
            if n > MAX_LINEAS_LOG:
                self.texto.delete("1.0", f"{n - MAX_LINEAS_LOG + 1}.0")
            self.texto.see("end")
            self.texto.configure(state="disabled")

    def refrescar(self):
        """Vuelca el registro y deja que Tk repinte. Solo desde el hilo principal."""
        try:
            self._volcar_log()
            self.win.update()
        except tk.TclError:
            pass
