```
------------- ESPECIALIZACIÓN EN INTELIGENCIA ARTIFICIAL Y BIG DATA -------------
---------------------------------------------------------------------------------

Módulo:                     SISTEMAS DE BIG DATA
Profesor:                   Víctor J. González
Unidad de Trabajo:          UT03. Grafos, algoritmia y redes complejas
Apartado:                   2.- Bases de datos orientadas a grafos: Neo4j
Resultados de aprendizaje:  ?
```

# 1.- Bases de datos orientadas a grafos: Neo4j

## 1.- Arquitectura básica y conexión desde Python

### 1.1.- Conceptos clave de arquitectura

A diferencia de los motores que exponen únicamente una interfaz web o HTTP pesada para consultas de aplicación, Neo4j utiliza un protocolo binario específico para el intercambio de mensajes y resultados.

- **Instancia y base de datos lógica**: una instancia de Neo4j puede alojar bases de datos lógicas (por ejemplo, `neo4j` por defecto). Todo el grafo que construyas en este bloque vivirá dentro de la base de datos seleccionada en tu sesión.
- **Protocolo Bolt**: protocolo binario de transporte de Neo4j (por defecto en el puerto `7687`, esquema `bolt://` o `neo4j://`). Transporta sentencias **Cypher**, parámetros tipados y registros devueltos con menor sobrecarga que un formato textual.
- **Driver (`GraphDatabase.driver`)**: objeto central del *driver* oficial de Python. Mantiene un *pool* de conexiones TCP/Bolt hacia el servidor y gestiona el enrutamiento. Es costoso de inicializar y **ligero de reutilizar**, por lo que debes instanciarlo una vez en el ciclo de vida de tu aplicación y cerrarlo con `.close()` al terminar.
- **Sesión (`driver.session(...)`)**: canal lógico de trabajo sobre una base de datos concreta. Las sesiones son económicas de abrir y cerrar; no deben compartirse de forma concurrente entre hilos sin control.
- **Transacciones (`execute_read` / `execute_write`)**: unidad atómica de ejecución (cumple propiedades ACID). Distinguir entre **lectura** (`execute_read`) y **escritura** (`execute_write`) permite que el *driver* aplique reintentos automáticos ante fallos transitorios y dirija cada operación al rol adecuado si el despliegue crece a un clúster.

![Comunicación de la aplicación con Neo4j](arquitectura.png)

Para interactuar con la base de datos podemos hacerlo desde la interfaz web que proporciona (por defecto en el puerto `7474`) o bien programáticamente usando el protocolo Bolt.

![Interfaz Web Neo4j](interfaz_web.png)

### 1.2.- Conexión desde Python


Para conectar Python con Neo4j necesitamos instalar el driver oficial con `!pip install neo4j`.

El primer paso es inicializar le driver usando el objeto `GraphDatabase.driver`, el cual gestiona el pool de conexiones. 

```python
from neo4j import GraphDatabase

# Configuración de credenciales
URI = "neo4j://localhost:7687"
AUTH = ("neo4j", "tu_contraseña_aqui")

# Crear la instancia del driver
driver = GraphDatabase.driver(URI, auth=AUTH)

# Verificar que la conexión funciona correctamente
try:
    driver.verify_connectivity()
    print("Conexión exitosa a Neo4j")
except Exception as e:
    print(f"Error al conectar: {e}")
```

A partir de aquí ya podremos interactuar con Neo4j lanzando las consultas mediante la función `driver.execute_query()`, ya que se encarga de abrir las sesiones automáticamente.

Aunque en el siguiente apartado veremos con más detalle como trabajar con Neo4j, observa cómo es el código para lanzar una consulta de creación de un nodo  Python:

```python
query_crear = """
  CREATE (p:Persona {nombre: $nombre, edad: $edad})
  RETURN p
"""

# Ejecutamos pasando los parámetros de forma segura (evita inyección Cypher)
records, summary, keys = driver.execute_query(
    query_crear,
    nombre="Ana",
    edad=29,
    database_="neo4j"
)

print(f"Nodos creados: {summary.counters.nodes_created}")
```
En el siguiente ejemplo puedes ver cómo lanzar una operación de lectura en la base de datos:

```python
query_leer = """
  MATCH (p:Persona)
  WHERE p.edad >= $edad_minima
  RETURN p.nombre AS Nombre, p.edad AS Edad
"""

records, summary, keys = driver.execute_query(
    query_leer,
    edad_minima=20,
    database_="neo4j"
)

# Iterar sobre los resultados
for record in records:
    print(f"Nombre: {record['Nombre']} - Edad: {record['Edad']}")
```

Una característica de Neo4j es que podemos transformar el resultado directamente a Pandas usando `result_transformer_`, tal como puedes ver en el siguiente ejemplo:

```python
import pandas as pd
from neo4j import Result

query = """
  MATCH (p:Persona)
  RETURN p.nombre AS Nombre, p.edad AS Edad
"""

# Transformar directamente a DataFrame de Pandas
df = driver.execute_query(
    query,
    database_="neo4j",
    result_transformer_=Result.to_df
)

# Mostrar tabla
df.head()
```

Cuando finalicemos el trabajo en Neo4j, es una buena práctica cerrar el driver para liberar los recursos y conexiones abiertas:

```python
driver.close()
print("Conexión cerrada.")
```




## 2. Modelado del grafo de propiedades

Vamos a profundizar en el manejo de Neo4j almacenando los **datos de una red social**, algo que se adapta muy bien a este tipo de bases de datos ya que son datos fuertemente relacionados.

Neo4j utiliza el modelo de **Grafo de Propiedades Etiquetadas (Labeled Property Graph)**, donde tanto los nodos como las relaciones pueden tener etiquetas asociadas. Por lo tanto, antes de escribir una sola línea de código para insertar datos, conviene diseñar qué elementos serán nodos, cuáles serán relaciones y qué información viajará como propiedades.

### 2.1.- Los 4 elementos básicos

En Neo4j tenemos 4 tipos de elementos básicos:

1. **Nodos `()`:** representan las entidades del dominio (sustantivos). Equivalen de forma aproximada a las filas de una tabla en SQL.
2. **Etiquetas (`:Label`):** agrupan nodos del mismo tipo (como el nombre de una tabla, pero un mismo nodo puede tener varias etiquetas a la vez). Por convención se escriben en `PascalCase` y en singular (`:Usuario`, `:Post`).
3. **Relaciones `-[:TIPO]->`:** conectan dos nodos y representan acciones o vínculos (verbos). En Neo4j **siempre tienen un tipo y una dirección** (aunque al consultarlas podamos recorrerlas en ambos sentidos). Por convención se escriben en `MAYUSCULAS_CON_GUIONES_BAJOS`.
4. **Propiedades `{clave: valor}`:** pares clave-valor que almacenan los atributos tanto de los **nodos** como de las **relaciones**.


### 2.2.- Diseño del esquema de nuestra red social

Para esta práctica modelaremos una red social sencilla con tres tipos de nodos y cuatro tipos de relaciones.

**Nodos**

| Etiqueta   | Qué representa                               | Propiedades                                    |
| ---------- | -------------------------------------------- | ---------------------------------------------- |
| `:Usuario` | Una cuenta registrada en la plataforma       | `username` (único), `nombre`, `edad`, `ciudad` |
| `:Post`    | Una publicación creada por un usuario        | `id` (único), `texto`, `fecha`                 |
| `:Hashtag` | Una etiqueta temática usada en publicaciones | `nombre` (único, en minúsculas)                |

**Relaciones**

| Patrón (Origen → Destino)              | Significado                            | Propiedades     |
| -------------------------------------- | -------------------------------------- | --------------- |
| `(:Usuario)-[:SIGUE]->(:Usuario)`      | Un usuario sigue a otro (asimétrica)   | `desde` (fecha) |
| `(:Usuario)-[:PUBLICA]->(:Post)`       | Autoría de una publicación             | *(ninguna)*     |
| `(:Usuario)-[:DA_LIKE]->(:Post)`       | Un usuario marca "me gusta" en un post | `fecha`         |
| `(:Post)-[:TIENE_HASHTAG]->(:Hashtag)` | Clasificación temática de un post      | *(ninguna)*     |


Una duda que te puede surgir al ver los datos anteriores es ¿por qué no guardar los *hashtags* simplemente como una lista dentro del nodo `:Post` (por ejemplo, `hashtags: ["python", "neo4j"]`)?.

Si lo pusiéramos **como propiedad** para encontrar todos los posts con `#neo4j` o descubrir qué otros *hashtags* se usan junto a él, la base de datos tendría que recorrer y filtrar nodos continuamente. En cambio, si lo ponemos **como nodo independiete:** dos posts que comparten `#neo4j` apuntan físicamente al mismo nodo `(:Hashtag {nombre: "neo4j"})`. Saltar de un post a otros posts relacionados es instantáneo, sin necesidad de hacer *JOINs* ni escaneos completos.

Como **regla práctica:** Si vas a agrupar, buscar conexiones o hacer recomendaciones a partir de un dato (como un hashtag, una ciudad o una categoría), suele merecer la pena convertirlo en **nodo**. Si solo es un dato descriptivo (como el texto de un post o una fecha), déjalo como **propiedad**.


Con la relación anterior de nodos y relaciones, así se vería una pequeña escena de nuestra red social (Ana publica un post sobre Neo4j y Bruno le da *like*):

```cypher
(:Usuario {username: "ana_dev", nombre: "Ana", edad: 28, ciudad: "León"})
  -[:PUBLICA]->
(:Post {id: "p101", texto: "Empezando con grafos en clase", fecha: "2026-11-20"})
  -[:TIENE_HASHTAG]->
(:Hashtag {nombre: "neo4j"})

(:Usuario {username: "bruno_g", nombre: "Bruno", edad: 24, ciudad: "Madrid"})
  -[:DA_LIKE {fecha: "2026-11-21"}]->
(:Post {id: "p101"})
```


## 3.- Restricciones e ingesta de nodos desde Python

Antes de empezar a cargar datos en Neo4j, hay dos reglas de oro cuando se trabaja desde scripts o notebooks de Python: **proteger los identificadores únicos** y **escribir consultas idempotentes** (es decir, que puedas ejecutar múltiples veces seguidas sin duplicar nodos).

### 3.1. Restricciones de unicidad (`CREATE CONSTRAINT`)

En Neo4j no existe un esquema rígido como en SQL, pero sí podemos definir **restricciones de unicidad**. Al crear una restricción sobre `username` en `:Usuario`, conseguimos dos cosas a la vez:

1. Neo4j impide crear dos usuarios con el mismo `username`.
2. Se crea automáticamente un **índice**, lo que acelera enormemente las búsquedas y la creación de relaciones posteriores.

```python
restricciones = [
    "CREATE CONSTRAINT usuario_unico IF NOT EXISTS FOR (u:Usuario) REQUIRE u.username IS UNIQUE",
    "CREATE CONSTRAINT post_unico IF NOT EXISTS FOR (p:Post) REQUIRE p.id IS UNIQUE",
    "CREATE CONSTRAINT hashtag_unico IF NOT EXISTS FOR (h:Hashtag) REQUIRE h.nombre IS UNIQUE"
]

for query in restricciones:
    driver.execute_query(query, database_="neo4j")

print("Restricciones creadas correctamente.")
```

La cláusula `IF NOT EXISTS` evita que el código lance un error si vuelves a ejecutar la celda.



### 3.2. `CREATE` frente a `MERGE` y uso de parámetros (`$`)

Cuando vamos a crear un nodo nuevo tenemos la posibilidad de usar `CREATE` o `MERGE`.

- **`CREATE`** siempre crea un nodo nuevo. Si ejecutas el script dos veces, duplicará los datos (o fallará si hay una restricción de unicidad).
- **`MERGE`** funciona como un *"búscalo y, si no existe, créalo"*. Es la opción recomendada para cargar datos desde Python ya que en caso de ejecutar más de una vez el código evitaremos duplicidades en los datos.

Observa el código para insertar un nodo en la base de datos:

```python
query = """
  MERGE (u:Usuario {username: $username})
  SET u.nombre = $nombre,
      u.edad = $edad,
      u.ciudad = $ciudad
"""

driver.execute_query(
    query,
    username="ana_dev",
    nombre="Ana",
    edad=28,
    ciudad="León",
    database_="neo4j"
)
```

Un aspecto relevante del ejemplo anterior es que los valores que vamos a almacenar en la base de datos no se incluyen directamente en la cadena de consulta (por ejemplo, mediante una f-string), sino que utilizamos los parámetros de Cypher ¨(`$variable`). Aunque no es obligatorio, es una muy buena práctica ya que evita inyecciones de código y permite a Neo4j reutilizar el plan de ejecución de la consulta.

También observa que indicamos el `username` en el `MERGE`, mientras que el resto de propiedades las ponemos en el `SET`. Lo que hay dentro del `MERGE` es lo que utiliza Neo4j para buscar el nodo y, si esos datos coinciden, sobreescribirlo. Si pusiéramos, por ejemplo, la edad dentro del `MERGE` y mañana cambia la edad de Ana, Neo4j intentaría crear un nodo nuevo en lugar de actualizar el existente.


### 3.3. Carga masiva eficiente con `UNWIND`

Si tienes 500 usuarios en una lista de Python, hacer un bucle `for` lanzando 500 consultas individuales a Neo4j es muy lento por el coste de red. La solución más conveniente es pasar la lista completa como un único parámetro y descomponerla dentro de Cypher con **`UNWIND`**.

Vamos a cargar los nodos iniciales de nuestra red social (`:Usuario`, `:Post` y `:Hashtag`):

```python
usuarios = [
    {"username": "ana_dev", "nombre": "Ana", "edad": 28, "ciudad": "León"},
    {"username": "bruno_g", "nombre": "Bruno", "edad": 24, "ciudad": "Madrid"},
    {"username": "carla_m", "nombre": "Carla", "edad": 31, "ciudad": "León"},
    {"username": "david_r", "nombre": "David", "edad": 22, "ciudad": "Sevilla"},
    {"username": "elena_s", "nombre": "Elena", "edad": 29, "ciudad": "Madrid"},
]

posts = [
    {"id": "p101", "texto": "Empezando con grafos en clase", "fecha": "2026-11-20"},
    {"id": "p102", "texto": "Python y Neo4j hacen muy buen equipo", "fecha": "2026-11-21"},
    {"id": "p103", "texto": "Recomendaciones de series para el finde", "fecha": "2026-11-22"},
    {"id": "p104", "texto": "Probando consultas Cypher con UNWIND", "fecha": "2026-11-23"},
]

hashtags = [
    {"nombre": "neo4j"},
    {"nombre": "python"},
    {"nombre": "bigdata"},
    {"nombre": "series"},
]

# 1. Cargar usuarios
driver.execute_query("""
  UNWIND $lista AS fila
  MERGE (u:Usuario {username: fila.username})
  SET u.nombre = fila.nombre,
      u.edad = fila.edad,
      u.ciudad = fila.ciudad
""", lista=usuarios, database_="neo4j")

# 2. Cargar posts
driver.execute_query("""
  UNWIND $lista AS fila
  MERGE (p:Post {id: fila.id})
  SET p.texto = fila.texto,
      p.fecha = date(fila.fecha)
""", lista=posts, database_="neo4j")

# 3. Cargar hashtags
driver.execute_query("""
  UNWIND $lista AS fila
  MERGE (h:Hashtag {nombre: fila.nombre})
""", lista=hashtags, database_="neo4j")

print("Nodos cargados correctamente.")
```

Fíjate en `date(fila.fecha)` al cargar los posts: convierte el texto `"2026-11-20"` en un **tipo fecha nativo** de Neo4j, lo que después nos permitirá ordenar o filtrar por fechas sin problemas.


### 3.4. Comprobación rápida desde Python

Para verificar que los nodos están almacenados y no se han duplicado, podemos contar cuántos nodos hay de cada etiqueta:

```python
records, _, _ = driver.execute_query("""
  MATCH (n)
  RETURN labels(n) AS etiqueta, count(n) AS total
""", database_="neo4j")

for r in records:
    print(f"{r['etiqueta']}: {r['total']}")
```

La salida esperada será similar a lo siguiente:

```text
['Usuario']: 5
['Post']: 4
['Hashtag']: 4
```

Ahora mismo tenemos los nodos "flotando" de forma aislada en la base de datos. En el siguiente punto los conectaremos para dar forma a la red social.


## 4. Construcción de relaciones

Ahora que los nodos ya existen en la base de datos, vamos a conectarlos. En Neo4j, el patrón estándar para crear relaciones desde Python sigue siempre dos pasos:

1. **`MATCH`**: localizar los dos nodos que ya existen (aprovechando los índices de las restricciones que creamos en el punto 3).
2. **`MERGE`**: crear la relación entre ellos solo si no existe todavía.

Evita crear los nodos y la relación en la misma consulta de la forma `MERGE (u1:Usuario {username: ...})-[:SIGUE]->(u2:Usuario {username: ...})`. Si alguno de los nodos no existiera o tuviera una propiedad distinta, Cypher intentaría crear nodos nuevos inesperados. Localiza primero los nodos con `MATCH` y luego haz `MERGE` únicamente sobre la relación.


### 4.1. Carga de relaciones desde Python con `UNWIND`

Vamos a definir en Python las cuatro listas de relaciones de nuestra red social: quién sigue a quién, quién publicó cada post, qué *likes* se han dado y qué *hashtags* tiene cada publicación.

```python
seguimientos = [
    {"origen": "ana_dev", "destino": "bruno_g", "desde": "2025-03-10"},
    {"origen": "ana_dev", "destino": "carla_m", "desde": "2025-04-02"},
    {"origen": "bruno_g", "destino": "ana_dev", "desde": "2025-03-12"},
    {"origen": "bruno_g", "destino": "david_r", "desde": "2025-06-15"},
    {"origen": "carla_m", "destino": "elena_s", "desde": "2025-07-01"},
    {"origen": "david_r", "destino": "ana_dev", "desde": "2025-08-20"},
    {"origen": "elena_s", "destino": "ana_dev", "desde": "2025-09-05"},
]

publicaciones = [
    {"username": "ana_dev", "post_id": "p101"},
    {"username": "ana_dev", "post_id": "p104"},
    {"username": "bruno_g", "post_id": "p102"},
    {"username": "carla_m", "post_id": "p103"},
]

likes = [
    {"username": "bruno_g", "post_id": "p101", "fecha": "2026-11-20"},
    {"username": "carla_m", "post_id": "p101", "fecha": "2026-11-21"},
    {"username": "david_r", "post_id": "p101", "fecha": "2026-11-21"},
    {"username": "ana_dev", "post_id": "p102", "fecha": "2026-11-21"},
    {"username": "elena_s", "post_id": "p102", "fecha": "2026-11-22"},
    {"username": "david_r", "post_id": "p103", "fecha": "2026-11-22"},
    {"username": "bruno_g", "post_id": "p104", "fecha": "2026-11-23"},
]

etiquetas_post = [
    {"post_id": "p101", "hashtag": "neo4j"},
    {"post_id": "p101", "hashtag": "bigdata"},
    {"post_id": "p102", "hashtag": "python"},
    {"post_id": "p102", "hashtag": "neo4j"},
    {"post_id": "p103", "hashtag": "series"},
    {"post_id": "p104", "hashtag": "neo4j"},
    {"post_id": "p104", "hashtag": "python"},
]
```

Ahora ejecutamos las cuatro consultas de carga. Fíjate en cómo las relaciones `:SIGUE` y `:DA_LIKE` guardan sus propias **propiedades** (`desde` y `fecha`) usando una variable de relación (`r`) y la cláusula `SET`:

```python
# 1. Relaciones :SIGUE (con propiedad fecha 'desde')
driver.execute_query("""
  UNWIND $lista AS fila
  MATCH (u1:Usuario {username: fila.origen})
  MATCH (u2:Usuario {username: fila.destino})
  MERGE (u1)-[r:SIGUE]->(u2)
  SET r.desde = date(fila.desde)
""", lista=seguimientos, database_="neo4j")

# 2. Relaciones :PUBLICA
driver.execute_query("""
  UNWIND $lista AS fila
  MATCH (u:Usuario {username: fila.username})
  MATCH (p:Post {id: fila.post_id})
  MERGE (u)-[:PUBLICA]->(p)
""", lista=publicaciones, database_="neo4j")

# 3. Relaciones :DA_LIKE (con propiedad 'fecha')
driver.execute_query("""
  UNWIND $lista AS fila
  MATCH (u:Usuario {username: fila.username})
  MATCH (p:Post {id: fila.post_id})
  MERGE (u)-[r:DA_LIKE]->(p)
  SET r.fecha = date(fila.fecha)
""", lista=likes, database_="neo4j")

# 4. Relaciones :TIENE_HASHTAG
driver.execute_query("""
  UNWIND $lista AS fila
  MATCH (p:Post {id: fila.post_id})
  MATCH (h:Hashtag {nombre: fila.hashtag})
  MERGE (p)-[:TIENE_HASHTAG]->(h)
""", lista=etiquetas_post, database_="neo4j")

print("Relaciones creadas correctamente.")
```


### 4.2. Comprobación desde Python

Podemos verificar cuántas relaciones de cada tipo se han creado usando `type(r)`:

```python
records, _, _ = driver.execute_query("""
  MATCH ()-[r]->()
  RETURN type(r) AS tipo, count(r) AS total
  ORDER BY total DESC
""", database_="neo4j")

for r in records:
    print(f"{r['tipo']}: {r['total']}")
```

Salida esperada:

```text
SIGUE: 7
DA_LIKE: 7
TIENE_HASHTAG: 7
PUBLICA: 4
```

### 4.3. Comprobación visual en Neo4j Browser

Una de las mayores ventajas de Neo4j es poder inspeccionar el grafo visualmente. Si abres **Neo4j Browser** (recuerda que por defecto se encuentra en el puerto 7474) y ejecutas esta consulta:

```cypher
  MATCH (n)
  OPTIONAL MATCH (n)-[r]->(m)
  RETURN n, r, m
  LIMIT 25
```

![Grafo cargado](grafo_cargado.png)

Como nuestro grafo es pequeño (13 nodos y 25 relaciones), verás la red social completa en pantalla. También puedes ejecutar `CALL db.schema.visualization()` para ver el **esquema resumido** de etiquetas y tipos de relaciones que acaban de construir.

![Esquema](esquema.png)


## 5. Consultas básicas y agregaciones desde Python

Con el grafo ya construido, toca extraer información. En Cypher, casi todas las consultas de lectura siguen la misma estructura que un `SELECT` de SQL, pero describiendo **patrones visuales** con flechas:

- **`MATCH`**: define el patrón de nodos y relaciones que queremos buscar.
- **`WHERE`**: filtra los resultados según propiedades o condiciones.
- **`RETURN`**: indica qué campos o cálculos queremos devolver.


### 5.1. Lectura de patrones y filtrado (`MATCH`, `WHERE`, `RETURN`)

Empecemos por dos consultas sencillas: filtrar nodos por una propiedad y recorrer una relación concreta.

**Ejemplo 1: Usuarios que viven en León mayores de 25 años**

```python
records, _, _ = driver.execute_query("""
  MATCH (u:Usuario)
  WHERE u.ciudad = $ciudad AND u.edad > $edad_min
  RETURN u.username AS usuario, u.nombre AS nombre, u.edad AS edad
  ORDER BY u.edad ASC
""", ciudad="León", edad_min=25, database_="neo4j")

for r in records:
    print(f"@{r['usuario']} ({r['nombre']}, {r['edad']} años)")
```

**Ejemplo 2: Posts publicados por un usuario concreto**

```python
records, _, _ = driver.execute_query("""
  MATCH (u:Usuario {username: $username})-[:PUBLICA]->(p:Post)
  RETURN p.id AS id, p.texto AS texto, p.fecha AS fecha
  ORDER BY p.fecha DESC
""", username="ana_dev", database_="neo4j")

for r in records:
    print(f"[{r['fecha']}] ({r['id']}) {r['texto']}")
```


### 5.2. Agregaciones y ordenación (`COUNT`, `ORDER BY`, `LIMIT`)

A diferencia de SQL, en Cypher **no existe la cláusula `GROUP BY**`. Cuando combinas un campo normal (como `u.username`) con una función de agregación (`count(...)`), Cypher agrupa automáticamente por los campos no agregados.

**1. Ranking de usuarios con más seguidores**

Fíjate en la dirección de la flecha: `(u)<-[:SIGUE]-(seguidor)`. Buscamos relaciones que **entran** en `u`.

```python
records, _, _ = driver.execute_query("""
  MATCH (u:Usuario)<-[:SIGUE]-(seguidor:Usuario)
  RETURN u.username AS usuario, count(seguidor) AS num_seguidores
  ORDER BY num_seguidores DESC
  LIMIT 3
""", database_="neo4j")

for r in records:
    print(f"@{r['usuario']}: {r['num_seguidores']} seguidores")
```

Salida esperada:

```text
@ana_dev: 3 seguidores
@bruno_g: 1 seguidores
@carla_m: 1 seguidores
```

**2. Posts con más *likes* (incluyendo su autor)**

Aquí encadenamos dos patrones en el mismo `MATCH`: el autor que publica el post y los usuarios que le dan *like*.

```python
records, _, _ = driver.execute_query("""
  MATCH (autor:Usuario)-[:PUBLICA]->(p:Post)<-[:DA_LIKE]-(u:Usuario)
  RETURN p.id AS post, autor.username AS autor, p.texto AS texto, count(u) AS likes
  ORDER BY likes DESC
""", database_="neo4j")

for r in records:
    print(f"{r['post']} (@{r['autor']}) -> {r['likes']} likes | \"{r['texto']}\"")
```

**3. *Hashtags* más utilizados**

```python
records, _, _ = driver.execute_query("""
  MATCH (p:Post)-[:TIENE_HASHTAG]->(h:Hashtag)
  RETURN h.nombre AS hashtag, count(p) AS usos
  ORDER BY usos DESC
""", database_="neo4j")

for r in records:
    print(f"#{r['hashtag']}: {r['usos']} posts")
```

Un detalle importante en las consultas anteriores es que si un usuario tuviera **0 seguidores** o un post tuviera **0 likes**, no aparecería en el resultado porque el patrón `MATCH` exige que exista la relación. Si quisieras incluir también los que tienen 0, sustituirías el segundo `MATCH` por `OPTIONAL MATCH` (el equivalente al `LEFT JOIN` de SQL).



### 5.3. Convertir resultados a estructuras nativas de Python

`driver.execute_query()` devuelve una tupla de tres elementos: `(records, summary, keys)`. Cada elemento de `records` es un objeto `Record` del driver de Neo4j.

Si necesitas trabajar con esos datos en el resto de tu programa (por ejemplo, devolverlos en una API, guardarlos en JSON o cargarlos en un DataFrame de Pandas), lo más práctico es transformarlos a una **lista de diccionarios** usando `.data()`:

```python
records, _, _ = driver.execute_query("""
  MATCH (p:Post)-[:TIENE_HASHTAG]->(h:Hashtag)
  RETURN p.id AS post_id, p.texto AS texto, collect(h.nombre) AS hashtags
""", database_="neo4j")

# Transformación a lista de diccionarios estándar de Python
resultados = [r.data() for r in records]

for item in resultados:
    print(item)
```

Salida esperada:

```python
{'post_id': 'p101', 'texto': 'Empezando con grafos en clase', 'hashtags': ['neo4j', 'bigdata']}
{'post_id': 'p102', 'texto': 'Python y Neo4j hacen muy buen equipo', 'hashtags': ['python', 'neo4j']}
{'post_id': 'p103', 'texto': 'Recomendaciones de series para el finde', 'hashtags': ['series']}
{'post_id': 'p104', 'texto': 'Probando consultas Cypher con UNWIND', 'hashtags': ['neo4j', 'python']}

```

Fíjate en la función **`collect(h.nombre)`**: agrupa todos los *hashtags* de un mismo post directamente en una lista de Python, evitando tener filas repetidas por cada etiqueta.


## 6. Consultas avanzadas de grafos: recomendaciones y caminos

Aquí es donde Neo4j marca la diferencia frente a una base de datos relacional. En SQL, calcular "amigos de amigos" o el camino más corto entre dos usuarios requiere múltiples `JOIN`s costosos o consultas recursivas complejas. En Cypher basta con alargar el patrón de flechas.


### 6.1. Patrones de varios saltos (amigos de amigos)

Para encontrar cuentas a las que siguen las personas que tú sigues (distancia 2), encadenamos dos relaciones `:SIGUE`. Eso sí, hay que añadir dos filtros clave en el `WHERE`:

1. `u <> sugerido`: evitar que el usuario se recomiende a sí mismo (si hay seguimiento mutuo).
2. `NOT (u)-[:SIGUE]->(sugerido)`: descartar cuentas a las que el usuario ya sigue.

```python
records, _, _ = driver.execute_query("""
  MATCH (u:Usuario {username: $username})-[:SIGUE]->(amigo:Usuario)-[:SIGUE]->(sugerido:Usuario)
  WHERE u <> sugerido AND NOT (u)-[:SIGUE]->(sugerido)
  RETURN sugerido.username AS recomendacion,
        collect(amigo.username) AS en_comun,
        count(amigo) AS fuerza
  ORDER BY fuerza DESC
""", username="ana_dev", database_="neo4j")

for r in records:
    print(f"Sugerir @{r['recomendacion']} (seguido por: {', '.join(r['en_comun'])})")
```

Salida esperada:

```text
Sugerir @david_r (seguido por: bruno_g)
Sugerir @elena_s (seguido por: carla_m)
```

Si quisieras buscar conexiones entre 2 y 3 saltos sin escribir todas las flechas, Cypher permite rangos de longitud variable: `(u)-[:SIGUE*2..3]->(sugerido)`.


### 6.2. Motor de recomendación de posts por *hashtags* de interés

Una técnica clásica de recomendación basada en contenido consiste en mirar qué *hashtags* tienen los posts a los que un usuario ya dio *like*, y buscar **otros posts** que compartan esos mismos *hashtags*.

En la consulta filtramos para no recomendar posts que el usuario ya haya publicado ni posts a los que ya dio *like*, y ordenamos por el número de *hashtags* en común (`relevancia`):

```python
records, _, _ = driver.execute_query("""
  MATCH (u:Usuario {username: $username})-[:DA_LIKE]->(:Post)-[:TIENE_HASHTAG]->(h:Hashtag)<-[:TIENE_HASHTAG]-(p_rec:Post)
  WHERE NOT (u)-[:DA_LIKE]->(p_rec) AND NOT (u)-[:PUBLICA]->(p_rec)
  RETURN p_rec.id AS post_id,
        p_rec.texto AS texto,
        collect(DISTINCT h.nombre) AS hashtags_comunes,
        count(DISTINCT h) AS relevancia
  ORDER BY relevancia DESC
""", username="elena_s", database_="neo4j")

for r in records:
    print(f"[{r['relevancia']} en común] {r['post_id']}: \"{r['texto']}\" (#{', #'.join(r['hashtags_comunes'])})")
```

Salida esperada para `@elena_s` (que dio *like* a `p102` con `#python` y `#neo4j`):

```text
[2 en común] p104: "Probando consultas Cypher con UNWIND" (#neo4j, #python)
[1 en común] p101: "Empezando con grafos en clase" (#neo4j)
```

### 6.3. Caminos más cortos (`shortestPath`)

Para calcular los **grados de separación** entre dos usuarios (por ejemplo, cuántos saltos de `:SIGUE` separan a `@carla_m` de `@david_r`), Neo4j incluye la función `shortestPath()`.

Al guardar el resultado en una variable de camino `camino = shortestPath(...)`, podemos inspeccionar su longitud con `length(camino)` y extraer los nodos que lo componen con `nodes(camino)`:

```python
records, _, _ = driver.execute_query("""
  MATCH (u1:Usuario {username: $origen}), (u2:Usuario {username: $destino}),
        camino = shortestPath((u1)-[:SIGUE*..6]->(u2))
  RETURN length(camino) AS saltos,
        [n IN nodes(camino) | n.username] AS ruta
""", origen="carla_m", destino="david_r", database_="neo4j")

for r in records:
    ruta_str = " -> ".join(f"@{u}" for u in r["ruta"])
    print(f"Distancia: {r['saltos']} saltos | Ruta: {ruta_str}")
```

Salida esperada:

```text
Distancia: 4 saltos | Ruta: @carla_m -> @elena_s -> @ana_dev -> @bruno_g -> @david_r
```

Fíjate en dos detalles útiles de esta consulta:

- `[:SIGUE*..6]` limita la búsqueda a un máximo de 6 saltos. Poner un límite superior es una buena práctica para evitar que una consulta recorra millones de nodos en grafos grandes.
- `[n IN nodes(camino) | n.username]` es una **comprensión de lista** en Cypher (muy parecida a las de Python) para devolver solo los `username` en lugar de los objetos nodo completos.



## 7. Actualización y borrado seguro

Una base de datos viva cambia constantemente: los usuarios editan su perfil, dejan de seguir a alguien, borran un post o eliminan su cuenta. En Neo4j, estas operaciones se realizan con `SET`, `REMOVE`, `DELETE` y `DETACH DELETE`.

### 7.1. Modificar y eliminar propiedades (`SET` y `REMOVE`)

Para modificar y eliminar propiedades disponemos de `SET` y `REMOVE`:

- **`SET`** añade una propiedad nueva o sobrescribe el valor de una existente (tanto en nodos como en relaciones).
- **`REMOVE`** elimina por completo una propiedad (o una etiqueta) de un nodo o relación.

```python
# 1. Actualizar la ciudad de un usuario y añadirle una propiedad nueva (verificado)
driver.execute_query("""
  MATCH (u:Usuario {username: $username})
  SET u.ciudad = $nueva_ciudad,
      u.verificado = true
  RETURN u.username, u.ciudad, u.verificado
""", username="david_r", nueva_ciudad="Valencia", database_="neo4j")

# 2. Eliminar una propiedad concreta con REMOVE
driver.execute_query("""
  MATCH (u:Usuario {username: $username})
  REMOVE u.verificado
""", username="david_r", database_="neo4j")
```

Hacer `SET u.verificado = null` tiene el mismo efecto que `REMOVE u.verificado`, ya que en Neo4j no existen las propiedades con valor nulo; asignar `null` borra la propiedad del nodo.


### 7.2. Borrar relaciones (`DELETE`)

Para eliminar una relación (por ejemplo, cuando un usuario deja de seguir a otro o quita un *like*), basta con localizar el patrón con `MATCH`, asignar una variable a la relación (`r`) y borrarla con `DELETE r`. Los nodos de los extremos quedan intactos.

```python
# @ana_dev deja de seguir a @carla_m
driver.execute_query("""
  MATCH (:Usuario {username: $origen})-[r:SIGUE]->(:Usuario {username: $destino})
  DELETE r
""", origen="ana_dev", destino="carla_m", database_="neo4j")
```


### 7.3. Borrar nodos: `DELETE` frente a `DETACH DELETE`

Esta es una de las reglas de integridad más importantes de Neo4j: **no puedes borrar un nodo que todavía tenga relaciones conectadas**. Si ejecutas `MATCH (p:Post {id: "p103"}) DELETE p`, Neo4j lanzará un error (`ConstraintValidationFailed`) porque `p103` tiene relaciones `:PUBLICA`, `:DA_LIKE` y `:TIENE_HASHTAG`.

Para eliminar un nodo **junto con todas sus relaciones entrantes y salientes** en un solo paso, debes usar **`DETACH DELETE`**.

```python
# Borrar un post y automáticamente todas las relaciones asociadas a él
driver.execute_query("""
  MATCH (p:Post {id: $post_id})
  DETACH DELETE p
""", post_id="p103", database_="neo4j")
```

Otra cosa con la que tienes que tener cuidado son los nodos huérfanos. Al borrar `p103`, el hashtag `#series` sigue existiendo en la base de datos como un nodo aislado (sin relaciones). Si en tu aplicación no quieres dejar *hashtags* sin usar, puedes limpiarlos con:

```cypher
MATCH (h:Hashtag)
WHERE NOT (h)<-[:TIENE_HASHTAG]-()
DELETE h
```

### 7.4. Limpieza controlada para reiniciar la práctica

Durante el desarrollo o al repetir ejercicios en clase, es muy habitual querer vaciar la base de datos por completo y volver a ejecutar los scripts de los puntos 3 y 4.

```python
# Borra TODOS los nodos y relaciones (¡solo para entornos de pruebas!)
driver.execute_query("MATCH (n) DETACH DELETE n", database_="neo4j")
print("Base de datos vaciada.")
```

Ten en cuenta que `MATCH (n) DETACH DELETE n` borra los **datos**, pero **mantiene las restricciones e índices** que creamos en el punto 3. Si algún día necesitaras eliminar también una restricción, usarías `DROP CONSTRAINT nombre_restriccion IF EXISTS`.



## 8. Batería de retos prácticos

Antes de empezar, asegúrate de tener el grafo en su estado inicial volviendo a ejecutar los scripts de carga de los **puntos 3 y 4** (por si borraste nodos o relaciones en el punto 7). Resuelve cada reto escribiendo una función en Python que ejecute la consulta Cypher con `driver.execute_query()` y muestre el resultado por consola.


### Reto 1: Usuarios inactivos (Nivel básico)

**Objetivo:** Obtener el `username` y el `nombre` de todos los usuarios que **no han publicado ningún post** todavía, ordenados alfabéticamente por `username`.

- **Pista:** Puedes resolverlo filtrando con `WHERE NOT (u)-[:PUBLICA]->(:Post)`.
- **Salida esperada:** `@david_r (David)` y `@elena_s (Elena)`.


### Reto 2: Seguimiento mutuo (Nivel intermedio)

**Objetivo:** Encontrar todas las parejas de usuarios que se siguen **mutuamente** (`A` sigue a `B` y `B` sigue a `A`). Cada pareja debe aparecer **una sola vez** en el resultado (no muestres tanto `ana_dev - bruno_g` como `bruno_g - ana_dev`).

- **Pista:** Usa un patrón con dos relaciones en sentidos opuestos entre `u1` y `u2`, y añade una condición de desigualdad en el `WHERE` (`u1.username < u2.username`) para eliminar los duplicados simétricos.
- **Salida esperada:** `@ana_dev <-> @bruno_g`.



### Reto 3: Detección de *influencers* (Nivel intermedio)

**Objetivo:** Crear un ranking de todos los usuarios mostrando para cada uno:

1. Su `username`.
2. Cuántos **seguidores** tiene.
3. Cuántos **likes totales** suman todos sus posts.

Ordena el resultado de mayor a menor número de *likes* totales (y, en caso de empate, por número de seguidores). **Todos los usuarios deben aparecer**, aunque tengan 0 seguidores o 0 *likes*.

- **Pista:** Necesitarás encadenar `OPTIONAL MATCH` para no perder a los usuarios sin posts o sin seguidores, y usar `count(DISTINCT ...)` para evitar que las combinaciones multipliquen los conteos.
- **Salida esperada (primeros puestos):**
  
  - `@ana_dev`: 3 seguidores | 4 likes totales
  - `@bruno_g`: 1 seguidor | 2 likes totales
  - `@carla_m`: 1 seguidor | 1 like total




### Reto 4: Motor de recomendación por intereses comunes (Nivel avanzado)

**Objetivo:** Dada una cuenta de usuario (pasada como parámetro `$username`, por ejemplo `"elena_s"`), recomendar **otros usuarios a los que seguir** que cumplan todas estas condiciones:

1. No es el propio usuario.
2. El usuario todavía **no** les sigue.
3. Han dado *like* a algún post que comparta al menos un **hashtag** con los posts a los que ha dado *like* el usuario objetivo.

Devuelve el `username` del usuario recomendado y la lista de *hashtags* en común por los que se le recomienda, ordenado por el número de *hashtags* compartidos de mayor a menor.

- **Pista:** Traza el camino completo en `MATCH`: `(u)-[:DA_LIKE]->(:Post)-[:TIENE_HASHTAG]->(h:Hashtag)<-[:TIENE_HASHTAG]-(:Post)<-[:DA_LIKE]-(sugerido:Usuario)` y usa `collect(DISTINCT h.nombre)`.
- **Salida esperada para `@elena_s`:**

  - `@bruno_g` (intereses comunes: `#neo4j`, `#python`)
  - `@carla_m` (intereses comunes: `#neo4j`)
  - `@david_r` (intereses comunes: `#neo4j`)


