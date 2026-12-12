#!/usr/bin/env bash
# Ejecuta las pruebas de cada app_* y genera los XML + el informe CSV.
#
# Uso:
#   ./ejecutar_pruebas.sh
#
# Requiere el entorno virtual en ./vpatitas (o define PYTHON=...).

set -u

cd "$(dirname "$0")"

PYTHON="${PYTHON:-./vpatitas/bin/python}"

if [ ! -x "$PYTHON" ]; then
    echo "Error: no se encontró $PYTHON." >&2
    echo "Activa el entorno virtual o ejecuta: PYTHON=python ./ejecutar_pruebas.sh" >&2
    exit 1
fi

mkdir -p reportes
rm -f reportes/*.xml

APPS=(app_catalogo app_pedidos app_agenda app_usuarios)
fallos=0

for app in "${APPS[@]}"; do
    archivo="$app/tests.py"

    if [ ! -f "$archivo" ]; then
        echo "Aviso: no existe $archivo, se omite."
        continue
    fi

    echo
    echo "== Pruebas de $app =="
    "$PYTHON" -m pytest "$archivo" --junitxml="reportes/$app.xml" -q
    codigo=$?

    case "$codigo" in
        0) ;;
        5) echo "   Aviso: $archivo no contiene pruebas." ;;
        *)
            echo "   Las pruebas de $app terminaron con código $codigo." >&2
            fallos=1
            ;;
    esac
done

echo
echo "== Generando informe CSV =="
"$PYTHON" a_csv.py reportes/ informe_pruebas.csv || exit 1

if [ "$fallos" -ne 0 ]; then
    echo
    echo "Hubo pruebas fallidas. Revisa informe_pruebas.csv para ver el detalle." >&2
fi

exit "$fallos"
