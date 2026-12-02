# QA reproducible

- `npm test`: verificaciones estáticas y sintaxis, ejecutables en GitHub Actions sin dependencias externas.
- `python qa/test_smoke.py`: 25 aserciones de interfaz/negocio en Chromium y Playwright, utilizando `about:blank`, HTML+CSS+JS inyectados y `localStorage` simulado.
- `python qa/test_regression.py`: 37 aserciones de migración, validación de datos, presupuestos, recurrentes, metas, undo y conflicto de revisiones.

Prerrequisitos de las dos pruebas Python: `pip install playwright` y Chromium disponible en `/usr/bin/chromium`. Los scripts escriben capturas e informes ficticios al directorio raíz de la aplicación cuando se ejecutan. El servidor `http.server` de test_smoke es opcional; se utiliza una página aislada porque el contenedor empleado en la auditoría prohíbe conexiones HTTP y `file:` reales. Estas pruebas no confirman el funcionamiento del Service Worker en GitHub Pages.

Resultados registrados el 2/12/2026: 62/62. No se han utilizado ni incluido datos financieros del usuario.
