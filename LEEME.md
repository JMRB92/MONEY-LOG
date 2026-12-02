# MONEY LOG v1.03 — instalación y actualización

## Instalación en GitHub Pages

1. Descarga y descomprime el ZIP.
2. Sube **todos los archivos y carpetas** (no solo `index.html`) a la raíz del repositorio `JMRB92/MONEY-LOG` en la rama que publica GitHub Pages.
3. Verifica que `index.html`, `app.js`, `styles.css`, `sw.js`, `manifest.webmanifest`, `icon.svg` y los PNG se han sustituido.
4. Abre `https://jmrb92.github.io/MONEY-LOG/index.html?v=103r1` (la ruta debe coincidir con la configuración real de GitHub Pages).
5. Haz primero una copia completa JSON desde Más → Ajustes → Datos y seguridad. **Nunca borres los datos del navegador para forzar una actualización.**

Las copias de seguridad permanecen en el archivo descargado; los datos normales continúan en el navegador de cada dispositivo, bajo la clave `moneylog_v101`. No hay registro de usuario ni sincronización en la nube.

## Cambios destacados

- Navegación móvil de 5 accesos y menú Más.
- Protección contra JSON manipulados, fechas incorrectas y datos incompatibles.
- Escrituras protegidas frente a fallos y cambios procedentes de otra pestaña.
- Vencimientos recurrentes confirmables, sin falsear el saldo por pagos previstos.
- Historial de presupuestos mensuales y selector de mes.
- Metas con historial y transferencias opcionales reales.
- Estadísticas por mes y tabla accesible.
- Filtros de fecha, deshacer borrados durante 30 segundos, exportación CSV reforzada.
- Copias y restauración en el mismo apartado de Ajustes.
- Iconos PWA PNG y caché v103-r1.

## Comprobaciones y cautelas

Ejecutar `npm test` con Node >= 20 verifica sintaxis y referencias de recursos. Las pruebas de Chromium realizadas sobre una página aislada (`test_smoke.py`, `test_regression.py` en carpeta `qa/`) suman 62 condiciones superadas. Para ejecutarlas localmente se necesita Python, Playwright y Chromium instalado.

No se ha verificado el despliegue público, la instalación real de PWA ni Safari/iOS. Las pruebas de navegador del paquete usan un almacén local simulado por restricciones de red del entorno. **No se ha publicado automáticamente ningún commit en GitHub**.
