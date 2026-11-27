import networkx as nt
import matplotlib.pyplot as plt

def crear_grafo():

    # Crear el grafo
    metro = nt.Graph()

    # Estaciones de cada línea, en orden
    linea1 = [
        "Talleres", "San Bernabé", "Unidad Modelo", "Aztlán",
        "Penitenciaría", "Alfonso Reyes", "Mitras", "Simón Bolívar",
        "Hospital", "Edison", "Central", "Cuauhtémoc", "Del Golfo",
        "Félix U. Gómez", "Parque Fundidora", "Y Griega",
        "Eloy Cavazos", "Lerdo de Tejada", "Exposición"
    ]

    linea2 = [
        "Sendero", "Santiago Tapia", "San Nicolás", "Anáhuac",
        "Universidad", "Niños Héroes", "Regina", "General Anaya",
        "Cuauhtémoc", "Alameda", "Fundadores", "Padre Mier",
        "General I. Zaragoza"
    ]

    linea3 = [
        "General I. Zaragoza", "Santa Lucía", "Colonia Obrera",
        "Félix U. Gómez", "Metalúrgicos", "Moderna",
        "Ruiz Cortines", "Los Ángeles", "Hospital Metropolitano"
    ]

    # Guardar las líneas
    lineas = {
        "Línea 1": linea1,
        "Línea 2": linea2,
        "Línea 3": linea3
    }

    colores = {
        "Línea 1": "yellow",
        "Línea 2": "seagreen",
        "Línea 3": "red"
    }

    # Añadir las conexiones de cada línea
    for estaciones in lineas.values():
        for i in range(len(estaciones) - 1):
            metro.add_edge(estaciones[i], estaciones[i + 1])

    # Coordenadas manuales de las estaciones
    posiciones = {}

    # Línea 1: recorrido horizontal
    for i, estacion in enumerate(linea1):
        posiciones[estacion] = (i * 2.5, 0)

    # Línea 2: recorrido superior
    for i, estacion in enumerate(linea2):
        if estacion == "Cuauhtémoc":
            continue
        elif estacion == "General I. Zaragoza":
            posiciones[estacion] = (37.5, 5)
        else:
            posiciones[estacion] = (7.5 + i * 2.5, 4 + (i % 2))

    # Línea 3: recorrido alrededor de los transbordos
    posiciones.update({
        "Santa Lucía": (35, 4),
        "Colonia Obrera": (32.5, 2),
        "Metalúrgicos": (35, -1),
        "Moderna": (37.5, -2),
        "Ruiz Cortines": (40, -1),
        "Los Ángeles": (42.5, -2),
        "Hospital Metropolitano": (45, -1)
    })

    return metro, posiciones, lineas, colores


if __name__ == "__main__":

    metro, posiciones, lineas, colores = crear_grafo()

    # Identificar estaciones compartidas
    compartidas = [
        estacion for estacion in metro.nodes
        if sum(estacion in estaciones
               for estaciones in lineas.values()) > 1
    ]

    normales = [
        estacion for estacion in metro.nodes
        if estacion not in compartidas
    ]

    # Crear la figura
    fig, ax = plt.subplots(figsize=(28, 12))

    # Dibujar las conexiones con el color de cada línea
    for nombre, estaciones in lineas.items():
        conexiones = list(zip(estaciones[:-1], estaciones[1:]))

        nt.draw_networkx_edges(
            metro,
            posiciones,
            edgelist=conexiones,
            edge_color=colores[nombre],
            width=2.5,
            ax=ax
        )

    # Dibujar estaciones normales
    nt.draw_networkx_nodes(
        metro, posiciones,
        nodelist=normales,
        node_color="lightgray",
        node_size=300,
        ax=ax
    )

    # Dibujar transbordos
    nt.draw_networkx_nodes(
        metro, posiciones,
        nodelist=compartidas,
        node_color="gold",
        node_size=400,
        edgecolors="black",
        ax=ax
    )

    # Nombres largos en dos líneas
    nombres = {
        "San Bernabé": "San\nBernabé",
        "Unidad Modelo": "Unidad\nModelo",
        "Alfonso Reyes": "Alfonso\nReyes",
        "Simón Bolívar": "Simón\nBolívar",
        "General Anaya": "General\nAnaya",
        "Santiago Tapia": "Santiago\nTapia",
        "San Nicolás": "San\nNicolás",
        "Niños Héroes": "Niños\nHéroes",
        "General I. Zaragoza": "General I.\nZaragoza",
        "Santa Lucía": "Santa\nLucía",
        "Colonia Obrera": "Colonia\nObrera",
        "Félix U. Gómez": "Félix U.\nGómez",
        "Parque Fundidora": "Parque\nFundidora",
        "Eloy Cavazos": "Eloy\nCavazos",
        "Lerdo de Tejada": "Lerdo de\nTejada",
        "Hospital Metropolitano": "Hospital\nMetropolitano",
        "Ruiz Cortines": "Ruiz\nCortines"
    }

    # Posicionar las etiquetas independientemente de los nodos
    pos_etiquetas = {}

    for i, (estacion, (x, y)) in enumerate(posiciones.items()):
        desplazamiento = 0.65 if i % 2 == 0 else -0.65

        if estacion in compartidas:
            desplazamiento = 0.9

        pos_etiquetas[estacion] = (x, y + desplazamiento)

    # Dibujar las etiquetas
    etiquetas = {
        estacion: nombres.get(estacion, estacion)
        for estacion in metro.nodes
    }

    nt.draw_networkx_labels(
        metro,
        pos_etiquetas,
        labels=etiquetas,
        font_size=7,
        verticalalignment="center",
        ax=ax
    )

    # Título y formato
    ax.set_title("Grafo del metro de Monterrey", fontsize=16)
    ax.margins(x=0.03, y=0.15)
    ax.axis("off")

    plt.tight_layout()

    # Guardar imagen en alta resolución
    plt.savefig("grafo_metro.png", dpi=300, bbox_inches="tight")

    plt.show()

    # Mostrar información
    print("Número de estaciones:", metro.number_of_nodes())
    print("Número de conexiones:", metro.number_of_edges())
    print("Transbordos:", compartidas)

