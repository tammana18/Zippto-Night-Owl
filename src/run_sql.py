
import duckdb

# Connect to DuckDB
con = duckdb.connect()

# Load orders dataset
con.execute("""
    CREATE VIEW orders AS
    SELECT *
    FROM read_csv_auto('data/orders.csv')
""")

print("Orders table created successfully!")

# Execute SQL queries
with open("sql/01_data_quality.sql", "r") as file:
    sql_script = file.read()

for query in sql_script.split(";"):
    if query.strip():
        result = con.execute(query).fetchdf()
        print("\nQuery Result:")
        print(result)

con.close()
