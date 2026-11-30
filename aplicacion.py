import streamlit as st

from grafo import crear_grafo
from astar import astar

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import networkx as nt

# Configuración de la página
st.set_page_config(
    page_title="Metrorrey - Rutas Óptimas",
    page_icon="🚇",
    # Aprovecha el ancho de la pantalla (de normal esta centrado)
    layout="wide",
    # Queremos el menú lateral abierto al iniciar la aplicación, ya que va a ser necesaria su interacción
    initial_sidebar_state="expanded"
)


# Carga de datos
# Esto hace que cuando se inicialicen los datos se queden en la memoria caché y así no hay que inicializarlos en cada cambio de estación
@st.cache_resource
def inicializar_datos():
    # Llamamos a la función de grafo.py
    (metro, posiciones, lineas, colores) = crear_grafo()

    # Creamos la lista de estaciones ordenada alfabéticamente
    lista_estaciones = sorted(list(metro.nodes))

    return (metro, posiciones, lineas, colores, lista_estaciones)


# Función para dibujar el mapa del metro y resaltar la ruta óptima si existe
# camino y lineas_camino tienen None por defecto para que si no se pasa
# un camino dibuje el mapa vacío
def dibujar_mapa(metro, posiciones, lineas, colores, camino=None, lineas_camino=None):
    # Creamos la figura con proporción ajustada a la interfaz
    (fig, ax) = plt.subplots(figsize=(16, 7.5))

    # Identificar estaciones compartidas (de transbordo)
    compartidas = [
        estacion for estacion in metro.nodes
        if sum(estacion in estaciones
               for estaciones in lineas.values()) > 1
    ]

    normales = [
        estacion for estacion in metro.nodes
        if estacion not in compartidas
    ]

    # Si hay un camino calculado, hacemos más claro el mapa base para que destaque la ruta
    opacidad_base = 0.22 if camino else 1.0

    # Dibujamos las líneas base del metro
    for (nombre, estaciones) in lineas.items():
        # Obtenemos las aristas en una lista de tuplas
        conexiones = list(zip(estaciones[:-1], estaciones[1:]))
        nt.draw_networkx_edges(
            metro,
            posiciones,
            edgelist=conexiones,
            edge_color=colores[nombre],
            width=2.5,
            alpha=opacidad_base,
            ax=ax
        )

    # Dibujamos los nodos base (normales y transbordos)
    nt.draw_networkx_nodes(
        metro,
        posiciones,
        nodelist=normales,
        node_color="lightgray",
        node_size=220,
        alpha=opacidad_base,
        ax=ax
    )
    nt.draw_networkx_nodes(
        metro,
        posiciones,
        nodelist=compartidas,
        node_color="white",
        node_size=320,
        edgecolors="black",
        alpha=opacidad_base,
        ax=ax
    )

    # Si hay una ruta óptima, la dibujamos resaltada por encima
    if camino and lineas_camino:
        aristas_camino = list(zip(camino[:-1], camino[1:]))
        colores_aristas = [colores[linea] for linea in lineas_camino]

        # Dibujamos un borde negro grueso detrás de la ruta para darle contraste
        nt.draw_networkx_edges(
            metro,
            posiciones,
            edgelist=aristas_camino,
            edge_color="black",
            width=7.5,
            ax=ax
        )
        # Dibujamos encima los tramos con el color de cada línea utilizada
        nt.draw_networkx_edges(
            metro,
            posiciones,
            edgelist=aristas_camino,
            edge_color=colores_aristas,
            width=4.5,
            ax=ax
        )

        # Estaciones intermedias del recorrido
        intermedias = camino[1:-1]
        if intermedias:
            nt.draw_networkx_nodes(
                metro,
                posiciones,
                nodelist=intermedias,
                node_color="white",
                node_size=280,
                edgecolors="black",
                linewidths=2,
                ax=ax
            )

        # Nodo de origen (verde) y nodo de destino (rojo)
        nt.draw_networkx_nodes(
            metro,
            posiciones,
            nodelist=[camino[0]],
            node_color="limegreen",
            node_size=450,
            edgecolors="black",
            linewidths=2,
            ax=ax
        )
        nt.draw_networkx_nodes(
            metro,
            posiciones,
            nodelist=[camino[-1]],
            node_color="red",
            node_size=450,
            edgecolors="black",
            linewidths=2,
            ax=ax
        )

    # Nombres largos divididos en dos líneas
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

    # Calculamos las posiciones desplazadas de las etiquetas
    pos_etiquetas = {}
    for (i, (estacion, (x, y))) in enumerate(posiciones.items()):
        desplazamiento = 0.65 if i % 2 == 0 else -0.65

        # Lo separamos más si es una estación de transbordo, ya que se cruzan con varias líneas
        if estacion in compartidas:
            desplazamiento = 0.9

        pos_etiquetas[estacion] = (x, y + desplazamiento)

    # Separamos etiquetas de la ruta activa y del resto
    conjunto_camino = set(camino) if camino else set()

    etiquetas_fondo = {
        est: nombres.get(est, est)
        for est in metro.nodes if est not in conjunto_camino
    }
    nt.draw_networkx_labels(
        metro,
        pos_etiquetas,
        labels=etiquetas_fondo,
        font_size=7,
        alpha=opacidad_base,
        verticalalignment="center",
        ax=ax
    )

    if camino:
        etiquetas_ruta = {
            est: nombres.get(est, est)
            for est in camino
        }
        nt.draw_networkx_labels(
            metro,
            pos_etiquetas,
            labels=etiquetas_ruta,
            font_size=8,
            font_weight="bold",
            verticalalignment="center",
            bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.8),
            ax=ax
        )

    # Leyenda visual para facilitar la lectura del plano
    elementos_leyenda = [
        Line2D([0], [0], color=colores["Línea 1"], lw=3, label="Línea 1"),
        Line2D([0], [0], color=colores["Línea 2"], lw=3, label="Línea 2"),
        Line2D([0], [0], color=colores["Línea 3"], lw=3, label="Línea 3"),
    ]

    if camino:
        elementos_leyenda.extend([
            Line2D([0], [0], marker="o", color="w", label="Origen", markerfacecolor="limegreen",
                   markeredgecolor="black", markersize=10),
            Line2D([0], [0], marker="o", color="w", label="Estación intermedia", markerfacecolor="white",
                   markeredgecolor="black", markeredgewidth=1.5, markersize=9),
            Line2D([0], [0], marker="o", color="w", label="Destino", markerfacecolor="red", markeredgecolor="black",
                   markersize=10),
        ])
    else:
        elementos_leyenda.append(
            Line2D([0], [0], marker="o", color="w", label="Transbordo", markerfacecolor="white",
                   markeredgecolor="black", markeredgewidth=1.5, markersize=9)
        )

    ax.legend(handles=elementos_leyenda, loc="lower left", frameon=True, fontsize=9)
    ax.set_title("Red de Metrorrey (Líneas 1, 2 y 3)", fontsize=14, fontweight="bold")
    ax.margins(x=0.04, y=0.18)
    ax.axis("off")
    # Ajustamos automáticamente los márgenes para aprovechar el espacio y evitar que se corten las etiquetas
    plt.tight_layout()

    return fig



# Ejecutamos la función cacheada
(metro, posiciones, lineas, colores, lista_estaciones) = inicializar_datos()


# Cabecera de la aplicación
st.title("🚂 Planificador de Rutas - Metrorrey 🚂")
st.markdown(
    "Calcula el trayecto óptimo entre estaciones de las líneas 1, 2 y 3 aplicando el algoritmo $A^*$.")
st.divider()


# Configuración de la barra lateral
with st.sidebar:
    st.header("Configuración del trayecto 🗺️")

    # Menú para seleccionar la estación de origen
    origen = st.selectbox(
        "📍 **Estación de origen:**",
        options=lista_estaciones,
    )

    # Menú para seleccionar la estación de destino
    destino = st.selectbox(
        "📍 **Estación de destino:**",
        options=lista_estaciones,
        index=1
    )

    st.write("")

    # Opción de movilidad reducida para evitar transbordos
    evitar_transbordos = st.checkbox(
        "Movilidad reducida",
        help="Aumenta el tiempo estimado de transbordo en 10 minutos"
    )

    st.divider()

    # Creamos el botón de calcular la ruta grande y colorido
    calcular = st.button("Calcular ruta óptima", use_container_width=True, type="primary")


# Cuando se presiona el botón de calcular ruta óptima
if calcular:
    # Si se pone la misma estación en origen y destino damos un aviso
    if origen == destino:
        st.warning("⚠️ La estación de origen y destino son la misma. Por favor, selecciona dos estaciones diferentes.")

    else:
        tiempo_transbordo = 4
        # Aumentamos el tiempo de transbordo en 10 minutos si se desean evitar
        if evitar_transbordos:
            tiempo_transbordo += 10

        # Aplicamos el algoritmo A* para calcular la ruta óptima
        (camino, tiempo, transbordos, lineas_camino) = astar(
            metro,
            lineas,
            origen,
            destino,
            tiempo_transbordo
        )

        # Para evitar errores (aunque todos los caminos deberían ser posibles)
        if camino is None:
            st.error("❌ No se ha encontrado un camino entre las estaciones seleccionadas.")

        else:
            st.subheader(f"Ruta óptima {origen} ➔ {destino}")

            # Mostramos los resultados en 3 columnas (tiempo estimado, transbordos y número de estaciones)
            (col1, col2, col3) = st.columns(3)
            col1.metric("⏱️ Tiempo estimado", f"{int(tiempo)} min {(tiempo%1)*60:.0f} segs")
            col2.metric("🔄 Transbordos", transbordos)
            col3.metric("🚉 Estaciones visitadas", len(camino))

            st.divider()

            # Dividimos la pantalla en dos columnas: izquierda para el texto y derecha para el mapa
            (col_ruta, col_mapa) = st.columns([1, 2.2])

            with col_ruta:
                # Mostramos el recorrido paso a paso indicando los transbordos
                st.markdown("**Recorrido paso a paso:**")
                # Mostramos la estación y línea de origen
                st.write(f"🟢 **Inicio en {camino[0]}** - Toma la {lineas_camino[0]}")

                # Vamos mostrando las estaciones intermedias dando un aviso cuando hay un transbordo
                for i in range(1, len(camino)-1):
                    if lineas_camino[i] != lineas_camino[i-1]:
                        st.warning(f"🔄 **Transbordo en {camino[i]}**: Cambia de {lineas_camino[i-1]} a {lineas_camino[i]}")
                    else:
                        st.write(f"⬇️ {camino[i]} ({lineas_camino[i]})")
                st.write(f"🏁 **Destino en {camino[-1]}** - Llegada por {lineas_camino[-1]}")

            with col_mapa:
                # Dibujamos y mostramos el mapa con el camino resaltado
                figura_ruta = dibujar_mapa(metro, posiciones, lineas, colores, camino, lineas_camino)
                # Renderizamos el mapa en la interfaz y cerramos la figura para liberar memoria RAM
                st.pyplot(figura_ruta)
                plt.close(figura_ruta)


# Hasta que se le dé a calcular enseñamos un mensaje con las instrucciones de lo que se debe hacer
# y el mapa del metro
else:
    st.info("👈 Selecciona una estación de origen y destino en el panel izquierdo y pulsa **Calcular ruta óptima**.")
    figura_general = dibujar_mapa(metro, posiciones, lineas, colores)
    st.pyplot(figura_general)
    plt.close(figura_general)