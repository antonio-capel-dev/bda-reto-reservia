# Reservia · Ingeniería de datos y calidad del pipeline

Reto académico de Big Data resuelto por Antonio Capel, a partir de la [plantilla de Ricardo Guzmán Velasco](https://github.com/RicardoGuzmanVelasco/bda-reto-reservia). Implementé los retos 1–5 con Python, Polars, PostgreSQL, Parquet y un almacén de objetos compatible con S3.

## El problema

Una aplicación simulada de reservas por suscripción necesita un informe mensual fiable de bajas de clientes (churn). Los eventos incluyen cuentas de prueba, duplicados y cancelaciones de reservas que no son bajas de suscripción. Una nueva versión de la app cambia el nombre de un evento y puede distorsionar el informe sin avisar.

## La solución

```text
PostgreSQL → ingesta sin modificar → raw/*.parquet
                                 ↓
             limpieza (Polars) → control de calidad
                                 ↓
             churn mensual → clean/*.parquet + report.md
```

El pipeline separa la ingesta de las transformaciones y el cálculo de la métrica. No se publica el informe cuando el control encuentra tipos de evento desconocidos.

## Qué implementé

| Reto | Aportación | Código |
|---|---|---|
| 1. Exploración | Consultas de usuarios, planes, eventos y detección de cuentas de prueba. | [Exploración](challenges/challenge1_explore.py) |
| 2. Ingesta | Copia de las tablas originales a Parquet; creación del bucket solo si no existe. | [Ingesta](challenges/challenge2_ingest.py) |
| 3. Limpieza y cálculo | Excluí las 30 cuentas de prueba de la métrica, dedupliqué por `event_id` del JSON y distinguí bajas de cancelaciones de reservas. | [Limpieza y churn](challenges/challenge3_clean.py) |
| 4. Pipeline | Encadené ingesta, limpieza, comprobación, cálculo y escritura de Parquet e informe Markdown en un solo comando. | [Pipeline](challenges/challenge4_pipeline.py) |
| 5. Control de calidad | Detecté el cambio de la versión 4.0 (`subscription_cancelled` → `subscription_canceled`), normalicé ese alias y añadí un guardián que detiene el pipeline ante tipos desconocidos. | [Guardián](challenges/challenge5_quality.py) |

La plantilla y la simulación de la empresa (`company/`), la conexión (`lib/`), las pruebas del ejercicio y la configuración de infraestructura proceden del reto original.

## Resultados

La base del mes incluye a los clientes reales dados de alta antes del día 1 y aún no dados de baja antes de ese día. Churn = bajas del mes / base del mes (UTC).

Resultados del escenario académico, documentados en [DEFINITION.md](DEFINITION.md):

| Mes | Base | Bajas | Churn |
|---|---|---|---|
| 2026-09 | 1749 | 65 | 3,7 % |
| 2026-10 | 1762 | 71 | 4,0 % |
| 2026-11 | 1762 | 80 | 4,5 % |
| 2026-12 | 1754 | 61 | 3,5 % |

Rango observado: **3,5–4,5 % mensual**. La cifra de 216 bajas limpias de `DEFINITION.md` corresponde a septiembre–noviembre; tras normalizar el alias se añaden 61 bajas de diciembre (277 en total). La normalización evita que el cambio de nombre de diciembre se interprete como cero bajas. La métrica no mide a clientes que dejan de usar la app sin cancelar.

## Cómo ejecutar el reto

Requiere Docker con Compose, o el devcontainer del repositorio (Python 3.12). El entorno genera datos simulados y usa PostgreSQL y almacenamiento S3-compatible locales. No necesita una cuenta externa de AWS.

Desde la raíz del repositorio:

```bash
docker compose up -d
docker compose exec workspace bash
pip install -r requirements.txt
python -m company.seed
make check
python -m challenges.challenge4_pipeline
```

En Codespaces, abre la terminal del devcontainer y ejecuta los comandos a partir de `python -m company.seed`.

Para reproducir el cambio de versión en el entorno de prácticas:

```bash
make release
python -m challenges.challenge4_pipeline
make challenge N=5
make challenge N=6
```

El pipeline escribe `report.md` y los objetos `clean/events.parquet`, `clean/monthly_churn.parquet` y `clean/report.md`. El comando `make check` ejecuta la suite del profesor; las pruebas específicas de la versión nueva requieren ejecutar `make release` primero.

## Material del reto

- [Enunciado original en castellano](docs/ENUNCIADO.md) · [English version](docs/README.md).
- [Definición de la métrica, incidencias y tabla de resultados](DEFINITION.md).
- [Pruebas del ejercicio](tests/).

Proyecto académico. Utilicé asistentes de IA como apoyo al desarrollo y a la revisión de código. Este repositorio muestra mi resolución de una plantilla educativa, no un sistema comercial en producción.
