import matplotlib.pyplot as plt
import numpy as np

def graficar_toro_3d():
    # 1. Configuración de datos (La Malla)
    # Creamos dos matrices de ángulos (theta y phi) que van de 0 a 2*PI
    n = 100 # Resolución (más alto = más suave, pero más lento)
    theta = np.linspace(0, 2 * np.pi, n)
    phi = np.linspace(0, 2 * np.pi, n)
    theta, phi = np.meshgrid(theta, phi)

    # 2. Parámetros de la figura (Específico para el Toro)
    R = 3  # Radio mayor (distancia del centro al tubo)
    r = 1  # Radio menor (grosor del tubo)

    # 3. Ecuaciones Paramétricas (X, Y, Z)
    # Aquí es donde defines la forma.
    # Para cambiar de figura, solo cambia estas 3 líneas.
    x = (R + r * np.cos(theta)) * np.cos(phi)
    y = (R + r * np.cos(theta)) * np.sin(phi)
    z = r * np.sin(theta)

    # 4. Configuración del Gráfico
    fig = plt.figure(figsize=(10, 7))
    ax = fig.add_subplot(111, projection='3d')

    # Crear la superficie
    # cmap='viridis' es el mapa de color. Otros: 'plasma', 'inferno', 'coolwarm'
    surf = ax.plot_surface(x, y, z, cmap='viridis', edgecolor='none', alpha=0.9)

    # Etiquetas y Título
    ax.set_title('Gráfico de Toro (Torus) en 3D')
    ax.set_xlabel('Eje X')
    ax.set_ylabel('Eje Y')
    ax.set_zlabel('Eje Z')

    # Truco para mantener la proporción visual correcta (importante en 3D)
    max_range = np.array([x.max()-x.min(), y.max()-y.min(), z.max()-z.min()]).max() / 2.0
    mid_x = (x.max()+x.min()) * 0.5
    mid_y = (y.max()+y.min()) * 0.5
    mid_z = (z.max()+z.min()) * 0.5
    ax.set_xlim(mid_x - max_range, mid_x + max_range)
    ax.set_ylim(mid_y - max_range, mid_y + max_range)
    ax.set_zlim(mid_z - max_range, mid_z + max_range)

    plt.show()

if __name__ == "__main__":
    graficar_toro_3d()