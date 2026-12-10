import csv
import random
from itertools import combinations
from pathlib import Path

COLUMNAS_PROYECTOS = ["p1", "p2", "p3", "p4"]
RUTA_BASE = Path(__file__).resolve().parent
RUTA_CSV_POR_DEFECTO = RUTA_BASE / "repartos.csv"


def avisar_fichero_no_encontrado(ruta_csv: Path) -> None:
    ruta_resuelta = ruta_csv.resolve()
    print(f"\n[!] AVISO: No se ha encontrado el fichero CSV '{ruta_resuelta}'.")
    print(f"    Carpeta del script: {RUTA_BASE}")
    print(f"    Directorio de trabajo actual: {Path.cwd()}")
    print("    Comprueba que el archivo exista, que el nombre no tenga doble extensión")
    print("    (por ejemplo 'repartos.csv.csv') o usa la opción 3 del menú para indicar su ruta.")


def cargar_datos(ruta_csv: Path) -> tuple[list[str], dict[str, dict[str, str]], list[str]]:
    """
    Devuelve:
      - lista de alumnos en orden
      - diccionario {alumno: {proyecto: grupo}}
      - lista de proyectos ya con algún reparto registrado (en orden)
    """
    alumnos: list[str] = []
    historial: dict[str, dict[str, str]] = {}
    proyectos_registrados: set[str] = set()

    with ruta_csv.open(mode="r", encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            nombre = (fila.get("alumno") or "").strip()
            if not nombre:
                continue
            if nombre not in historial:
                alumnos.append(nombre)
                historial[nombre] = {}

            for col in COLUMNAS_PROYECTOS:
                valor = (fila.get(col) or "").strip()
                if valor:
                    historial[nombre][col] = valor
                    proyectos_registrados.add(col)

    orden_proyectos = [c for c in COLUMNAS_PROYECTOS if c in proyectos_registrados]
    return alumnos, historial, orden_proyectos


def obtener_siguiente_proyecto(orden_proyectos: list[str]) -> str | None:
    for col in COLUMNAS_PROYECTOS:
        if col not in orden_proyectos:
            return col
    return None


def construir_parejas_previas(historial: dict[str, dict[str, str]]) -> set[tuple[str, str]]:
    """Construye todas las parejas que ya coincidieron en cualquier proyecto previo."""
    parejas: set[tuple[str, str]] = set()

    for col in COLUMNAS_PROYECTOS:
        por_grupo: dict[str, list[str]] = {}
        for alumno, datos in historial.items():
            grupo = datos.get(col)
            if grupo:
                por_grupo.setdefault(grupo, []).append(alumno)

        for miembros in por_grupo.values():
            for a, b in combinations(sorted(miembros), 2):
                parejas.add((a, b))

    return parejas


def calcular_tamanos_min_grupos4(total: int) -> list[int]:
    """
    Devuelve los tamaños de grupo priorizando grupos de 3 y usando
    el menor número posible de grupos de 4 (ej. 22 -> [3, 3, 3, 3, 3, 3, 4]).
    """
    if total <= 0:
        return []
    if total < 3:
        return [total]
    if total == 4:
        return [4]

    for k in range(total // 4 + 1):
        restante = total - 4 * k
        if restante >= 0 and restante % 3 == 0:
            num_tres = restante // 3
            return [3] * num_tres + [4] * k

    num_tres = total // 3
    resto = total % 3
    tamanos = [3] * num_tres
    if resto:
        tamanos.append(resto)
    return tamanos


def formar_grupos(lista_ordenada: list[str], tamanos: list[int]) -> list[list[str]]:
    grupos: list[list[str]] = []
    idx = 0
    for tam in tamanos:
        grupos.append(lista_ordenada[idx : idx + tam])
        idx += tam
    return grupos


def contar_repeticiones(grupos: list[list[str]], parejas_previas: set[tuple[str, str]]) -> int:
    repeticiones = 0
    for grupo in grupos:
        for a, b in combinations(sorted(grupo), 2):
            if (a, b) in parejas_previas:
                repeticiones += 1
    return repeticiones


def guardar_csv(
    ruta_salida: Path,
    alumnos: list[str],
    historial: dict[str, dict[str, str]],
) -> None:
    cabecera = ["alumno", *COLUMNAS_PROYECTOS]
    with ruta_salida.open(mode="w", encoding="utf-8", newline="") as f:
        escritor = csv.writer(f)
        escritor.writerow(cabecera)
        for alumno in alumnos:
            fila = [alumno] + [historial[alumno].get(col, "") for col in COLUMNAS_PROYECTOS]
            escritor.writerow(fila)


def visualizar_repartos(ruta_csv: Path) -> None:
    if not ruta_csv.exists():
        avisar_fichero_no_encontrado(ruta_csv)
        return

    alumnos, historial, orden_proyectos = cargar_datos(ruta_csv)
    if not alumnos:
        print(f"\n[!] AVISO: El fichero '{ruta_csv.resolve()}' no contiene alumnos.")
        return

    print(f"\n=== REPARTOS REGISTRADOS ({ruta_csv.resolve()}) ===")
    print(f"Total de alumnos: {len(alumnos)}")

    if not orden_proyectos:
        print("Aún no hay ningún proyecto asignado (p1..p4 vacíos).")
        return

    for proy in orden_proyectos:
        grupos_map: dict[str, list[str]] = {}
        sin_asignar: list[str] = []
        for alumno in alumnos:
            g = historial[alumno].get(proy)
            if g:
                grupos_map.setdefault(g, []).append(alumno)
            else:
                sin_asignar.append(alumno)

        print(f"\n--- Proyecto {proy.upper()} ---")
        for grupo in sorted(grupos_map.keys(), key=lambda x: (len(x), x)):
            miembros = grupos_map[grupo]
            print(f"  {grupo} ({len(miembros)}): {', '.join(miembros)}")
        if sin_asignar:
            print(f"  Sin asignar: {', '.join(sin_asignar)}")


def crear_siguiente_reparto(
    ruta_entrada: Path,
    intentos: int = 10000,
    semilla: int | None = None,
) -> None:
    if not ruta_entrada.exists():
        avisar_fichero_no_encontrado(ruta_entrada)
        return

    alumnos, historial, orden_proyectos = cargar_datos(ruta_entrada)
    if not alumnos:
        print(f"\n[!] AVISO: No hay alumnos en '{ruta_entrada.resolve()}'.")
        return

    siguiente = obtener_siguiente_proyecto(orden_proyectos)
    if not siguiente:
        print("\n[!] Ya están completados los 4 proyectos (p1, p2, p3 y p4).")
        return

    rng = random.Random(semilla)
    parejas_previas = construir_parejas_previas(historial)
    tamanos = calcular_tamanos_min_grupos4(len(alumnos))

    mejor_grupos: list[list[str]] = []
    menor_choque = float("inf")

    candidatos = alumnos[:]
    for _ in range(intentos):
        rng.shuffle(candidatos)
        grupos = formar_grupos(candidatos, tamanos)
        choques = contar_repeticiones(grupos, parejas_previas)

        if choques < menor_choque:
            menor_choque = choques
            mejor_grupos = [sorted(g) for g in grupos]
            if menor_choque == 0:
                break

    for i, grupo in enumerate(mejor_grupos, start=1):
        etiqueta = f"G{i}"
        for alumno in grupo:
            historial[alumno][siguiente] = etiqueta

    ruta_salida = ruta_entrada.with_name(f"repartos_hasta_{siguiente}.csv")
    guardar_csv(ruta_salida, alumnos, historial)

    print(f"\n=== NUEVO REPARTO GENERADO: {siguiente.upper()} ===")
    print(f"Fichero guardado en: {ruta_salida.resolve()}")
    print(f"Tamaños de grupo: {tamanos} (grupos de 4: {tamanos.count(4)})")
    print(f"Parejas repetidas respecto a proyectos anteriores: {menor_choque}")
    for i, grupo in enumerate(mejor_grupos, start=1):
        print(f"  G{i} ({len(grupo)}): {', '.join(grupo)}")


def seleccionar_fichero_csv() -> Path:
    nueva = input("Introduce la ruta del CSV: ").strip().strip('"').strip("'")
    if not nueva:
        print("[!] No se introdujo ninguna ruta; se mantiene el fichero actual.")
        return RUTA_CSV_POR_DEFECTO

    ruta_candidata = Path(nueva)
    if not ruta_candidata.is_absolute():
        ruta_candidata = RUTA_BASE / ruta_candidata

    if not ruta_candidata.exists():
        avisar_fichero_no_encontrado(ruta_candidata)
    else:
        print(f"[OK] Fichero seleccionado: {ruta_candidata.resolve()}")
    return ruta_candidata


def menu(ruta_csv: Path = RUTA_CSV_POR_DEFECTO) -> None:
    if not ruta_csv.exists():
        avisar_fichero_no_encontrado(ruta_csv)

    while True:
        print("\n==============================")
        print("   GESTOR DE GRUPOS (P1 - P4)")
        print("==============================")
        print(f"Fichero activo: {ruta_csv.resolve()}")
        print("1. Crear reparto del siguiente proyecto")
        print("2. Visualizar repartos hasta ahora")
        print("3. Cambiar fichero CSV de trabajo")
        print("0. Salir")

        opcion = input("\nElige una opción: ").strip()

        if opcion == "1":
            crear_siguiente_reparto(ruta_csv)
        elif opcion == "2":
            visualizar_repartos(ruta_csv)
        elif opcion == "3":
            ruta_seleccionada = seleccionar_fichero_csv()
            if ruta_seleccionada.exists():
                ruta_csv = ruta_seleccionada
        elif opcion == "0":
            print("¡Hasta luego!")
            break
        else:
            print("[!] Opción no válida.")


if __name__ == "__main__":
    menu(RUTA_CSV_POR_DEFECTO)