
import os
from pathlib import Path
from dotenv import load_dotenv
import snowflake.connector

# Locate the project root and load credentials
PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")

required = [
    "SNOWFLAKE_ACCOUNT",
    "SNOWFLAKE_USER",
    "SNOWFLAKE_PASSWORD",
    "SNOWFLAKE_WAREHOUSE",
    "SNOWFLAKE_DATABASE",
    "SNOWFLAKE_SCHEMA",
]

missing = [key for key in required if not os.getenv(key)]

if missing:
    raise ValueError(f"Missing .env settings: {', '.join(missing)}")

conn = None

try:
    conn = snowflake.connector.connect(
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
    )

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            CURRENT_USER(),
            CURRENT_ROLE(),
            CURRENT_WAREHOUSE(),
            CURRENT_DATABASE(),
            CURRENT_SCHEMA()
    """)

    result = cursor.fetchone()

    print("SUCCESS: Connected to Snowflake!")
    print("User:", result[0])
    print("Role:", result[1])
    print("Warehouse:", result[2])
    print("Database:", result[3])
    print("Schema:", result[4])

except Exception as error:
    print("Snowflake connection failed.")
    print("Error:", error)

finally:
    if conn:
        conn.close()
