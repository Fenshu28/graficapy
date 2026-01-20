import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class GraficadorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Graficador Paramétrico 3D")
        self.root.geometry("1150x800")

        # Configuración de estilo
        style = ttk.Style()
        style.theme_use('clam')

        # Definición de Presets (Formas Predefinidas)
        self.presets = {
            "Toro (Donut)": {
                "x": "(R + r * np.cos(u)) * np.cos(v)",
                "y": "(R + r * np.cos(u)) * np.sin(v)",
                "z": "r * np.sin(u)",
                "u_range": (0, 2 * np.pi),
                "v_range": (0, 2 * np.pi),
                "desc": "Superficie de revolución generada al girar un círculo."
            },
            "Esfera": {
                "x": "R * np.sin(u) * np.cos(v)",
                "y": "R * np.sin(u) * np.sin(v)",
                "z": "R * np.cos(u)",
                "u_range": (0, np.pi),
                "v_range": (0, 2 * np.pi),
                "desc": "Superficie perfectamente redonda."
            },
            "Cinta de Möbius": {
                "x": "(R + (v/2) * np.cos(u/2)) * np.cos(u)",
                "y": "(R + (v/2) * np.cos(u/2)) * np.sin(u)",
                "z": "(v/2) * np.sin(u/2)",
                "u_range": (0, 2 * np.pi),
                "v_range": (-1, 1), # v actúa como el ancho de la cinta aquí
                "desc": "Superficie con una sola cara y un solo borde. Parámetro 'v' es el ancho (-1 a 1)."
            },
            "Botella de Klein (Figura 8)": {
                "x": "(R + np.cos(u/2) * np.sin(v) - np.sin(u/2) * np.sin(2*v)) * np.cos(u)",
                "y": "(R + np.cos(u/2) * np.sin(v) - np.sin(u/2) * np.sin(2*v)) * np.sin(u)",
                "z": "np.sin(u/2) * np.sin(v) + np.cos(u/2) * np.sin(2*v)",
                "u_range": (0, 2 * np.pi),
                "v_range": (0, 2 * np.pi),
                "desc": "Superficie no orientable (como Möbius) pero cerrada."
            },
            "Cilindro": {
                "x": "R * np.cos(u)",
                "y": "R * np.sin(u)",
                "z": "v",
                "u_range": (0, 2 * np.pi),
                "v_range": (-2, 2), # v es la altura
                "desc": "Tubo recto."
            },
            "Cono": {
                "x": "v * np.cos(u)",
                "y": "v * np.sin(u)",
                "z": "v",
                "u_range": (0, 2 * np.pi),
                "v_range": (-2, 2),
                "desc": "Base circular que se estrecha a un punto."
            },
             "Helicoidal (Resorte)": {
                "x": "u * np.cos(v)",
                "y": "u * np.sin(v)",
                "z": "v",
                "u_range": (0, "R"), # Radio dinamico
                "v_range": (0, 4 * np.pi), # Altura/Vueltas
                "desc": "Superficie en forma de hélice o escalera de caracol."
            }
        }

        # --- Panel de Control (Izquierda) ---
        control_frame = ttk.Frame(root, padding="10")
        control_frame.pack(side=tk.LEFT, fill=tk.Y)

        # -- Header y Tutorial --
        header_frame = ttk.Frame(control_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(header_frame, text="Graficador 3D", font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        ttk.Button(header_frame, text="?", width=3, command=self.show_help_window).pack(side=tk.RIGHT)

        # -- Sección de Presets --
        ttk.Label(control_frame, text="Seleccionar Figura:", font=("Arial", 10, "bold")).pack(anchor="w")
        self.preset_var = tk.StringVar()
        self.combo_presets = ttk.Combobox(control_frame, textvariable=self.preset_var, state="readonly")
        self.combo_presets['values'] = list(self.presets.keys())
        self.combo_presets.pack(fill=tk.X, pady=5)
        self.combo_presets.bind("<<ComboboxSelected>>", self.load_preset)
        self.combo_presets.current(0) # Seleccionar Toro por defecto

        self.lbl_desc = ttk.Label(control_frame, text="", wraplength=250, font=("Arial", 9, "italic"))
        self.lbl_desc.pack(fill=tk.X, pady=(0, 10))

        separator = ttk.Separator(control_frame, orient='horizontal')
        separator.pack(fill='x', pady=10)

        # -- Sliders --
        ttk.Label(control_frame, text="Parámetros Globales (R, r)", font=("Arial", 10, "bold")).pack(anchor="w")
        self.r_major_val = tk.DoubleVar(value=3.0)
        self.r_minor_val = tk.DoubleVar(value=1.0)
        self.create_slider(control_frame, "Radio / Escala (R)", self.r_major_val, 0.1, 10.0)
        self.create_slider(control_frame, "Grosor / Detalle (r)", self.r_minor_val, 0.1, 5.0)

        # -- Zoom --
        self.zoom_val = tk.DoubleVar(value=1.0) # 1.0 = 100%
        self.create_slider(control_frame, "Zoom", self.zoom_val, 0.2, 3.0)

        separator2 = ttk.Separator(control_frame, orient='horizontal')
        separator2.pack(fill='x', pady=15)

        # -- Ecuaciones --
        ttk.Label(control_frame, text="Ecuaciones Paramétricas", font=("Arial", 10, "bold")).pack(anchor="w")
        self.entry_x = self.create_input(control_frame, "x(u, v) =")
        self.entry_y = self.create_input(control_frame, "y(u, v) =")
        self.entry_z = self.create_input(control_frame, "z(u, v) =")
        
        # Rangos u, v (ocultos visualmente por simplicidad, fijos en código o editables si se desea avanzado)
        # Para mantenerlo simple para el usuario, usaremos logica interna basada en el preset, 
        # o default 0-2pi si editan manual.
        self.current_u_range = (0, 2*np.pi)
        self.current_v_range = (0, 2*np.pi)

        self.btn_plot = ttk.Button(control_frame, text="Actualizar Gráfico", command=self.plot_graph)
        self.btn_plot.pack(pady=10, fill=tk.X)

        separator3 = ttk.Separator(control_frame, orient='horizontal')
        separator3.pack(fill='x', pady=15)

        # -- Vistas --
        ttk.Label(control_frame, text="Vistas Rápidas", font=("Arial", 10, "bold")).pack(anchor="w", pady=(0,5))
        views_frame = ttk.Frame(control_frame)
        views_frame.pack(fill=tk.X)
        ttk.Button(views_frame, text="Top", command=lambda: self.set_view(90, -90)).grid(row=0, column=1, padx=2, pady=2)
        ttk.Button(views_frame, text="Left", command=lambda: self.set_view(0, 180)).grid(row=1, column=0, padx=2, pady=2)
        ttk.Button(views_frame, text="Front", command=lambda: self.set_view(0, -90)).grid(row=1, column=1, padx=2, pady=2)
        ttk.Button(views_frame, text="Right", command=lambda: self.set_view(0, 0)).grid(row=1, column=2, padx=2, pady=2)
        ttk.Button(views_frame, text="Bottom", command=lambda: self.set_view(-90, -90)).grid(row=2, column=1, padx=2, pady=2)
        ttk.Button(views_frame, text="Iso", command=lambda: self.set_view(30, 45)).grid(row=0, column=2, padx=2, pady=2)

        # -- Guardar y Ejes --
        self.show_axes_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(control_frame, text="Mostrar Ejes", variable=self.show_axes_var, command=self.toggle_axes).pack(pady=10, anchor="w")
        ttk.Button(control_frame, text="Guardar Imagen PNG", command=self.save_plot).pack(pady=5, fill=tk.X)

        # --- Panel de Gráfico (Derecha) ---
        plot_frame = ttk.Frame(root)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig = plt.Figure(figsize=(6, 5), dpi=100)
        self.ax = self.fig.add_subplot(111, projection='3d')
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Cargar preset inicial
        self.load_preset(None)

    def create_slider(self, parent, label, variable, min_val, max_val):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=5)
        ttk.Label(frame, text=label).pack(anchor="w")
        scale = ttk.Scale(frame, from_=min_val, to=max_val, variable=variable, orient='horizontal', command=lambda x: self.plot_graph())
        scale.pack(fill=tk.X)
        return scale

    def create_input(self, parent, label_text):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=5)
        ttk.Label(frame, text=label_text).pack(anchor="w")
        entry = ttk.Entry(frame)
        entry.pack(fill=tk.X)
        return entry

    def show_help_window(self):
        top = tk.Toplevel(self.root)
        top.title("Ayuda")
        top.geometry("500x400")
        
        notebook = ttk.Notebook(top)
        notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # --- Pestaña Tutorial ---
        frame_tut = ttk.Frame(notebook)
        notebook.add(frame_tut, text='Tutorial')
        
        txt_tut = tk.Text(frame_tut, wrap=tk.WORD, padx=10, pady=10, bg="#f0f0f0", relief="flat")
        txt_tut.pack(expand=True, fill='both')
        msg = """COMO USAR EL GRAFICADOR PARAMÉTRICO:

1. Ecuaciones Paramétricas:
   Las superficies 3D se definen mediante 3 funciones x, y, z
   que dependen de dos parámetros: u y v.

2. Variables Disponibles:
   - u, v : Las coordenadas que recorren la superficie.
   - R : Slider Radio General.
   - r : Slider Detalle/Grosor.
   - np : Librería Numpy (np.sin, np.cos, etc.)

3. Controles:
   - Zoom: Mueve el slider para acercar/alejar.
   - Vistas: Presionar botones para rotar cámara.
   - Presets: Elige figuras predefinidas.
"""
        txt_tut.insert(tk.END, msg)
        txt_tut.config(state=tk.DISABLED)

        # --- Pestaña Créditos ---
        frame_cred = ttk.Frame(notebook)
        notebook.add(frame_cred, text='Créditos')
        
        lbl_cred = ttk.Label(frame_cred, text="Desarrollado por:", font=("Arial", 12, "bold"), anchor="center")
        lbl_cred.pack(pady=(40, 10))
        
        lbl_name = ttk.Label(frame_cred, text="Cristopher Alexis Zarate Valencia", font=("Arial", 12), anchor="center")
        lbl_name.pack(pady=5)
        
        lbl_deg = ttk.Label(frame_cred, text="Licenciatura en Informática", font=("Arial", 10, "italic"), anchor="center")
        lbl_deg.pack(pady=5)
        
        lbl_email = ttk.Label(frame_cred, text="fenshu28@gmail.com", font=("Arial", 10), foreground="blue", anchor="center")
        lbl_email.pack(pady=20)
        
        ttk.Button(frame_cred, text="Cerrar", command=top.destroy).pack(side=tk.BOTTOM, pady=20)

    def load_preset(self, event):
        name = self.combo_presets.get()
        if name in self.presets:
            data = self.presets[name]
            
            self.entry_x.delete(0, tk.END)
            self.entry_x.insert(0, data["x"])
            
            self.entry_y.delete(0, tk.END)
            self.entry_y.insert(0, data["y"])
            
            self.entry_z.delete(0, tk.END)
            self.entry_z.insert(0, data["z"])
            
            self.current_u_range = data["u_range"]
            self.current_v_range = data["v_range"]
            
            self.lbl_desc.config(text=data["desc"])
            
            self.plot_graph()

    def set_view(self, elev, azim):
        self.ax.view_init(elev=elev, azim=azim)
        self.canvas.draw()

    def plot_graph(self):
        R = self.r_major_val.get()
        r = self.r_minor_val.get()
        
        eq_x = self.entry_x.get()
        eq_y = self.entry_y.get()
        eq_z = self.entry_z.get()

        try:
            # Evaluar rangos dinamicamente si dependen de R (ej. Helicoidal)
            u_start_val, u_end_val = self.current_u_range
            v_start_val, v_end_val = self.current_v_range
            
            # Helper para resolver valor o variable 'R'
            def resolve_limit(val, R):
                if val == "R": return R
                return val

            u_start = resolve_limit(u_start_val, R)
            u_end = resolve_limit(u_end_val, R)
            v_start = resolve_limit(v_start_val, R)
            v_end = resolve_limit(v_end_val, R)
            
            u = np.linspace(u_start, u_end, 70) # 70 pasos para equilibrio velocidad/calidad
            v = np.linspace(v_start, v_end, 70)
            u, v = np.meshgrid(u, v)

            local_dict = {'np': np, 'u': u, 'v': v, 'R': R, 'r': r}

            x = eval(eq_x, {"__builtins__": None}, local_dict)
            y = eval(eq_y, {"__builtins__": None}, local_dict)
            z = eval(eq_z, {"__builtins__": None}, local_dict)

            # Guardar vista
            elev = self.ax.elev
            azim = self.ax.azim

            self.ax.clear()
            self.ax.plot_surface(x, y, z, cmap='viridis', edgecolor='none', alpha=0.9)
            
            # Restaurar
            self.ax.view_init(elev=elev, azim=azim)
            self.update_axes_visibility()
            self.canvas.draw()

        except Exception as e:
            print(f"Error gráfico: {e}")

    def toggle_axes(self):
        self.update_axes_visibility()
        self.canvas.draw()

    def update_axes_visibility(self):
        if self.show_axes_var.get():
            self.ax.set_axis_on()
            self.ax.set_xlabel('X')
            self.ax.set_ylabel('Y')
            self.ax.set_zlabel('Z')
            
            # Auto-scale visual
            try:
                self.ax.set_box_aspect([1,1,1])
                # Limites ajustados para centrar la figura
                mins = np.array([self.ax.get_xlim3d()[0], self.ax.get_ylim3d()[0], self.ax.get_zlim3d()[0]])
                maxs = np.array([self.ax.get_xlim3d()[1], self.ax.get_ylim3d()[1], self.ax.get_zlim3d()[1]])
                centers = (maxs + mins) / 2
                ranges = maxs - mins
                max_range = max(ranges)
                
                # Aplicar Zoom
                zoom = self.zoom_val.get()
                if zoom <= 0: zoom = 0.1
                
                plot_radius = (max_range/2) / zoom

                self.ax.set_xlim3d(centers[0] - plot_radius, centers[0] + plot_radius)
                self.ax.set_ylim3d(centers[1] - plot_radius, centers[1] + plot_radius)
                self.ax.set_zlim3d(centers[2] - plot_radius, centers[2] + plot_radius)
            except:
                pass
        else:
            self.ax.set_axis_off()

    def save_plot(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
        if file_path:
            self.fig.savefig(file_path)
            messagebox.showinfo("Guardado", f"Imagen guardada en:\n{file_path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = GraficadorApp(root)
    root.mainloop()