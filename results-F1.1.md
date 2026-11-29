# Defensive Intelligence — Informe F1.1

Fecha local: **2026-11-28, America/Mexico_City**. F0 aceptado en Windows; F1.1 ejecutado y concluido. F1.2 no iniciado.

## Resultado

Se consolidó el baseline F0 y se implementaron procedencia externa, Data Quality Inspector, auditoría del catálogo y elegibilidad configurable. Se conservaron los lanzadores y la ejecución desde otra ubicación/directorio. No se publicaron repositorios ni datos, no se crearon remotos y no se descargaron archivos completos de tracking o Body Pose.

La suite offline final terminó con **90 pruebas aprobadas**, incluyendo tres pruebas Streamlit AppTest. Adicionalmente, AppTest se ejecutó con la muestra real oficial y comprobó 309 frames y exportaciones JSON/CSV. Los resultados sintéticos no se presentan como validación de archivos completos reales.

## Funcionalidades implementadas

- Snapshot coherente del catálogo fijado a un commit de SkillCorner, con recuperación de caché tras fallos y compatibilidad con metadatos F0.
- Recibos de descarga y eventos de inspección externos al repositorio, sin cambiar los originales. Los archivos F0 conservan fecha de descarga desconocida; se registra una observación, no un recibo inventado.
- Identificadores separados: commit, Git tree, Git Blob SHA-1, SHA-256 del contenido y OID Git LFS cuando está disponible.
- Validación de presencia, archivos vacíos/parciales, punteros LFS, JSON/JSONL/CSV, ZIP/GZIP, tamaño/hash disponible, conteo, nulos, cadenas/estructuras vacías y registros malformados.
- Estados PASS, WARNING, FAIL, NOT_EVALUATED y NOT_APPLICABLE; archivos ausentes no se clasifican automáticamente como FAIL.
- Procesamiento incremental de CSV/JSONL y archivos comprimidos; sin extracción. Exportaciones de calidad CSV/JSON.
- Elegibilidad configurable Confirmed/Excluded/Unverified, con evidencia requerida para Confirmed/Excluded. Configuración inicial vacía: ningún partido se confirma o excluye automáticamente.
- Regla genérica de anomalía `not_started_with_data`, sin IDs de partidos en la lógica de negocio.
- Bloqueo de descargas completas de tracking/Body Pose en interfaz y API. Límite de 20 MiB para descargas pequeñas.
- Dependencias reproducibles: `pyproject.toml`, `uv.lock` y requisitos pip exportados con versiones/hashes. Ninguna biblioteca nueva de ejecución para el inspector.

## Comandos y comprobaciones ejecutadas

Los comandos Python siguientes utilizaron el ejecutable de `.venv`. Se omiten rutas personales deliberadamente.

| Comprobación | Resultado observado |
|---|---|
| Pruebas F0 antes de cambios | `6 passed in 0.17s` |
| `python -m pytest -q -p no:cacheprovider -o faulthandler_timeout=40` final | `90 passed in 3.76s` |
| `python -m compileall -q src app.py` | Código 0, sin salida de error |
| `python -m pip check` | `No broken requirements found.` |
| `uv lock --check --offline` | `Resolved 41 packages in 1ms`, código 0 |
| `uv sync --locked --inexact --no-python-downloads` | `Resolved 41 packages in 31ms`; `Checked 40 packages in 7ms` |
| Instalación con `requirements-dev.txt` exportado | Correcta; uvicorn cambió de 0.54.0 a 0.55.0 |
| Comparación de ambos requisitos con `uv export --frozen --no-emit-project --no-header` | `Both pip exports match uv.lock: PASS` |
| Copia temporal del código a ruta con espacios, sin PYTHONPATH, AppTest desde otro directorio | `Portable copy, spaces, unrelated cwd, copied modules: PASS` |
| `run.bat` desde un directorio temporal distinto | Servidor iniciado en `127.0.0.1:8502` |
| GET local `/_stcore/health` | `HTTP 200 ok` |
| AppTest adicional con muestra real | `PASS; 309 verified frames; 0 malformed; quality JSON/CSV exports verified` |
| Revisión de originales anteriores a F1.1 | Huellas sin cambios después de inspeccionar |
| Revisión de archivos de código/configuración | Sin rutas personales, marcadores de credenciales, cachés, entornos virtuales ni archivos descargados |

Las pruebas unitarias bloquean las llamadas HTTP de la aplicación. AppTest necesita sockets locales del sistema operativo, por lo que la suite completa se ejecutó con los permisos locales necesarios; esto no habilitó descargas externas en los fixtures. `-p no:cacheprovider` evitó generar una caché pytest dentro del proyecto.

## Cobertura con datos sintéticos

Las 90 pruebas finales incluyen las seis originales. Se ejercitaron archivos válidos, vacíos, JSON/JSONL malformados, constantes JSON no estándar, CSV con comillas/celdas multilínea y anchos incorrectos, cabeceras inválidas, punteros LFS, hashes/tamaños incorrectos, ZIP/GZIP válidos/truncados, CRC GZIP corrupto, miembros ZIP ambiguos, archivos ausentes/parciales, límites de lectura, nulos/estructuras vacías, exportaciones, cambios del archivo durante inspección, conteos declarados en el manifiesto, revisiones fijadas, fallos parciales de actualización, conservación de originales, procedencia, elegibilidad y anomalías con varios IDs sintéticos.

AppTest comprobó la sección nueva, vista previa sin conteo completo, conteo completo, CSV/JSON de calidad, metadatos JSON mixtos, configuración de elegibilidad inválida, rutas relativas de configuración desde otro directorio y botones de descargas completas deshabilitados. Los fixtures se crearon fuera del repositorio y no contienen datos reales incorporados al código.

## Comprobaciones con datos reales de SkillCorner

Snapshot consultado sin advertencias. Repositorio: `SkillCorner/opendata`.

- Commit: `4340d274572876239c154c90bc507a9b3250a656`.
- Consulta UTC: `2026-11-29T04:15:28.237888Z` (todavía 28 de noviembre en America/Mexico_City).
- 20 partidos observados en `matches.json`; **no se concluye que los 20 sean elegibles**.
- Elegibilidad configurada: 20 Unverified, 0 Confirmed, 0 Excluded.
- Anomalía observada: partido **1953632**, estado original `not_started`, con tracking/events/phases disponibles. Se registra WARNING; el estado y la elegibilidad permanecen intactos.

La referencia de 10 partidos en el contexto de la competencia se mantiene separada del catálogo vivo. No se recibió una lista autorizada de elegibilidad que permita confirmar o excluir IDs; no se intentó deducirla a partir de disponibilidad.

| Archivo del partido 1925299 | Bytes | Conteo observado | Resultado |
|---|---:|---:|---|
| `1925299_match.json` (ya presente desde F0) | 28.396 | 23 claves superiores | WARNING por nulos/estructuras vacías; formato y Git Blob PASS |
| `1925299_phases_of_play.csv` (ya presente desde F0) | 131.104 | 483 filas, 44 columnas | WARNING por celdas vacías; formato y Git Blob PASS |
| `sample_1925299_phase406.jsonl.gz` (descarga autorizada F1.1) | 1.926.895 | 309 frames | WARNING por nulos; formato, compresión, Git Blob y conteo esperado PASS |

Los tres archivos tienen cero registros malformados en la validación completa. La muestra se descubrió a través de `MANIFEST.json`, no mediante un ID fijo en el código. El recibo registra descarga UTC `2026-11-29T04:15:29.076014Z`. La vista parcial de la muestra leyó 10 frames y dejó `records=null`, `count_exact=false`.

Ejemplos de advertencias observadas, sin interpretación táctica:

- Metadatos: entrenadores nulos, tiempos de jugadores nulos, lista de árbitros vacía y algunas estructuras de tiempo por período vacías.
- Fases: 19 valores vacíos en cada uno de seis campos de inicio y 3 en cada uno de seis campos de final.
- Muestra de pose: 4.935 valores nulos de `player_data[].joints` y 238 de `possession.player_id`. Estos números son observaciones de campos, no conteos de jugadores únicos ni fallos inferidos.

| Archivo | SHA-256 observado del contenido | Git Blob SHA-1 observado y coincidente con el árbol oficial |
|---|---|---|
| Match JSON | `f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2` | `62b69aba5be11f795ccdbcf65c6d07f662832b66` |
| Fases CSV | `a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274` | `20c06b378f9a7181ab0e02de7c4a37779316386a` |
| Muestra GZIP | `eb10f537c5c3b3c80018d5670f16cb788b14a3529d0be0b36a077bd1b41aeb4a` | `d778ddc2c0f1621c18f23fd2816351824f0ec647` |

No había SHA-256 esperado oficial para estos tres archivos en los metadatos consultados: esa comparación queda **NOT_EVALUATED**. Sí se verificaron tamaño y Git Blob. No se presenta el SHA-256 calculado como una comparación contra un SHA-256 oficial inexistente.

Los informes reales completos y exportaciones se guardaron fuera del repositorio en `~/.cache/defensive-intelligence/verification/F1.1/`; la procedencia está en `~/.cache/defensive-intelligence/provenance/`. No se versionan esos archivos.

## Problemas encontrados y decisiones

1. Faltaba el nombre de autor Git. Se solicitó y utilizó el nombre indicado por el usuario, solamente en la configuración local del repositorio.
2. El sandbox bloqueó inicialmente escrituras en `.git`, la caché de uv y sockets locales. Las operaciones autorizadas se completaron con los permisos necesarios; no se desactivaron comprobaciones de seguridad de la aplicación.
3. Una primera prueba de publicación mediante hard links produjo dos fallos de permisos en Windows (78 pruebas pasaban en esa ejecución). Se reemplazó por creación exclusiva y copia acotada, sin sobrescribir originales; las pruebas posteriores y la descarga real pasaron.
4. AppTest emite la advertencia conocida `missing ScriptRunContext` al iniciarse fuera de una sesión web. No hubo excepciones ni elementos de error de aplicación en las ejecuciones aprobadas.
5. Se añadió recuperación de pip en los lanzadores porque los entornos creados por uv pueden omitirlo. La rama de recuperación no se ejecutó en esta validación: pip ya estaba instalado.
6. La publicación final de un archivo pequeño no es atómica. Una interrupción puede dejar un archivo incompleto y un `.part`; el inspector los distingue y compara las expectativas disponibles. No se añadieron bibliotecas para resolver este caso.

No se extendió el trabajo a F1.2. El lockfile se adelantó respecto al roadmap histórico porque el documento F1.1 lo autoriza expresamente. Límites y decisiones completos: [procedencia/calidad](docs/data-integrity.md) y [decisiones técnicas](docs/decisions.md).

## Plataforma y versiones instaladas

Ejecutado: **Windows 11, build 26300, x86-64; Python 3.14.3; Git 2.53.0.windows.1; uv 0.11.15**. La compatibilidad declarada es Python >=3.12; las demás versiones no se ejecutaron.

Inventario real de `python -m pip list --format=freeze` (el lockfile es el mecanismo reproducible; este inventario es evidencia de la sesión):

```text
altair==6.3.0
anyio==4.16.0
attrs==26.1.0
certifi==2026.11.20
charset-normalizer==3.5.3
click==8.5.1
colorama==0.4.6
h11==0.16.0
idna==3.20
iniconfig==2.3.1
itsdangerous==2.2.0
Jinja2==3.1.6
jsonschema==4.26.0
jsonschema-specifications==2025.9.1
MarkupSafe==3.0.4
narwhals==2.29.0
numpy==2.5.5
packaging==26.4
pandas==2.3.3
pillow==13.0.0
pip==25.3
pluggy==1.7.0
protobuf==7.36.2
pyarrow==26.0.1
pydeck==0.9.3
Pygments==2.21.0
pytest==9.2.0
python-dateutil==4.0.0
python-multipart==0.0.34
pytz==2026.6
referencing==0.37.0
requests==2.34.2
rpds-py==2026.9.1
starlette==1.10.0
streamlit==1.67.0
typing_extensions==4.16.0
tzdata==2026.6
urllib3==2.8.0
uvicorn==0.55.0
watchdog==7.1.1
websockets==17.4
```

## Pendiente o no probado

- Python 3.12/3.13/3.15, Linux/macOS, ejecución de `run.sh`, instalaciones en otras arquitecturas y GitHub Actions remoto. El workflow se actualizó, pero no se publicó ni se ejecutó remotamente.
- Instalación totalmente nueva desde un clone remoto. Se comprobó una copia del código en otra ruta con espacios y otro directorio de trabajo usando el entorno instalado; no se equipara esa prueba con una instalación en otra plataforma.
- Tracking completo, Body Pose completo, rendimiento/consumo de memoria con archivos de varios GB y descarga de objetos LFS completos. Permanecen bloqueados.
- Validación semántica completa del esquema de SkillCorner, continuidad temporal, anatomía/consistencia de joints, cobertura, métricas tácticas y elegibilidad oficial final.
- En F1.1 se probó la interfaz con AppTest y el arranque/health HTTP. No se efectuó una nueva prueba visual manual en navegador ni se certificó el guardado automático de descargas del navegador. Sí se comprobaron los bytes JSON/CSV entregados a los controles de exportación.
- El límite de JSON ordinario es 16 MiB; ZIP admite un único payload. Existen límites explícitos de líneas, detalle de incidencias y estadísticas. No se certifica una parte no leída.
- Los eventos de procedencia son registros locales, no un sistema firmado contra manipulación. Una truncación sintácticamente válida puede resultar indetectable sin tamaño/hash/conteo esperado.

## Git y archivos entregados

- Baseline F0: commit local **`9a1eeac`**, `Baseline F0: portable SkillCorner data explorer`; 18 archivos revisados.
- HEAD permanece en ese baseline. Los cambios F1.1 se entregan en el árbol de trabajo, sin un segundo commit, para revisión separada.
- `git remote -v`: sin salida. Ningún push, publicación o remoto creado.
- Cambios: integración Streamlit y snapshot de catálogo, descargas con procedencia, tres módulos nuevos (quality/provenance/audit), pruebas ampliadas, requisitos fijados, lanzadores robustecidos, configuración y documentación.
- `.venv`, bytecode, cachés, secretos locales, transferencias y datos descargados están excluidos de Git. Los datos reales y reportes derivados permanecen fuera del proyecto.

Estructura del código/configuración/documentación entregada (rutas relativas para conservar portabilidad):

```text
.gitattributes
.github/workflows/tests.yml
.gitignore
AGENTS.md
CODEX_TASK.md
README.md
app.py
config/eligibility.json
docs/data-integrity.md
docs/decisions.md
pyproject.toml
requirements-dev.txt
requirements.txt
results-F1.1.md
run.bat
run.sh
src/defensive_intelligence/__init__.py
src/defensive_intelligence/audit.py
src/defensive_intelligence/catalog.py
src/defensive_intelligence/download.py
src/defensive_intelligence/profiler.py
src/defensive_intelligence/provenance.py
src/defensive_intelligence/quality.py
tests/conftest.py
tests/test_app.py
tests/test_audit.py
tests/test_catalog.py
tests/test_catalog_snapshot.py
tests/test_profiler.py
tests/test_provenance.py
tests/test_quality.py
uv.lock
```

F1.1 termina aquí. Se requiere autorización antes de comenzar F1.2.
