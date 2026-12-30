# csv-cambios

¿Qué cambió entre dos inventarios? Un diff de texto se llena de ruido cuando alguien ordena las filas en Excel. Este script busca cada artículo por su clave y muestra solo las diferencias.

Con Python 3.9 o superior, prueba los dos archivos incluidos.

```sh
python cambios.py antes.csv despues.csv --clave sku
```

```text
+ 004
- 003
~ 001  existencias: '12' -> '8'
```

Entró la cinta, salieron las tijeras y quedan cuatro libretas menos. Con `--json` puedes pasar el resultado a otro programa.

Los archivos se leen completos en memoria, en UTF-8, con coma, punto y coma o tabulador. Deben tener las mismas columnas, aunque estén en otro orden. Se comparan textos para conservar ceros a la izquierda. Una clave vacía o repetida detiene la comparación.

Pruebas con `python -m unittest`. Solo usa la biblioteca estándar.
