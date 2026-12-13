import argparse
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from etl.clean_orders import AMOUNT_FORMAT, DATE_FORMAT, FIELDS


def clean_and_reject(raw):
    order_id = F.trim(F.coalesce(F.col("order_id"), F.lit("")))
    customer_id = F.trim(F.coalesce(F.col("customer_id"), F.lit("")))
    date_text = F.trim(F.coalesce(F.col("order_date"), F.lit("")))
    amount_text = F.trim(F.coalesce(F.col("amount"), F.lit("")))
    parsed_date = date_text.try_cast("date")
    parsed_amount = amount_text.try_cast("decimal(12,2)")

    valid_date = (
        date_text.rlike(r"\A" + DATE_FORMAT + r"\z")
        & ~date_text.startswith("0000-")
        & parsed_date.isNotNull()
    )
    valid_amount = (
        amount_text.rlike(r"\A" + AMOUNT_FORMAT + r"\z")
        & parsed_amount.isNotNull()
    )
    reason = (
        F.when(order_id == "", "missing_order_id")
        .when(~valid_date, "invalid_order_date")
        .when(~valid_amount, "invalid_amount")
    )
    classified = raw.withColumn("reason", reason)

    clean = classified.filter(F.col("reason").isNull()).select(
        order_id.alias("order_id"),
        customer_id.alias("customer_id"),
        parsed_date.alias("order_date"),
        parsed_amount.alias("amount"),
    )
    rejected = classified.filter(F.col("reason").isNotNull()).select(
        *(F.coalesce(F.col(field), F.lit("")).alias(field) for field in FIELDS),
        "reason",
    )
    return clean, rejected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/orders.csv"))
    parser.add_argument("--output", type=Path, default=Path("out/spark"))
    args = parser.parse_args()

    spark = SparkSession.builder.master("local[2]").appName("Orders ETL").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    try:
        schema = ", ".join(f"{field} STRING" for field in FIELDS)
        raw = (spark.read.schema(schema)
               .option("header", True)
               .option("enforceSchema", False)
               .option("mode", "FAILFAST")
               .csv(args.input.resolve().as_uri()))

        clean, rejected = clean_and_reject(raw)
        clean_path = (args.output / "orders_clean").resolve().as_uri()
        rejected_path = (args.output / "orders_rejected").resolve().as_uri()
        clean.write.mode("overwrite").parquet(clean_path)
        rejected.write.mode("overwrite").parquet(rejected_path)

        saved_clean = spark.read.parquet(clean_path)
        saved_rejected = spark.read.parquet(rejected_path)
        saved_clean.printSchema()
        saved_clean.orderBy("order_id").show(truncate=False)
        saved_rejected.select("order_id", "reason").orderBy("order_id").show(truncate=False)
        saved_clean.agg(F.sum("amount").alias("total")).show()
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
