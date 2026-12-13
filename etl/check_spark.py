import csv
from datetime import date
from decimal import Decimal
from pathlib import Path

from pyspark.sql import SparkSession


def read_csv(path):
    with Path(path).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def main():
    spark = SparkSession.builder.master("local[2]").appName("Check orders").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    try:
        python_clean = read_csv("out/python/orders_clean.csv")
        python_rejected = read_csv("out/python/orders_rejected.csv")
        spark_clean = spark.read.parquet(Path("out/spark/orders_clean").resolve().as_uri())
        spark_rejected = spark.read.parquet(
            Path("out/spark/orders_rejected").resolve().as_uri()
        )

        # These row-level checks are for the small training fixture.
        expected_clean = sorted((
            row["order_id"], row["customer_id"],
            date.fromisoformat(row["order_date"]), Decimal(row["amount"]),
        ) for row in python_clean)
        actual_clean = sorted(tuple(row) for row in spark_clean.collect())
        assert actual_clean == expected_clean, (actual_clean, expected_clean)

        columns = ("order_id", "customer_id", "order_date", "amount", "reason")
        expected_rejected = sorted(tuple(row[name] for name in columns)
                                   for row in python_rejected)
        actual_rejected = sorted(tuple(row[name] for name in columns)
                                 for row in spark_rejected.collect())
        assert actual_rejected == expected_rejected, (actual_rejected, expected_rejected)
        print(f"Matched clean={len(actual_clean)} rejected={len(actual_rejected)}")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
