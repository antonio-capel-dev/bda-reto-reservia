"""Challenge 4 · The full pipeline, with one command.

Run:  python -m challenges.challenge4_pipeline
"""
from __future__ import annotations

import pathlib
from datetime import datetime

import polars as pl

from challenges.challenge2_ingest import ingest
from challenges.challenge3_clean import clean, monthly_churn  # noqa: F401
from challenges.challenge5_quality import check  # noqa: F401
from lib.connection import buckets, read_parquet, s3, upload_parquet, upload_text  # noqa: F401


def main(until: str | None = None) -> pl.DataFrame:
    """ingest -> clean -> check -> metric -> report.

    `until` ('YYYY-MM-DD') ignores the events from that date on: use it to process the history again.
    It must write to the bucket `clean`: events.parquet and monthly_churn.parquet,
    and write report.md in this folder with the monthly churn table.
    Returns the churn table.
    """
    ingest()
    events = read_parquet("raw", "events.parquet")
    users = read_parquet("raw", "users.parquet")
    if until:
        limit = pl.lit(datetime.fromisoformat(until)).dt.replace_time_zone("UTC")
        events = events.filter(pl.col("ts") < limit)
    # 1. Limpiar (reto 3)
    events = clean(events, users)
    # 2. Comprobar (reto 5; de momento no hace nada)
    check(events)
    # 3. Calcular el churn
    table = monthly_churn(events, users)

    # 4. Guardar en el bucket `clean` (lo crea si no existe)
    if "clean" not in buckets():
        s3().create_bucket(Bucket="clean")
    upload_parquet(events, "clean", "events.parquet")
    upload_parquet(table, "clean", "monthly_churn.parquet")

    # 5. Informe en Markdown
    lines = ["# Churn mensual", "", "| Mes | Base | Bajas | Churn |", "|---|---|---|---|"]
    for r in table.to_dicts():
        lines.append(f"| {r['month']} | {r['base']} | {r['churned']} | {r['rate']:.1%} |")
    report = "\n".join(lines) + "\n"
    pathlib.Path("report.md").write_text(report)
    upload_text(report, "clean", "report.md")

    return table


if __name__ == "__main__":
    print(main())
