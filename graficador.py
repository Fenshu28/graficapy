import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class GraficadorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Graficador Paramétrico 3D - Toro")
        self.root.geometry("1100x750")

        # Configuración de estilo
        style = ttk.Style()
        style.theme_use('clam')

        # --- Panel de Control (Izquierda) ---
        control_frame = ttk.Frame(root, padding="10")
        control_frame.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(control_frame, text="Controles del Toro", font=("Arial", 12, "bold")).pack(pady=(0, 10))
        ttk.Label(control_frame, text="Variables: u, v (0 a 2π)").pack(pady=(0, 10))

        # Sliders para R y r
        self.r_major_val = tk.DoubleVar(value=3.0)
        self.r_minor_val = tk.DoubleVar(value=1.0)

        self.create_slider(control_frame, "Radio Mayor (R)", self.r_major_val, 0.1, 10.0)
        self.create_slider(control_frame, "Radio Menor (r)", self.r_minor_val, 0.1, 5.0)

        separator = ttk.Separator(control_frame, orient='horizontal')
        separator.pack(fill='x', pady=15)

        ttk.Label(control_frame, text="Ecuaciones Paramétricas", font=("Arial", 10, "bold")).pack(anchor="w")
        
        # Entradas para X, Y, Z (Actualizables)
        # Usamos R y r en las formulas por defecto
        self.entry_x = self.create_input(control_frame, "x(u, v) =", "(R + r * np.cos(u)) * np.cos(v)")
        self.entry_y = self.create_input(control_frame, "y(u, v) =", "(R + r * np.cos(u)) * np.sin(v)")
        self.entry_z = self.create_input(control_frame, "z(u, v) =", "r * np.sin(u)")

        # Botón Graficar
        self.btn_plot = ttk.Button(control_frame, text="Actualizar Gráfico", command=self.plot_graph)
        self.btn_plot.pack(pady=10, fill=tk.X)

        separator2 = ttk.Separator(control_frame, orient='horizontal')
        separator2.pack(fill='x', pady=15)

        # Botones de Vista
        ttk.Label(control_frame, text="Vistas Predefinidas", font=("Arial", 10, "bold")).pack(anchor="w", pady=(0,5))
        views_frame = ttk.Frame(control_frame)
        views_frame.pack(fill=tk.X)

        ttk.Button(views_frame, text="Top", command=lambda: self.set_view(90, -90)).grid(row=0, column=1, padx=2, pady=2)
        ttk.Button(views_frame, text="Left", command=lambda: self.set_view(0, 180)).grid(row=1, column=0, padx=2, pady=2)
        ttk.Button(views_frame, text="Front", command=lambda: self.set_view(0, -90)).grid(row=1, column=1, padx=2, pady=2)
        ttk.Button(views_frame, text="Right", command=lambda: self.set_view(0, 0)).grid(row=1, column=2, padx=2, pady=2)
        ttk.Button(views_frame, text="Bottom", command=lambda: self.set_view(-90, -90)).grid(row=2, column=1, padx=2, pady=2)
        ttk.Button(views_frame, text="Iso", command=lambda: self.set_view(30, 45)).grid(row=0, column=2, padx=2, pady=2)

        separator3 = ttk.Separator(control_frame, orient='horizontal')
        separator3.pack(fill='x', pady=15)

        # Opciones
        self.show_axes_var = tk.BooleanVar(value=True)
        self.chk_axes = ttk.Checkbutton(control_frame, text="Mostrar Ejes", variable=self.show_axes_var, command=self.toggle_axes)
        self.chk_axes.pack(pady=5, anchor="w")

        # Botón Guardar
        self.btn_save = ttk.Button(control_frame, text="Guardar Captura", command=self.save_plot)
        self.btn_save.pack(pady=10, fill=tk.X)

        # --- Panel de Gráfico (Derecha) ---
        plot_frame = ttk.Frame(root)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig = plt.Figure(figsize=(6, 5), dpi=100)
        self.ax = self.fig.add_subplot(111, projection='3d')
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Graficar inicial
        self.plot_graph()

    def create_slider(self, parent, label, variable, min_val, max_val):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=5)
        ttk.Label(frame, text=label).pack(anchor="w")
        scale = ttk.Scale(frame, from_=min_val, to=max_val, variable=variable, orient='horizontal', command=lambda x: self.plot_graph())
        scale.pack(fill=tk.X)
        return scale

    def create_input(self, parent, label_text, default_val):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=5)
        ttk.Label(frame, text=label_text).pack(anchor="w")
        entry = ttk.Entry(frame)
        entry.insert(0, default_val)
        entry.pack(fill=tk.X)
        return entry

    def set_view(self, elev, azim):
        self.ax.view_init(elev=elev, azim=azim)
        self.canvas.draw()

    def plot_graph(self):
        # Obtener valores
        R = self.r_major_val.get()
        r = self.r_minor_val.get()
        
        eq_x = self.entry_x.get()
        eq_y = self.entry_y.get()
        eq_z = self.entry_z.get()

        try:
            # Generar datos u, v
            u = np.linspace(0, 2 * np.pi, 100)
            v = np.linspace(0, 2 * np.pi, 100)
            u, v = np.meshgrid(u, v)

            # Contexto seguro para eval, INCLUYENDO R y r
            local_dict = {'np': np, 'u': u, 'v': v, 'R': R, 'r': r}

            # Evaluar
            x = eval(eq_x, {"__builtins__": None}, local_dict)
            y = eval(eq_y, {"__builtins__": None}, local_dict)
            z = eval(eq_z, {"__builtins__": None}, local_dict)

            # Guardar vista actual
            elev = self.ax.elev
            azim = self.ax.azim

            # Limpiar y graficar
            self.ax.clear()
            self.ax.plot_surface(x, y, z, cmap='viridis', edgecolor='none', alpha=0.9)
            
            # Restaurar vista
            self.ax.view_init(elev=elev, azim=azim)

            # Configuración de ejes
            self.update_axes_visibility()

            # Refresh
            self.canvas.draw()

        except Exception as e:
            # No mostrar popup en cada movimiento de slider si falla
            print(f"Error: {e}")

    def toggle_axes(self):
        self.update_axes_visibility()
        self.canvas.draw()

    def update_axes_visibility(self):
        if self.show_axes_var.get():
            self.ax.set_axis_on()
            self.ax.set_xlabel('X')
            self.ax.set_ylabel('Y')
            self.ax.set_zlabel('Z')
            
            # Limites automáticos para mantener el aspecto
            try:
                # Obtener limites actuales de datos si existen
                x_limits = self.ax.get_xlim3d()
                y_limits = self.ax.get_ylim3d()
                z_limits = self.ax.get_zlim3d()
                
                x_range = abs(x_limits[1] - x_limits[0])
                x_middle = np.mean(x_limits)
                y_range = abs(y_limits[1] - y_limits[0])
                y_middle = np.mean(y_limits)
                z_range = abs(z_limits[1] - z_limits[0])
                z_middle = np.mean(z_limits)
                
                plot_radius = 0.5*max([x_range, y_range, z_range])

                self.ax.set_xlim3d([x_middle - plot_radius, x_middle + plot_radius])
                self.ax.set_ylim3d([y_middle - plot_radius, y_middle + plot_radius])
                self.ax.set_zlim3d([z_middle - plot_radius, z_middle + plot_radius])
            except:
                pass

        else:
            self.ax.set_axis_off()

    def save_plot(self):
        file_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png"), ("All files", "*.*")])
        if file_path:
            self.fig.savefig(file_path)
            messagebox.showinfo("Guardado", "Imagen guardada exitosamente.")

if __name__ == "__main__":
    root = tk.Tk()
    app = GraficadorApp(root)
    root.mainloop()