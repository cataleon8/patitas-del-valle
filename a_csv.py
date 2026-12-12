#!/usr/bin/env python3
"""Convierte el informe de pytest (resultados.xml) en una tabla CSV que se abre en Excel.

Uso:
    python -m pytest --junitxml=resultados.xml
    python a_csv.py resultados.xml informe_pruebas.csv

tambien puedo pasar varios XML o una carpeta completa:
    python a_csv.py reportes/ informe_pruebas.csv

El CSV se guarda en UTF-8 con BOM y separador ";" para que Excel en español
lo abra directamente en columnas. Usa --delimiter , si prefieres comas.
"""

from __future__ import annotations

import argparse
import csv
import glob
import re
import sys
from pathlib import Path
from typing import Iterator
from xml.etree import ElementTree as ET


COLUMNAS = [
    "Aplicación",
    "Archivo",
    "Clase",
    "Prueba",
    "Estado",
    "Duración (s)",
    "Mensaje",
    "Detalle",
    "Fecha ejecución",
]

ESTADOS = {
    "failure": "FALLIDA",
    "error": "ERROR",
    "skipped": "OMITIDA",
}

NOMBRES_GENERICOS = {
    "resultado",
    "resultados",
    "result",
    "results",
    "informe",
    "reporte",
    "report",
    "junit",
    "pytest",
    "test-results",
    "test_results",
}


def _tag(elemento: ET.Element) -> str:
    """Devuelve el nombre de la etiqueta sin el namespace XML."""
    return elemento.tag.rsplit("}", 1)[-1]


def _hijo(elemento: ET.Element, nombre: str) -> ET.Element | None:
    for hijo in elemento:
        if _tag(hijo) == nombre:
            return hijo
    return None


def _texto(elemento: ET.Element | None) -> str:
    if elemento is None:
        return ""
    return (elemento.text or "").strip()


def _iter_testcases(
    nodo: ET.Element, fecha: str = ""
) -> Iterator[tuple[ET.Element, str]]:
    """Recorre testsuites anidadas y devuelve cada testcase con su fecha."""
    fecha = nodo.get("timestamp", fecha)
    for hijo in nodo:
        if _tag(hijo) == "testcase":
            yield hijo, fecha
        elif _tag(hijo) == "testsuite":
            yield from _iter_testcases(hijo, fecha)


def _inferir_app(xml: Path, classname: str, archivo: str) -> str:
    """Deduce el nombre de la app a partir del XML, la clase o el archivo."""
    nombre = xml.stem
    if nombre.lower() not in NOMBRES_GENERICOS:
        return nombre

    for fuente in (classname, archivo):
        coincidencia = re.search(r"(app_[A-Za-z0-9_]+)", fuente or "")
        if coincidencia:
            return coincidencia.group(1)

    return nombre


def _inferir_archivo(classname: str, archivo: str) -> str:
    """Si pytest no pone el atributo file, lo deduce del classname."""
    if archivo:
        return archivo.replace("\\", "/")

    partes = [parte for parte in classname.split(".") if parte]
    if not partes:
        return ""

    # En pytest, classname es "app.tests.ClaseTest" o "app.tests.modulo".
    ultima = partes[-1]
    if len(partes) >= 2 and (ultima.endswith("Test") or ultima[:1].isupper()):
        partes = partes[:-1]

    return "/".join(partes) + ".py"


def _nombre_clase(classname: str) -> str:
    """Muestra solo la clase (o el módulo si la prueba es una función)."""
    partes = classname.split(".")
    if len(partes) >= 2 and (partes[-1].endswith("Test") or partes[-1][:1].isupper()):
        return partes[-1]
    return classname


def _formatear_fecha(timestamp: str) -> str:
    """Convierte 2026-12-11T14:00:20.311-05:00 en 2026-12-11 14:00:20."""
    if not timestamp:
        return ""
    return timestamp.replace("T", " ")[:19]


def _leer_xml(xml: Path, app_forzada: str | None) -> list[dict[str, str]]:
    try:
        raiz = ET.parse(xml).getroot()
    except ET.ParseError as error:
        raise SystemExit(f"Error: {xml} no es un XML válido: {error}") from error

    filas: list[dict[str, str]] = []
    for testcase, fecha in _iter_testcases(raiz):
        classname = testcase.get("classname", "")
        archivo = _inferir_archivo(classname, testcase.get("file", ""))
        app = app_forzada or _inferir_app(xml, classname, archivo)

        nodo_estado = None
        estado = "PASÓ"
        for etiqueta in ("failure", "error", "skipped"):
            nodo = _hijo(testcase, etiqueta)
            if nodo is not None:
                nodo_estado = nodo
                estado = ESTADOS[etiqueta]
                break

        mensaje = nodo_estado.get("message", "") if nodo_estado is not None else ""
        detalle = _texto(nodo_estado)

        # Evita celdas gigantes que Excel no puede abrir.
        if len(detalle) > 32000:
            detalle = detalle[:32000] + "\n... (detalle recortado)"

        duracion = testcase.get("time", "")
        try:
            # Coma decimal para que Excel en español lo lea como número.
            duracion = f"{float(duracion):.3f}".replace(".", ",")
        except ValueError:
            duracion = ""

        filas.append(
            {
                "Aplicación": app,
                "Archivo": archivo,
                "Clase": _nombre_clase(classname),
                "Prueba": testcase.get("name", ""),
                "Estado": estado,
                "Duración (s)": duracion,
                "Mensaje": mensaje,
                "Detalle": detalle,
                "Fecha ejecución": _formatear_fecha(fecha),
            }
        )

    return filas


def _expandir_entradas(entradas: list[str]) -> list[Path]:
    archivos: list[Path] = []
    vistos: set[Path] = set()

    for entrada in entradas:
        ruta = Path(entrada)

        if ruta.is_dir():
            encontrados = sorted(ruta.rglob("*.xml"))
            if not encontrados:
                print(f"Aviso: no hay XML dentro de {ruta}", file=sys.stderr)
        elif any(caracter in entrada for caracter in "*?["):
            encontrados = sorted(Path(p) for p in glob.glob(entrada, recursive=True))
        elif ruta.is_file():
            encontrados = [ruta]
        else:
            raise SystemExit(f"Error: no existe la entrada {entrada}")

        for archivo in encontrados:
            resuelto = archivo.resolve()
            if resuelto not in vistos:
                vistos.add(resuelto)
                archivos.append(archivo)

    if not archivos:
        raise SystemExit("Error: no se encontró ningún archivo XML para convertir.")

    return archivos


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "entradas",
        nargs="+",
        help="Archivo(s) XML, carpeta(s) o patrón(es) de pytest.",
    )
    parser.add_argument(
        "salida",
        help="Ruta del CSV que se va a generar.",
    )
    parser.add_argument(
        "--delimiter",
        default=";",
        help="Separador del CSV. Por defecto ';' (Excel en español).",
    )
    parser.add_argument(
        "--app",
        default=None,
        help="Fuerza el nombre de la aplicación para todos los XML.",
    )
    args = parser.parse_args()

    if len(args.delimiter) != 1:
        raise SystemExit("Error: --delimiter debe ser un solo carácter.")

    archivos = _expandir_entradas(args.entradas)
    filas: list[dict[str, str]] = []

    for archivo in archivos:
        filas.extend(_leer_xml(archivo, args.app))

    filas.sort(
        key=lambda fila: (
            fila["Aplicación"].lower(),
            fila["Archivo"].lower(),
            fila["Clase"].lower(),
            fila["Prueba"].lower(),
        )
    )

    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)

    with salida.open("w", newline="", encoding="utf-8-sig") as archivo_csv:
        escritor = csv.DictWriter(
            archivo_csv,
            fieldnames=COLUMNAS,
            delimiter=args.delimiter,
            quoting=csv.QUOTE_MINIMAL,
            lineterminator="\r\n",
        )
        escritor.writeheader()
        escritor.writerows(filas)

    conteo: dict[str, int] = {}
    for fila in filas:
        conteo[fila["Estado"]] = conteo.get(fila["Estado"], 0) + 1

    resumen = ", ".join(
        f"{estado}: {cantidad}" for estado, cantidad in sorted(conteo.items())
    )
    print(f"CSV generado: {salida.resolve()}")
    print(f"Pruebas: {len(filas)}" + (f" ({resumen})" if resumen else ""))
    if not filas:
        print("Aviso: los XML no contienen testcases.", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
