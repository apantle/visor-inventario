# Visor de inventario por ubicación

Página estática (HTML + JavaScript, sin servidor ni compilación) para consultar el inventario por ubicación antes de hacer cambios en el almacén.

- Filtra por ubicación y SKU con búsqueda parcial, por cuenta, almacén y tipo de ubicación.
- Marca las ubicaciones con mezcla de almacenes o de cuentas.
- Vista por ubicación, por SKU y tabla plana.
- Reportes por cuenta (copiables a Excel) y observaciones ligadas a una ubicación o a una búsqueda.
- Los datos y las observaciones se guardan solo en el navegador del dispositivo.

## Contenido

| Archivo | Para qué sirve |
|---|---|
| `index.html` | Toda la aplicación. |
| `datos-ejemplo.csv` | Extracto de ejemplo: 1 de cada 10 filas del reporte de existencias, con SKU cifrados y cuentas renombradas. |
| `xlsx.full.min.js` | Lector de `.xlsx` (SheetJS 0.18.5, licencia Apache 2.0 en `LICENSE-xlsx.txt`). |
| `sw.js`, `manifest.webmanifest`, `*.png` | Modo sin internet e instalación en la pantalla de inicio. |

## Antes de publicar: privacidad

`datos-ejemplo.csv` sale de un reporte real, pero se modificó antes de incluirlo:

- Las cuentas se renombraron `cuenta1` y `cuenta2`.
- Los SKU conservan su familia (lo que va antes del guión) y el resto se cifró con una clave privada. El cifrado es consistente: un mismo color o característica se ve igual en todos los SKU, sin revelar cuál es.
- Las ubicaciones, los almacenes y las cantidades son reales.

Esto reduce la exposición casual, pero no es anonimato: quien conozca el inventario podría reconocer artículos por sus cantidades y ubicaciones. GitHub Pages es público; con un repositorio público cualquiera puede descargar el CSV. Si no quieres publicarlo, bórralo: la herramienta arranca vacía y pide cargar el reporte.

La clave, el script de cifrado y la tabla de equivalencias no van en este paquete y no deben subirse al repositorio.

El reporte que cargues en la página no se sube a ningún lado: se queda en tu navegador.

## Publicar en GitHub Pages

1. Crea un repositorio y sube todos estos archivos a la raíz.
2. En el repositorio: Settings → Pages → Source: «Deploy from a branch», rama `main`, carpeta `/ (root)`.
3. Espera uno o dos minutos y abre la URL que aparece (`https://usuario.github.io/repositorio/`).

## Uso en el iPad, también sin internet

1. Abre la URL una vez con internet. La página guarda una copia local.
2. En Safari: Compartir → «Agregar a pantalla de inicio». Abierta así funciona sin conexión y Safari no borra sus datos por inactividad.
3. Las actualizaciones llegan solas cuando hay internet. Si cambias archivos y quieres forzar la renovación de la copia local, cambia `VERSION` en `sw.js`.

Si solo la usas desde una pestaña de Safari, el navegador puede borrar los datos guardados tras unos 7 días sin abrir el sitio. Para no perder observaciones, cópialas antes con «Copiar todas» en la pestaña Observaciones.

## Formato del reporte

Una fila por combinación de cuenta, ubicación, SKU y almacén, con estas columnas:

```
Cuenta  Ubicación  SKU  Almacén  Cantidad
```

La página muestra un ejemplo con filas del extracto en «Cargar reporte de existencias» → «Formato esperado del reporte». Se puede pegar desde Excel o subir un `.xlsx` o `.csv`. Sin encabezados se asume ese orden de columnas.

## Reglas de ubicaciones

Salen de las notas del proyecto de consolidación y pueden cambiar. Están juntas en la función `classify` dentro de `index.html`; ahí se editan los pasillos y rangos.

- Racks válidos: MA y MB (posiciones 01 a 31), MC1 y MC2 (01 a 31), MD a MP (01 a 33), MRS (01 a 19), CL (01 a 14) y MQS (secciones 01 a 33, con esquema A/B o numerado); lado A o B; niveles 1 a 7.
- Especiales: nombres sin números (ACLARACIONES, PATIO…).
- Pasillo no documentado: pasillo fuera de esas reglas.
- Dudosas: pasillo documentado con formato o rango que no cumple.

## Almacenamiento local

Las claves usan el prefijo `visorinv.` para no chocar con otras páginas del mismo `usuario.github.io`. Los datos son por navegador y por dispositivo: no se comparten entre equipos.
