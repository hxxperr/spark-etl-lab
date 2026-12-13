# Учебный ETL на Python и PySpark

Открой каталог `spark-etl-lab` в VS Code и запускай команды из корня проекта.

## Где что лежит

| Папка | Содержимое |
| --- | --- |
| [`docs/`](docs/Praktikum_Python_PySpark.html) | Гайд с заданиями по неделям. |
| [`notebooks/`](notebooks/) | Уроки Jupyter. |
| [`exercises/`](exercises/) | Твой `practice.py` и генератор 100 заказов. |
| [`etl/`](etl/) | Эталонные скрипты на Python и PySpark, сверка и витрина. |
| [`tests/`](tests/) | Тесты эталона и твоей реализации. |
| [`data/`](data/) | Входные CSV. |
| [`out/`](out/) | Результаты запусков. Ранние CSV из корня лежат в `out/archive/`. |

## Python 3.11 или 3.12

```powershell
python -m etl.clean_orders
python -m unittest discover -s tests -v
```

Ожидается `input=6 clean=3 rejected=3 total=250.00`. Результат в `out/python`.
При наличии pytest можно выполнить `python -m pytest -q`.

Запуск твоего решения на 100 заказах:

```powershell
python -m exercises.practice --input data/orders_100.csv --output out/practice_100
```

Чтобы заново создать входной набор, выполни `python -m exercises.generate_orders`.

## PySpark в Docker

Запусти Docker Desktop и выполни из папки проекта:

```powershell
docker compose run --build --rm spark
```

Образ содержит Python 3.11, Java 17 и PySpark 4.0.2. Команда запускает обработку заказов на Python и в Spark, затем сверяет строки. Ожидается `Matched clean=3 rejected=3`. CSV сохраняются в `out/docker/python`, Parquet — в `out/docker/spark`.

Чтобы запустить только тесты Python в том же контейнере:

```powershell
docker compose run --rm spark python -m unittest discover -s tests -v
```

## Уроки в Jupyter через VS Code

1. Запусти Docker Desktop и открой папку проекта в VS Code с расширением **Dev Containers**.
2. Нажми `Ctrl+Shift+P` и выбери **Dev Containers: Reopen in Container**. VS Code соберёт окружение и установит расширения Python и Jupyter внутри него.
3. Открой [первый урок PySpark](notebooks/week02_01_first_dataframe.ipynb). В правом верхнем углу выбери **Select Kernel → Python Environments** и Python из `/usr/local/bin/python`.
4. Запускай ячейки по очереди через `Shift+Enter`. VS Code показывает результат под каждой ячейкой и сохраняет ноутбук в папке проекта на Windows.

Первый урок использует `data/orders.csv`. Ты увидишь шесть исходных заказов, проверишь типы колонок и напишешь свой фильтр. Следующие упражнения продолжат ту же обработку в ноутбуках, а полный прогон в разделе выше пригодится для сверки результатов.

## PySpark в Ubuntu

Настрой Python 3.11 или 3.12, JDK 17 и PySpark 4.0.2. Для Windows в гайде есть пошаговый запуск в Ubuntu через WSL2.

```bash
python -m pip install pyspark==4.0.2
python -m etl.clean_orders
python -m etl.spark_etl
python -m etl.check_spark
python -m etl.build_kpi
```

Последние три скрипта запускают Spark локально. Сверка ожидает `Matched clean=3 rejected=3`.
Витрина состоит из трёх строк, её суммы по регионам равны 120.50, 79.50 и 50.00.

Код работает с фиксированной схемой учебных данных. Используй отдельную папку для входа и учебных результатов. Скрипты пересоздают свои выходные файлы и каталоги при повторном запуске.
