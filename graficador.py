import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

class GraficadorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Graficador Paramétrico 3D")
        self.root.geometry("1000x700")

        # Configuración de estilo
        style = ttk.Style()
        style.theme_use('clam')

        # --- Panel de Control (Izquierda) ---
        control_frame = ttk.Frame(root, padding="10")
        control_frame.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(control_frame, text="Ecuaciones Paramétricas", font=("Arial", 12, "bold")).pack(pady=(0, 10))
        ttk.Label(control_frame, text="Variables: u, v (0 a 2π)").pack(pady=(0, 20))

        # Entradas para X, Y, Z
        self.entry_x = self.create_input(control_frame, "x(u, v) =", "(3 + 1 * np.cos(u)) * np.cos(v)")
        self.entry_y = self.create_input(control_frame, "y(u, v) =", "(3 + 1 * np.cos(u)) * np.sin(v)")
        self.entry_z = self.create_input(control_frame, "z(u, v) =", "1 * np.sin(u)")

        # Botón Graficar
        self.btn_plot = ttk.Button(control_frame, text="Graficar", command=self.plot_graph)
        self.btn_plot.pack(pady=20, fill=tk.X)

        # Opciones
        self.show_axes_var = tk.BooleanVar(value=True)
        self.chk_axes = ttk.Checkbutton(control_frame, text="Mostrar Ejes", variable=self.show_axes_var, command=self.toggle_axes)
        self.chk_axes.pack(pady=5, anchor="w")

        # Botón Guardar
        self.btn_save = ttk.Button(control_frame, text="Guardar Captura", command=self.save_plot)
        self.btn_save.pack(pady=20, fill=tk.X)

        # --- Panel de Gráfico (Derecha) ---
        plot_frame = ttk.Frame(root)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig = plt.Figure(figsize=(6, 5), dpi=100)
        self.ax = self.fig.add_subplot(111, projection='3d')
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Graficar inicial
        self.plot_graph()

    def create_input(self, parent, label_text, default_val):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=5)
        ttk.Label(frame, text=label_text).pack(anchor="w")
        entry = ttk.Entry(frame)
        entry.insert(0, default_val)
        entry.pack(fill=tk.X)
        return entry

    def plot_graph(self):
        # Obtener ecuaciones
        eq_x = self.entry_x.get()
        eq_y = self.entry_y.get()
        eq_z = self.entry_z.get()

        try:
            # Generar datos u, v
            u = np.linspace(0, 2 * np.pi, 100)
            v = np.linspace(0, 2 * np.pi, 100)
            u, v = np.meshgrid(u, v)

            # Contexto seguro para eval
            local_dict = {'np': np, 'u': u, 'v': v}

            # Evaluar
            x = eval(eq_x, {"__builtins__": None}, local_dict)
            y = eval(eq_y, {"__builtins__": None}, local_dict)
            z = eval(eq_z, {"__builtins__": None}, local_dict)

            # Limpiar y graficar
            self.ax.clear()
            self.ax.plot_surface(x, y, z, cmap='viridis', edgecolor='none', alpha=0.9)
            
            # Configuración de ejes
            self.update_axes_visibility()

            # Refresh
            self.canvas.draw()

        except Exception as e:
            messagebox.showerror("Error de Graficado", f"Error en las ecuaciones:\n{e}")

    def toggle_axes(self):
        self.update_axes_visibility()
        self.canvas.draw()

    def update_axes_visibility(self):
        if self.show_axes_var.get():
            self.ax.set_axis_on()
            self.ax.set_xlabel('X')
            self.ax.set_ylabel('Y')
            self.ax.set_zlabel('Z')
            # Truco para proporciones (básico)
            self.ax.set_box_aspect([1,1,1]) 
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