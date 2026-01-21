import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class GraficadorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Graficador Paramétrico 3D - Multi-Función")
        self.root.geometry("1150x800")

        # Configuración de estilo
        style = ttk.Style()
        style.theme_use('clam')

        # Lista de capas de funciones
        self.function_layers = []
        self.layer_colors = ['viridis', 'plasma', 'inferno', 'cividis', 'twilight', 'coolwarm']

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
                "v_range": (-1, 1),
                "desc": "Superficie con una sola cara y un solo borde."
            },
            "Botella de Klein": {
                "x": "(R + np.cos(u/2) * np.sin(v) - np.sin(u/2) * np.sin(2*v)) * np.cos(u)",
                "y": "(R + np.cos(u/2) * np.sin(v) - np.sin(u/2) * np.sin(2*v)) * np.sin(u)",
                "z": "np.sin(u/2) * np.sin(v) + np.cos(u/2) * np.sin(2*v)",
                "u_range": (0, 2 * np.pi),
                "v_range": (0, 2 * np.pi),
                "desc": "Superficie no orientable cerrada."
            },
            "Cilindro": {
                "x": "R * np.cos(u)",
                "y": "R * np.sin(u)",
                "z": "v",
                "u_range": (0, 2 * np.pi),
                "v_range": (-2, 2),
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
            "Helicoidal": {
                "x": "u * np.cos(v)",
                "y": "u * np.sin(v)",
                "z": "v",
                "u_range": (0, "R"),
                "v_range": (0, 4 * np.pi),
                "desc": "Superficie en forma de hélice."
            }
        }

        # --- Panel de Control (Izquierda) ---
        control_frame = ttk.Frame(root, padding="10")
        control_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False)

        # -- Header y Tutorial --
        header_frame = ttk.Frame(control_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(header_frame, text="Graficador 3D", font=("Arial", 14, "bold")).pack(side=tk.LEFT)
        ttk.Button(header_frame, text="?", width=3, command=self.show_help_window).pack(side=tk.RIGHT)

        # -- Sliders Globales --
        ttk.Label(control_frame, text="Parámetros Globales (R, r)", font=("Arial", 10, "bold")).pack(anchor="w")
        self.r_major_val = tk.DoubleVar(value=3.0)
        self.r_minor_val = tk.DoubleVar(value=1.0)
        self.create_slider(control_frame, "Radio / Escala (R)", self.r_major_val, 0.1, 10.0)
        self.create_slider(control_frame, "Grosor / Detalle (r)", self.r_minor_val, 0.1, 5.0)

        # -- Zoom --
        self.zoom_val = tk.DoubleVar(value=1.0)
        self.create_slider(control_frame, "Zoom", self.zoom_val, 0.2, 3.0)

        separator1 = ttk.Separator(control_frame, orient='horizontal')
        separator1.pack(fill='x', pady=15)

        # -- Sección de Funciones (Scrollable) --
        ttk.Label(control_frame, text="Funciones", font=("Arial", 10, "bold")).pack(anchor="w")
        
        # Frame con Canvas y Scrollbar para funciones
        functions_container = ttk.Frame(control_frame)
        functions_container.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.functions_canvas = tk.Canvas(functions_container, height=200, bg="#f5f5f5")
        scrollbar = ttk.Scrollbar(functions_container, orient="vertical", command=self.functions_canvas.yview)
        self.scrollable_frame = ttk.Frame(self.functions_canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.functions_canvas.configure(scrollregion=self.functions_canvas.bbox("all"))
        )
        
        self.functions_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.functions_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.functions_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Botón Agregar Función
        ttk.Button(control_frame, text="+ Agregar Función", command=self.add_function_layer).pack(fill=tk.X, pady=5)

        separator2 = ttk.Separator(control_frame, orient='horizontal')
        separator2.pack(fill='x', pady=15)

        # Botón Graficar
        self.btn_plot = ttk.Button(control_frame, text="Actualizar Gráfico", command=self.plot_graph)
        self.btn_plot.pack(pady=5, fill=tk.X)

        # -- Vistas --
        ttk.Label(control_frame, text="Vistas Rápidas", font=("Arial", 10, "bold")).pack(anchor="w", pady=(10,5))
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

        # Agregar 2 funciones por defecto
        self.add_function_layer(preset="Toro (Donut)")
        # Esfera desplazada hacia arriba para visibilidad
        self.add_function_layer(preset="Esfera", scale_factor=0.6, z_offset=3.5)
        
        # Graficar inicial
        self.plot_graph()

    def create_slider(self, parent, label, variable, min_val, max_val):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=5)
        ttk.Label(frame, text=label).pack(anchor="w")
        # Sin auto-redraw para mejor rotación. Usar botón "Actualizar Gráfico"
        scale = ttk.Scale(frame, from_=min_val, to=max_val, variable=variable, orient='horizontal')
        scale.pack(fill=tk.X)
        return scale

    def add_function_layer(self, preset=None, scale_factor=1.0, z_offset=0.0):
        layer_index = len(self.function_layers)
        color = self.layer_colors[layer_index % len(self.layer_colors)]
        
        # Frame para esta capa
        layer_frame = ttk.LabelFrame(self.scrollable_frame, text=f"Función {layer_index + 1}", padding=5)
        layer_frame.pack(fill=tk.X, pady=5, padx=5)

        # Checkbox de visibilidad
        visible_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(layer_frame, text="Visible", variable=visible_var, command=self.plot_graph).pack(anchor="w")

        # Entradas de ecuaciones
        entry_x = self.create_layer_input(layer_frame, "x(u,v) =")
        entry_y = self.create_layer_input(layer_frame, "y(u,v) =")
        entry_z = self.create_layer_input(layer_frame, "z(u,v) =")

        # Rangos por defecto
        u_range = (0, 2*np.pi)
        v_range = (0, 2*np.pi)

        # Si se especifica un preset, cargar ecuaciones
        if preset and preset in self.presets:
            data = self.presets[preset]
            
            # Aplicar scale_factor y z_offset
            if scale_factor != 1.0:
                x_eq = data["x"].replace("R", f"({scale_factor}*R)")
                y_eq = data["y"].replace("R", f"({scale_factor}*R)")
                z_eq = data["z"].replace("R", f"({scale_factor}*R)")
            else:
                x_eq = data["x"]
                y_eq = data["y"]
                z_eq = data["z"]
            
            # Aplicar desplazamiento en Z si existe
            if z_offset != 0.0:
                z_eq = f"({z_eq}) + {z_offset}"
            
            entry_x.insert(0, x_eq)
            entry_y.insert(0, y_eq)
            entry_z.insert(0, z_eq)
            u_range = data["u_range"]
            v_range = data["v_range"]

        # Botón Eliminar
        btn_remove = ttk.Button(layer_frame, text="− Eliminar", 
                                command=lambda: self.remove_function_layer(layer_index))
        btn_remove.pack(fill=tk.X, pady=5)

        # Guardar capa
        layer_data = {
            'frame': layer_frame,
            'visible': visible_var,
            'entry_x': entry_x,
            'entry_y': entry_y,
            'entry_z': entry_z,
            'u_range': u_range,
            'v_range': v_range,
            'color': color,
            'index': layer_index
        }
        self.function_layers.append(layer_data)

    def create_layer_input(self, parent, label_text):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=2)
        ttk.Label(frame, text=label_text, width=10).pack(side=tk.LEFT)
        entry = ttk.Entry(frame)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        return entry

    def remove_function_layer(self, index):
        # Buscar y eliminar la capa por índice
        for i, layer in enumerate(self.function_layers):
            if layer['index'] == index:
                layer['frame'].destroy()
                self.function_layers.pop(i)
                self.plot_graph()
                break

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
        msg = """GRAFICADOR PARAMÉTRICO:

1. Ecuaciones Paramétricas:
   Cada función define una superficie 3D mediante
   x(u,v), y(u,v), z(u,v).

2. Variables:
   - u, v : Parámetros de la superficie
   - R : Radio / Escala (slider)
   - r : Grosor / Detalle (slider)
   - np : Librería Numpy

3. Múltiples Funciones:
   - Usa "+ Agregar Función" para crear capas
   - Cada capa tiene su propio color
   - Desmarca "Visible" para ocultar una función

4. Zoom: Ajusta la distancia de cámara.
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

    def set_view(self, elev, azim):
        self.ax.view_init(elev=elev, azim=azim)
        self.canvas.draw()

    def plot_graph(self):
        R = self.r_major_val.get()
        r = self.r_minor_val.get()

        try:
            # Guardar vista actual
            elev = self.ax.elev
            azim = self.ax.azim

            # Limpiar gráfico
            self.ax.clear()

            # Graficar cada capa visible
            for layer in self.function_layers:
                if not layer['visible'].get():
                    continue

                eq_x = layer['entry_x'].get()
                eq_y = layer['entry_y'].get()
                eq_z = layer['entry_z'].get()

                if not eq_x or not eq_y or not eq_z:
                    continue

                # Resolver rangos
                u_start_val, u_end_val = layer['u_range']
                v_start_val, v_end_val = layer['v_range']
                
                def resolve_limit(val, R):
                    if val == "R": return R
                    return val

                u_start = resolve_limit(u_start_val, R)
                u_end = resolve_limit(u_end_val, R)
                v_start = resolve_limit(v_start_val, R)
                v_end = resolve_limit(v_end_val, R)
                
                # Resolución reducida para mejor rendimiento (25x25 = 625 puntos)
                u = np.linspace(u_start, u_end, 25)
                v = np.linspace(v_start, v_end, 25)
                u, v = np.meshgrid(u, v)

                local_dict = {'np': np, 'u': u, 'v': v, 'R': R, 'r': r}

                x = eval(eq_x, {"__builtins__": None}, local_dict)
                y = eval(eq_y, {"__builtins__": None}, local_dict)
                z = eval(eq_z, {"__builtins__": None}, local_dict)

                # Graficar superficie con color de la capa (sin antialiasing para mejor rendimiento)
                self.ax.plot_surface(x, y, z, cmap=layer['color'], edgecolor='none', alpha=0.8, antialiased=False)

            # Restaurar vista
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
        else:
            self.ax.set_axis_off()

        # --- Lógica de Aspecto y Zoom (Siempre activa) ---
        try:
            # 1. Forzar Aspecto Cúbico
            self.ax.set_box_aspect([1, 1, 1])

            # 2. Centrar la figura
            mins = np.array([self.ax.get_xlim3d()[0], self.ax.get_ylim3d()[0], self.ax.get_zlim3d()[0]])
            maxs = np.array([self.ax.get_xlim3d()[1], self.ax.get_ylim3d()[1], self.ax.get_zlim3d()[1]])
            centers = (maxs + mins) / 2
            ranges = maxs - mins
            max_range = max(ranges)

            plot_radius = max_range / 2
            self.ax.set_xlim3d(centers[0] - plot_radius, centers[0] + plot_radius)
            self.ax.set_ylim3d(centers[1] - plot_radius, centers[1] + plot_radius)
            self.ax.set_zlim3d(centers[2] - plot_radius, centers[2] + plot_radius)

            # 3. Aplicar Zoom de Cámara
            zoom_factor = self.zoom_val.get()
            if zoom_factor <= 0.1: zoom_factor = 0.1
            self.ax.dist = 10 / zoom_factor
            
        except Exception as e:
            pass

    def save_plot(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
        if file_path:
            self.fig.savefig(file_path)
            messagebox.showinfo("Guardado", f"Imagen guardada en:\n{file_path}")

if __name__ == "__main__":
    root = tk.Tk()
    app = GraficadorApp(root)
    root.mainloop()