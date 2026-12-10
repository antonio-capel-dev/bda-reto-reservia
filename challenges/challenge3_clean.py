"""Challenge 3 · Data that you can trust, and one metric."""
from datetime import datetime, timezone

import polars as pl


def clean(events: pl.DataFrame, users: pl.DataFrame) -> pl.DataFrame:
    """Return only the events that you can trust for the metric."""
    # Ids de las cuentas de prueba
    qa = users.filter(pl.col("email").str.ends_with("@reservia.test"))["id"].implode()
    return (
        events
        # 0. La app 4.0 renombró el evento: "canceled" -> "cancelled"
        .with_columns(pl.col("event_type").replace({"subscription_canceled": "subscription_cancelled"}))
        # 1. Quitar eventos de cuentas de prueba
        .filter(~pl.col("user_id").is_in(qa))
        # 2. Sacar el event_id del JSON y quitar duplicados
        .with_columns(pl.col("payload").str.json_path_match("$.event_id").alias("event_id"))
        .unique(subset="event_id", keep="first", maintain_order=True)
        .drop("event_id")
    )


def monthly_churn(events: pl.DataFrame, users: pl.DataFrame) -> pl.DataFrame:
    """Una fila por mes: month, base, churned, rate."""
    cancels = events.filter(pl.col("event_type") == "subscription_cancelled")
    real_users = users.filter(~pl.col("email").str.ends_with("@reservia.test"))
    months = sorted(events["ts"].dt.strftime("%Y-%m").unique().to_list())

    rows = []
    for month in months:
        year, mon = int(month[:4]), int(month[5:])
        start = datetime(year, mon, 1, tzinfo=timezone.utc)                       # día 1 del mes
        end = datetime(year + mon // 12, mon % 12 + 1, 1, tzinfo=timezone.utc)    # día 1 del siguiente

        # Base: alta antes del día 1 y sin baja antes del día 1
        gone_before = cancels.filter(pl.col("ts") < start)["user_id"].implode()
        base = real_users.filter(
            (pl.col("signup_date") < start.date()) & ~pl.col("id").is_in(gone_before)
        ).height

        # Bajas: cancelaciones de suscripción dentro del mes
        churned = cancels.filter((pl.col("ts") >= start) & (pl.col("ts") < end)).height

        rows.append({"month": month, "base": base, "churned": churned, "rate": churned / base})
    return pl.DataFrame(rows)