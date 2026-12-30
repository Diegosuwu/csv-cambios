"""Compara dos cortes de una tabla por una columna que identifica cada fila."""
import argparse
import csv
import json
from pathlib import Path


def leer(ruta, clave):
    with Path(ruta).open(encoding="utf-8-sig", newline="") as archivo:
        muestra = archivo.readline()
        if not muestra.strip():
            raise ValueError(f"{ruta} está vacío")
        try:
            separador = csv.Sniffer().sniff(muestra, delimiters=",;\t").delimiter
        except csv.Error:
            separador = ","
        archivo.seek(0)
        lector = csv.DictReader(archivo, delimiter=separador, strict=True)
        columnas = lector.fieldnames or []
        if clave not in columnas:
            raise ValueError(f"falta la columna {clave!r} en {ruta}")
        if any(not c.strip() for c in columnas) or len(set(columnas)) != len(columnas):
            raise ValueError(f"{ruta} tiene encabezados vacíos o repetidos")
        filas = {}
        for fila in lector:
            donde = f"{ruta}, línea {lector.line_num}"
            if None in fila or None in fila.values():
                raise ValueError(f"{donde}: faltan o sobran campos")
            identificador = fila[clave].strip()
            if not identificador or identificador in filas:
                raise ValueError(f"{donde}: {clave} vacío o repetido ({identificador!r})")
            filas[identificador] = fila
    return columnas, filas


def comparar(antes, despues, clave):
    columnas, viejas = leer(antes, clave)
    nuevas_columnas, nuevas = leer(despues, clave)
    if set(columnas) != set(nuevas_columnas):
        diferencia = sorted(set(columnas) ^ set(nuevas_columnas))
        raise ValueError("no coinciden las columnas: " + ", ".join(diferencia))

    cambios = {}
    for codigo, fila in nuevas.items():
        if codigo not in viejas:
            continue
        previa = viejas[codigo]
        campos = {
            campo: [previa[campo], fila[campo]]
            for campo in columnas if campo != clave and previa[campo] != fila[campo]
        }
        if campos:
            cambios[codigo] = campos
    return {
        "altas": [k for k in nuevas if k not in viejas],
        "bajas": [k for k in viejas if k not in nuevas],
        "cambios": cambios,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("antes")
    parser.add_argument("despues")
    parser.add_argument("--clave", default="id", help="columna única (por defecto id)")
    parser.add_argument("--json", action="store_true", help="imprimir el resultado como JSON")
    args = parser.parse_args()
    try:
        resultado = comparar(args.antes, args.despues, args.clave)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))

    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
        return
    for codigo in resultado["altas"]:
        print(f"+ {codigo}")
    for codigo in resultado["bajas"]:
        print(f"- {codigo}")
    for codigo, campos in resultado["cambios"].items():
        for campo, (antes, despues) in campos.items():
            print(f"~ {codigo}  {campo}: {antes!r} -> {despues!r}")
    if not any(resultado.values()):
        print("Sin cambios.")


if __name__ == "__main__":
    main()
