# MONEY LOG — Especificación técnica v1.03

Fecha: 2026-12-02. Aplicación de finanzas personales instalable, privada, sin cuenta de usuario ni backend. El código de la v1.03 reemplaza el de la v1.02 sin cambiar la clave principal de almacenamiento.

## Alcance funcional

- Inicio: saldo agregado, ingresos/gastos/ahorro, cuentas, últimos movimientos, aviso de presupuestos y recurrentes pendientes.
- Movimientos: ingresos, gastos, transferencias, alta, edición, borrado (deshacer 30 s sin escrituras posteriores), duplicación, búsqueda y filtros de mes, fecha desde/hasta, categoría, cuenta y tipo.
- Cuentas: saldo inicial, saldos calculados, creación/edición, bloqueo de borrado cuando hay operaciones/recurrentes relacionados.
- Categorías: altas, renombrado en cascada, bajas protegidas y tipo ingreso/gasto. Categorías preexistentes migradas conservadoramente: Nómina se considera ingreso y las restantes gastos, salvo que el usuario indique lo contrario.
- Presupuestos: límites mensuales, avisos 80 %/100 %, consulta de meses históricos y cambios de límite/categoría almacenados por mes en `budgetHistory`.
- Recurrentes: reglas semanales/mensuales/anuales, pausa/reactivación, **confirmación u omisión manual de cada vencimiento**. No modifican el saldo hasta su confirmación. Se previenen vencimientos repetidos y se avisa de posibles duplicados manuales.
- Metas: objetivo, aportaciones y correcciones con historial. La aportación puede ser meramente informativa o generar una transferencia real entre dos cuentas que el usuario elige.
- Estadísticas: mes elegible, comparación con el anterior, tasa de ahorro, categorías, gráfico de seis meses y tabla de importes accesible.
- Informes: CSV mensual con protección contra fórmulas e impresión/guardado a PDF en el navegador.
- Ajustes y seguridad: apariencia, copia JSON completa, restauración validada con descarga de copia previa, borrado total con doble confirmación. El selector de moneda se ha desactivado; la moneda ya guardada se conserva para no simular cambios de divisa.
- Guía inicial y botones de información contextuales por sección y controles que necesitan explicación.

## UX y navegación

Cinco destinos principales: Inicio, Movimientos, Presupuestos, Estadísticas y Más. En Más: Cuentas, Recurrentes, Metas, Categorías, Informes y Ajustes. En móviles, la barra principal pasa a ser una barra inferior. La versión Gratis/PRO no se anuncia en la interfaz.

## Plataforma

HTML, CSS y JavaScript sin dependencias externas. PWA con manifest, Service Worker versionado `moneylog-v103-r1`, PNG de 192/512 px y Apple Touch Icon 180 px, más SVG. Recursos estáticos alojables en GitHub Pages (HTTPS). Caché de navegación con preferencia de red y respuesta offline; recursos precargados por versión. No se conectan cuentas bancarias ni se envían datos de uso.

## Modelo y migración

- Clave de almacenamiento histórica: `moneylog_v101` **sin cambios** para conservar datos de v1.01 y v1.02.
- Esquema lógico: `version`, `accounts[]`, `transactions[]`, `categories[]`, `categoryTypes{}`, `budgets[]`, `budgetHistory{}`, `recurring[]`, `goals[]`, `settings{}`.
- Cantidades monetarias: números decimales normalizados a dos decimales al introducirlos. Los totales y saldos se calculan a partir de saldos iniciales y movimientos. No se generan datos ficticios.
- Restauración: JSON estricto (referencias a cuentas existentes, fechas ISO reales, IDs no repetidos, tipos válidos, importes finitos, relaciones y estructura). Los datos anteriores se ofrecen como archivo de respaldo antes del reemplazo.
- Persistencia: guardado de un snapshot JSON completo mediante `localStorage.setItem`. Ante error se revierte al último snapshot persistido y se informa; ante detección de cambio externo en otra pestaña se rechaza la escritura obsoleta. `storage` actualiza la vista en pestañas secundarias.
- Recuperación: si los datos iniciales están corruptos, se bloquean escrituras y se ofrece descargar la representación original y restaurar una copia externa.
- Sincronización o colaboración: no existe; no deben editarse los mismos registros simultáneamente en dos pestañas.

## Seguridad

Política CSP básica `script-src 'self'`, escape HTML para texto, fechas estrictas, validación profunda al restaurar y al guardar, mitigación de fórmulas CSV, sin código remoto ni cuentas. No incorpora cifrado a nivel de aplicación ni una contraseña de acceso: quien acceda al perfil del navegador puede ver los datos locales.

## Plan gratuito y PRO (reservado, no implementado)

**Gratis (permanente para funciones existentes)**: todas las opciones enumeradas de v1.03, cuentas, movimientos y presupuestos ilimitados, metas, recurrentes, estadísticas, exportación JSON/CSV e impresión PDF, PWA.

**PRO futuro, solo nuevas capacidades**: forecasting avanzado, planificación de préstamos y deudas, patrimonio e inversiones, importación asistida y reconciliación de extractos CSV y modelos analíticos avanzados. No existen pagos, activaciones, bloqueos ni etiquetas PRO en la interfaz. Cualquier decisión futura debe preservar los datos y las funcionalidades históricas gratuitas.

## Verificación y límites

- `node --check app.js` y `node --check sw.js` ejecutados.
- 25 comprobaciones funcionales de interfaz + 37 de regresión en Chromium, con datos ficticios y navegador aislado, superadas. Se comprobaron migración desde esquema anterior, cuentas, movimientos, transferencia entre cuentas, filtros, presupuestos, metas, recurrentes, invalidación de JSON malicioso, fechas, CSV, guardado fallido, conflicto de pestañas y deshacer.
- No se ha podido probar una navegación HTTP/HTTPS real en el navegador del entorno porque las peticiones están bloqueadas por la infraestructura. Por tanto **NO está certificado** el ciclo de instalación/actualización/offline del Service Worker en GitHub Pages, ni Safari/iOS, ni accesibilidad WCAG completa.
- IndexedDB **no está implementado**: se conserva `localStorage` para evitar riesgos de migración, con control de errores y copias. Antes de confiar grandes volúmenes o datos financieros críticos, probar una migración transaccional a IndexedDB con respaldo e importar/exportar grandes archivos.
- El protocolo de concurrencia detecta cambios y reduce sobrescrituras; no constituye un bloqueo atómico entre escrituras estrictamente simultáneas. Evitar la edición paralela.
- PDF se obtiene mediante ventana de impresión; no se genera un PDF descargable directamente sin intervención del navegador.
