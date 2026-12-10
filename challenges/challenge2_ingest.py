"""Challenge 2 · Ingestion: from Postgres to the object storage, as Parquet.

Run:  python -m challenges.challenge2_ingest
"""
from lib.connection import buckets, query, s3, upload_parquet  # noqa: F401


def ingest() -> None:
        # 1. Crear el bucket solo si no existe (así se puede ejecutar dos veces)
    if "raw" not in buckets():
        s3().create_bucket(Bucket="raw")

    # 2. Copiar cada tabla a Parquet
    for table in ["users", "events"]:
        df = query(f"select * from {table}")
        upload_parquet(df, "raw", f"{table}.parquet")
        print(f"{table}: {df.height} filas -> raw/{table}.parquet")
    


if __name__ == "__main__":
    ingest()
