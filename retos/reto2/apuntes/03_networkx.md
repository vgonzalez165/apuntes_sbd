```
------------- ESPECIALIZACIÓN EN INTELIGENCIA ARTIFICIAL Y BIG DATA -------------
---------------------------------------------------------------------------------

Módulo:                     SISTEMAS DE BIG DATA
Profesor:                   Víctor J. González
Unidad de Trabajo:          UT03. Grafos, algoritmia y redes complejas
Apartado:                   3.- NetworkX
Resultados de aprendizaje:  ?
```

# 3.- NetworkX

### 3.1. ¿Qué es NetworkX y cuándo conviene usarlo?

**NetworkX** es una librería de Python orientada a la creación, manipulación y análisis estructural o funcional de grafos en memoria. Su principal ventaja es que ofrece una API muy directa, expresiva y fácil de leer, integrada de forma natural con el resto del ecosistema científico y de datos de Python (como `pandas`, `numpy` o `matplotlib`).

Conviene usar **NetworkX** cuando:

- Trabajas en Python y quieres prototipar rápido o analizar redes en memoria sin montar un servidor de base de datos.
- Necesitas calcular métricas topológicas o de centralidad, explorar caminos/componentes o simular cambios sobre un grafo.
- El tamaño del grafo cabe cómodamente en la memoria RAM del equipo donde se ejecuta el script.

Por el contrario, cuando el volumen de datos supera la memoria de una sola máquina, se requieren transacciones persistentes multiusuario o consultas declarativas complejas sobre almacenes persistentes, suele apoyarse en bases de datos de grafos o motores distribuidos.



## 3.2. Clases principales de grafos

NetworkX organiza la topología a través de cuatro clases fundamentales que heredan de una base común:

| Clase             | Dirección de aristas | Aristas paralelas entre mismos nodos | Uso habitual                                                                                     |
| ----------------- | -------------------- | ------------------------------------ | ------------------------------------------------------------------------------------------------ |
| `nx.Graph`        | No dirigida          | No                                   | Relaciones simétricas o redes de contacto/proximidad sin sentido de ida y vuelta                 |
| `nx.DiGraph`      | Dirigida ($u -> v$) | No                                   | Flujos, dependencias, seguimientos, rutas de paso o transferencias con origen y destino          |
| `nx.MultiGraph`   | No dirigida          | Sí (múltiples aristas con clave)     | Varias interacciones no dirigidas entre el mismo par de nodos (ej. distintas llamadas o enlaces) |
| `nx.MultiDiGraph` | Dirigida ($u -> v$) | Sí (múltiples aristas con clave)     | Varias interacciones dirigidas independientes entre un mismo origen y destino                    |

Una regla importante sobre aristas paralelas en `nx.Graph` y `nx.DiGraph` es que si añades una arista entre dos nodos que ya están conectados, **no se crea una segunda arista**; se actualizan los atributos de la existente (por ejemplo, sobrescribiendo un peso si usas el mismo nombre de atributo). Si necesitas conservar varias aristas independientes entre el mismo par de nodos, debes usar `MultiGraph` o `MultiDiGraph`.



## 3. 3. Creación de grafos, nodos y aristas

En NetworkX, **cualquier objeto *hashable*** (cadenas, enteros, tuplas, etc.) puede ser el identificador de un nodo. Además, tanto los nodos como las aristas aceptan **atributos arbitrarios** mediante pares `clave=valor`.

```python
import networkx as nx

# 1. Crear un grafo dirigido
G = nx.DiGraph()

# 2. Añadir nodos (individualmente o en lote, con o sin atributos)
G.add_node("A", rol="origen", activo=True)
G.add_nodes_from([
    ("B", {"rol": "intermedio", "activo": True}),
    ("C", {"rol": "intermedio", "activo": False}),
    ("D", {"rol": "destino", "activo": True}),
])

# 3. Añadir aristas dirigidas (si un nodo no existe, se crea automáticamente)
G.add_edge("A", "B", peso=12.5, canal="red_1")
G.add_edges_from([
    ("B", "C", {"peso": 8.0, "canal": "red_1"}),
    ("B", "D", {"peso": 4.2, "canal": "red_2"}),
    ("C", "D", {"peso": 7.5, "canal": "red_1"}),
])

# Atributos a nivel de grafo completo
G.graph["nombre"] = "red_ejemplo"
```



## 3. 4. Inspección y acceso a atributos

Una vez construido el grafo, las vistas (`NodeView`, `EdgeView`, `DegreeView`) permiten consultar la estructura y leer o modificar atributos de forma cómoda:

```python
# Conteos básicos
print("Número de nodos:", G.number_of_nodes())
print("Número de aristas:", G.number_of_edges())

# Listar nodos y aristas (con o sin diccionario de atributos)
print("Nodos:", list(G.nodes()))
print("Nodos con atributos:", list(G.nodes(data=True)))
print("Aristas con atributos:", list(G.edges(data=True)))

# Consultar y modificar atributos de un nodo o arista concretos
print("Atributos de B:", G.nodes["B"])
G.nodes["C"]["activo"] = True

print("Peso A -> B:", G["A"]["B"]["peso"])
G["A"]["B"]["peso"] = 15.0
```



## 5. Grados y vecindad en grafos dirigidos

En un `nx.DiGraph`, es clave distinguir entre entradas, salidas y vecinos directos:

```python
# Grados simples y ponderados
print("Grado total de B:", G.degree("B"))
print("Grado de entrada (in_degree) de D:", G.in_degree("D"))
print("Grado de salida (out_degree) de B:", G.out_degree("B"))
print("Entrada ponderada de D (suma de 'peso'):", G.in_degree("D", weight="peso"))

# Predecesores (quién apunta hacia el nodo) y sucesores (hacia quién apunta el nodo)
print("Predecesores de D:", list(G.predecessors("D")))
print("Sucesores de B:", list(G.successors("B")))
```



## 6. Ejemplo completo: `MultiDiGraph` vs. `DiGraph`

Cuando hay múltiples eventos independientes entre los mismos nodos, `MultiDiGraph` conserva cada arista identificada por una `key` (que NetworkX asigna automáticamente como `0, 1, 2...` si no la indicas):

```python
MG = nx.MultiDiGraph()

MG.add_edge("u1", "u2", monto=10.0, tipo="transferencia")
MG.add_edge("u1", "u2", monto=25.5, tipo="reembolso")

# Acceder a todas las aristas entre u1 y u2
for key, attrs in MG["u1"]["u2"].items():
    print(f"Arista {key}: {attrs}")

# Si queremos colapsar a un DiGraph sumando 'monto' por par (u, v)
G_agregado = nx.DiGraph()
for u, v, data in MG.edges(data=True):
    monto = data.get("monto", 0.0)
    if G_agregado.has_edge(u, v):
        G_agregado[u][v]["monto_total"] += monto
    else:
        G_agregado.add_edge(u, v, monto_total=monto)

print("Aristas agregadas:", list(G_agregado.edges(data=True)))

```









# Recorridos, Vecindarios, Caminos y Componentes Conexas en NetworkX

## 1. Recorridos y exploración de vecindarios

Cuando quieres explorar un grafo a partir de un nodo inicial, NetworkX ofrece recorridos clásicos en anchura (**BFS**, *Breadth-First Search*) y en profundidad (**DFS**, *Depth-First Search*), así como funciones directas para extraer vecindarios acotados por distancia.

* **`nx.bfs_edges` / `nx.bfs_tree`:** recorren el grafo nivel a nivel desde un nodo fuente. `bfs_tree` devuelve un árbol dirigido (`nx.DiGraph`) con las aristas descubiertas.
* **`nx.dfs_edges` / `nx.dfs_tree`:** profundizan por una rama antes de retroceder.
* **`nx.ego_graph(G, n, radius=k)`:** extrae el **subgrafo de vecindad (*ego-network*)** alrededor del nodo `n` hasta un radio `k` (en un `DiGraph`, por defecto sigue las aristas salientes; si quieres entrantes, puedes trabajar sobre `G.reverse()`).

```python
import networkx as nx

G = nx.DiGraph()
G.add_edges_from([
    ("A", "B", {"peso": 3}),
    ("A", "C", {"peso": 1}),
    ("B", "D", {"peso": 4}),
    ("C", "D", {"peso": 2}),
    ("D", "E", {"peso": 5}),
    ("F", "G", {"peso": 2}),  # Componente separada
])

# Recorrido en anchura desde A
print("Aristas BFS desde A:", list(nx.bfs_edges(G, source="A")))

# Vecindario a distancia máxima 2 desde A
ego_A = nx.ego_graph(G, "A", radius=2)
print("Nodos en vecindario (radio 2) de A:", list(ego_A.nodes()))

```

---

## 2. Comprobación de rutas y caminos más cortos

En un grafo dirigido, la existencia de un camino de `u` a `v` **no** garantiza que exista un camino de `v` a `u`. Las funciones de caminos en NetworkX permiten comprobar alcanzabilidad, obtener rutas mínimas y listar caminos simples (sin repetir nodos).

* **`nx.has_path(G, source, target)`:** devuelve `True` si existe al menos un camino dirigido desde `source` hasta `target`.
* **`nx.shortest_path(G, source, target, weight=None)`:** devuelve una lista con los nodos de un camino de coste mínimo.
* Sin `weight`: minimiza el **número de saltos** (aristas).
* Con `weight="peso"`: minimiza la **suma de pesos** de las aristas (usa Dijkstra internamente; requiere pesos no negativos).


* **`nx.shortest_path_length(G, source, target, weight=None)`:** devuelve directamente la longitud o coste mínimo (entero o flotante).
* **`nx.all_simple_paths(G, source, target, cutoff=None)`:** genera todos los caminos simples entre `source` y `target`. Es muy recomendable fijar `cutoff` (máximo número de aristas) para evitar explosiones combinatorias en grafos densos.

```python
print("¿Existe camino de A a E?:", nx.has_path(G, "A", "E"))
print("¿Existe camino de E a A?:", nx.has_path(G, "E", "A"))

# Camino más corto por número de saltos
ruta_saltos = nx.shortest_path(G, source="A", target="E")
print("Camino mínimo (saltos):", ruta_saltos, "-> saltos:", len(ruta_saltos) - 1)

# Camino más corto ponderado por 'peso'
ruta_peso = nx.shortest_path(G, source="A", target="E", weight="peso")
coste_peso = nx.shortest_path_length(G, source="A", target="E", weight="peso")
print("Camino mínimo (peso):", ruta_peso, "-> coste total:", coste_peso)

# Caminos simples de como máximo 3 saltos entre A y E
caminos_simples = list(nx.all_simple_paths(G, source="A", target="E", cutoff=3))
print("Caminos simples (<= 3 saltos):", caminos_simples)

```

---

## 3. Ciclos en grafos

Detectar o enumerar ciclos es habitual para revisar bucles de retroalimentación, dependencias circulares o recorridos cerrados:

* **`nx.find_cycle(G, source=None, orientation="original")`:** busca un ciclo y devuelve una lista de aristas que lo forman (o lanza `nx.NetworkXNoCycle` si no encuentra ninguno).
* **`nx.simple_cycles(G)`:** generador que produce los **ciclos simples** (sin repetir nodos salvo el inicio/fin) de un grafo dirigido (`DiGraph` / `MultiDiGraph`).

```python
G_ciclos = nx.DiGraph()
G_ciclos.add_edges_from([
    ("N1", "N2"),
    ("N2", "N3"),
    ("N3", "N1"),  # Ciclo simple N1 -> N2 -> N3 -> N1
    ("N3", "N4"),
])

print("Ciclos simples encontrados:", list(nx.simple_cycles(G_ciclos)))

```

> **Precaución con `nx.simple_cycles(G)`:** en grafos grandes o muy conectados, el número de ciclos simples puede crecer exponencialmente. En esos casos conviene acotar el análisis o filtrar primero el grafo.

---

## 4. Componentes conexas: débiles vs. fuertes

Cuando un grafo no está completamente conectado en un único bloque, se divide en **componentes conexas**. En grafos dirigidos (`DiGraph`) existen dos nociones distintas que conviene no confundir:

1. **Componentes débilmente conexas (`nx.weakly_connected_components(G)`):** consideran el grafo como si las aristas no tuvieran dirección. Dos nodos están en la misma componente débil si existe algún camino entre ellos ignorando el sentido de las flechas.
2. **Componentes fuertemente conexas (`nx.strongly_connected_components(G)`):** exigen **alcanzabilidad mutua** dirigida: para cualquier par `(u, v)` dentro de la componente, existe un camino dirigido de `u` a `v` **y** otro camino dirigido de `v` a `u`.

```python
# En G (definido en el apartado 1), {"A", "B", "C", "D", "E"} y {"F", "G"} están desconectados
debiles = list(nx.weakly_connected_components(G))
fuertes = list(nx.strongly_connected_components(G))

print("Componentes débilmente conexas:", debiles)
print("Componentes fuertemente conexas:", fuertes)

# Si necesitas trabajar con cada componente como un subgrafo independiente:
subgrafos_fuertes = [G.subgraph(c).copy() for c in fuertes]
print("Nº de componentes fuertemente conexas:", len(subgrafos_fuertes))

```
