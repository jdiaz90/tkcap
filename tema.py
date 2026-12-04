"""Tema oscuro compartido por las ventanas de TKCAP (lanzador y revisión)."""
from tkinter import ttk

FUENTE = "Segoe UI"

BG = "#14171c"        # fondo de ventana
PANEL = "#1c2027"     # cabeceras y pies
CONTROL = "#2b313b"   # botones y campos
BORDE = "#3a4150"
TEXTO = "#e8eaed"
TENUE = "#8b93a1"

IZQ = "#4da3ff"       # lado izquierdo de la pantalla del juego
DER = "#ff9f43"       # lado derecho
OK = "#3ddc97"
AVISO = "#ffd166"


def aplicar(widget):
    """Configura ttk con el tema de la app. Se puede llamar varias veces."""
    widget.configure(bg=BG)
    s = ttk.Style(widget)
    s.theme_use("clam")

    s.configure(".", background=BG, foreground=TEXTO, font=(FUENTE, 10))
    s.configure("TFrame", background=BG)
    s.configure("Panel.TFrame", background=PANEL)
    s.configure("TLabel", background=BG, foreground=TEXTO)
    s.configure("Tenue.TLabel", foreground=TENUE)
    s.configure("Panel.TLabel", background=PANEL)
    s.configure("PanelTenue.TLabel", background=PANEL, foreground=TENUE)
    s.configure("PanelTitulo.TLabel", background=PANEL, font=(FUENTE, 13, "bold"))
    s.configure("Titulo.TLabel", font=(FUENTE, 22, "bold"))
    s.configure("Subtitulo.TLabel", foreground=TENUE, font=(FUENTE, 11))
    s.configure("Aviso.TLabel", background=PANEL, foreground=AVISO)

    s.configure("TButton", background=CONTROL, foreground=TEXTO, borderwidth=0,
                padding=(12, 7), focusthickness=0, focuscolor=CONTROL)
    s.map("TButton",
          background=[("active", BORDE), ("disabled", PANEL)],
          foreground=[("disabled", TENUE)])

    s.configure("Primario.TButton", background=OK, foreground="#0b1a12",
                font=(FUENTE, 10, "bold"), padding=(18, 8))
    s.map("Primario.TButton",
          background=[("active", "#63e8b0"), ("disabled", CONTROL)],
          foreground=[("disabled", TENUE)])

    s.configure("Chip.TButton", anchor="w", padding=(10, 6))

    s.configure("TEntry", fieldbackground=CONTROL, foreground=TEXTO,
                insertcolor=TEXTO, bordercolor=BORDE, lightcolor=CONTROL,
                darkcolor=CONTROL, padding=7)
    s.configure("TCombobox", fieldbackground=CONTROL, background=CONTROL,
                foreground=TEXTO, arrowcolor=TEXTO, bordercolor=BORDE,
                lightcolor=CONTROL, darkcolor=CONTROL, padding=7)
    s.map("TCombobox",
          fieldbackground=[("readonly", CONTROL)],
          foreground=[("readonly", TEXTO)],
          selectbackground=[("readonly", CONTROL)],
          selectforeground=[("readonly", TEXTO)])
    s.configure("Horizontal.TProgressbar", troughcolor=CONTROL, background=OK,
                bordercolor=BG, lightcolor=OK, darkcolor=OK, thickness=10)
    s.configure("Vertical.TScrollbar", background=CONTROL, troughcolor=PANEL,
                bordercolor=PANEL, arrowcolor=TEXTO)
    s.configure("TCheckbutton", background=PANEL, foreground=TEXTO)
    s.map("TCheckbutton", background=[("active", PANEL)])

    widget.option_add("*TCombobox*Listbox.background", CONTROL)
    widget.option_add("*TCombobox*Listbox.foreground", TEXTO)
    widget.option_add("*TCombobox*Listbox.selectBackground", BORDE)
