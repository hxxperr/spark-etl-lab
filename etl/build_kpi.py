from pathlib import Path

from pyspark.sql import SparkSession, functions as F


KPI_SQL = """
SELECT
    o.order_date,
    COALESCE(c.region, 'UNMAPPED') AS region,
    COUNT(*) AS order_count,
    SUM(o.amount) AS revenue
FROM clean_orders AS o
LEFT JOIN customers AS c
    ON o.customer_id = c.customer_id
GROUP BY o.order_date, COALESCE(c.region, 'UNMAPPED')
"""


def build_kpi(orders, customers):
    return (
        orders.join(customers, "customer_id", "left")
        .withColumn("region", F.coalesce("region", F.lit("UNMAPPED")))
        .groupBy("order_date", "region")
        .agg(F.count("*").alias("order_count"), F.sum("amount").alias("revenue"))
    )


def main():
    spark = SparkSession.builder.master("local[2]").appName("Daily order KPI").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    try:
        orders = spark.read.parquet(Path("out/spark/orders_clean").resolve().as_uri())
        customers = (spark.read.schema("customer_id STRING, region STRING")
                     .option("header", True)
                     .option("enforceSchema", False)
                     .option("mode", "FAILFAST")
                     .csv(Path("data/customers.csv").resolve().as_uri()))

        duplicate_keys = customers.groupBy("customer_id").count().filter("count > 1")
        if duplicate_keys.limit(1).count():
            raise ValueError("Duplicate customer_id in customers.csv")

        by_dataframe = build_kpi(orders, customers).orderBy("order_date", "region")
        orders.createOrReplaceTempView("clean_orders")
        customers.createOrReplaceTempView("customers")
        by_sql = spark.sql(KPI_SQL).orderBy("order_date", "region")

        if by_dataframe.collect() != by_sql.collect():
            raise ValueError("DataFrame and SQL results differ")

        by_dataframe.show(truncate=False)
        by_dataframe.explain("formatted")
        destination = Path("out/spark/kpi_by_day_region").resolve().as_uri()
        by_dataframe.write.mode("overwrite").parquet(destination)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
