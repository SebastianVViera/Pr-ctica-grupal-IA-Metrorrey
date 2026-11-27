import networkx as nt
from grafo import crear_grafo

import heapq

# Tiempos estimados por tramo de cada línea (minutos)
TIEMPOS_LINEAS = {
    "Línea 1": 1.7,
    "Línea 2": 1.9,
    "Línea 3": 1.75
}


def astar(metro, lineas, origen, destino,
          tiempo_transbordo=4, tiempos_lineas=None,
          usar_heuristica=True):

    # Utilizar los tiempos definidos para cada línea
    if tiempos_lineas is None:
        tiempos_lineas = TIEMPOS_LINEAS

    # Comprobar que las estaciones existen
    if origen not in metro or destino not in metro:
        raise ValueError("La estación de origen o destino no existe")

    if tiempo_transbordo < 0:
        raise ValueError("El tiempo de transbordo no puede ser negativo")

    if any(tiempos_lineas[linea] <= 0 for linea in lineas):
        raise ValueError("Los tiempos por tramo deben ser positivos")

    # Preparar las conexiones entre estaciones
    conexiones = {estacion: [] for estacion in metro.nodes}

    for nombre_linea, estaciones in lineas.items():
        for i in range(len(estaciones) - 1):
            a = estaciones[i]
            b = estaciones[i + 1]

            conexiones[a].append((b, nombre_linea))
            conexiones[b].append((a, nombre_linea))

    # Calcular los tramos mínimos restantes hasta el destino
    tramos_restantes = nt.single_source_shortest_path_length(
        metro, destino
    )

    tiempo_minimo = min(tiempos_lineas[linea] for linea in lineas)

    # Función heurística h(n)
    def heuristica(estado):
        if not usar_heuristica:
            return 0

        estacion = estado[0]
        return (
            tramos_restantes.get(estacion, float("inf"))
            * tiempo_minimo
        )

    # Estado inicial: (estación, línea actual)
    inicio = (origen, None)

    # Costes acumulados g(n)
    mejor_g = {inicio: 0.0}

    # Direccionadores para reconstruir el camino
    padres = {inicio: None}

    # Lista abierta y lista cerrada
    abierta = []
    cerrada = set()

    contador = 0
    h_inicial = heuristica(inicio)

    # Elementos de abierta: (f, h, contador, g, estado)
    heapq.heappush(
        abierta,
        (h_inicial, h_inicial, contador, 0.0, inicio)
    )

    # Bucle principal de A*
    while abierta:

        # Extraer el estado con menor f(n) = g(n) + h(n)
        f, h, _, g, estado = heapq.heappop(abierta)

        # Ignorar entradas antiguas o estados ya desarrollados
        if g > mejor_g.get(estado, float("inf")):
            continue

        if estado in cerrada:
            continue

        # Añadir el estado a cerrada
        cerrada.add(estado)

        estacion, linea_actual = estado

        # Comprobar si hemos llegado al destino
        if estacion == destino:

            estados_camino = []
            actual = estado

            # Reconstruir el camino con los direccionadores
            while actual is not None:
                estados_camino.append(actual)
                actual = padres[actual]

            estados_camino.reverse()

            # Obtener las estaciones del camino
            camino = [estado[0] for estado in estados_camino]

            # Obtener la línea utilizada en cada tramo
            lineas_camino = [
                estado[1] for estado in estados_camino[1:]
            ]

            # Contar los transbordos
            transbordos = 0

            for i in range(1, len(lineas_camino)):
                if lineas_camino[i] != lineas_camino[i - 1]:
                    transbordos += 1

            return camino, g, transbordos, lineas_camino

        # Explorar los sucesores
        for vecino, nombre_linea in conexiones[estacion]:

            # Comprobar si cambiamos de línea
            cambio = (
                linea_actual is not None
                and linea_actual != nombre_linea
            )

            # Calcular el coste del desplazamiento
            coste = tiempos_lineas[nombre_linea]

            if cambio:
                coste += tiempo_transbordo

            # Calcular el nuevo g(n)
            nuevo_g = g + coste
            sucesor = (vecino, nombre_linea)

            # Comprobar si existe un camino mejor
            if nuevo_g < mejor_g.get(sucesor, float("inf")):

                # Actualizar g(n) y el direccionador
                mejor_g[sucesor] = nuevo_g
                padres[sucesor] = estado

                # Reabrir el estado si estaba en cerrada
                if sucesor in cerrada:
                    cerrada.remove(sucesor)

                # Calcular h(n) y f(n)
                nuevo_h = heuristica(sucesor)
                nuevo_f = nuevo_g + nuevo_h

                contador += 1

                # Añadir el sucesor a abierta
                heapq.heappush(
                    abierta,
                    (nuevo_f, nuevo_h, contador, nuevo_g, sucesor)
                )

    # No existe un camino entre las estaciones
    return None, float("inf"), 0, []


if __name__ == "__main__":
    # Crear el grafo importado desde grafo.py
    metro, _, lineas, _ = crear_grafo()

    # Solicitar las estaciones para ejecutar A*
    origen = input("Estación de origen: ")
    destino = input("Estación de destino: ")

    camino, tiempo, transbordos, lineas_camino = astar(
        metro, lineas, origen, destino
    )

    if camino is None:
        print("No existe un camino entre las estaciones.")
    else:
        print("Camino:", " -> ".join(camino))
        print("Tiempo estimado:", tiempo, "minutos")
        print("Transbordos:", transbordos)
        print("Líneas utilizadas:", lineas_camino)
