"""Challenge 5 · The guard: stop the pipeline before it tells a lie."""
import polars as pl

# Los tipos de evento que conocemos
KNOWN_EVENT_TYPES = {
    "booking_created",
    "booking_cancelled",
    "subscription_started",
    "subscription_cancelled",
}


def check(events: pl.DataFrame) -> None:
    # Qué tipos de evento hay en los datos
    found = set(events["event_type"].unique().to_list())

    # Cuáles de esos NO conocemos
    unknown = found - KNOWN_EVENT_TYPES

    # Si hay alguno desconocido, paramos con un mensaje claro
    if unknown:
        raise ValueError(
            f"Tipos de evento desconocidos: {sorted(unknown)}. "
            "¿Ha cambiado la app el nombre de algún evento?"
        )