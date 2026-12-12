"""Create SQLite database from sql/schema.sql, load data/clean/ CSVs,
execute all 7 queries in sql/queries.sql, and export results to reports/sql_outputs/.
"""

import csv
import re
import sqlite3
from pathlib import Path


def load_csv_into_table(conn: sqlite3.Connection, table_name: str, csv_path: Path) -> int:
    """Load a CSV file into the specified SQLite table using its header columns."""
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        headers = next(reader)
        rows = list(reader)

    placeholders = ", ".join(["?"] * len(headers))
    cols = ", ".join(headers)
    sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"
    conn.executemany(sql, rows)
    return len(rows)


def parse_named_queries(queries_sql_path: Path) -> list[tuple[str, str]]:
    """Split sql/queries.sql into (query_name, sql_statement) pairs."""
    text = queries_sql_path.read_text(encoding="utf-8")
    pattern = re.compile(r"--\s*QUERY\s+\d+:\s*([a-zA-Z0-9_]+)")
    matches = list(pattern.finditer(text))
    parsed = []
    for idx, match in enumerate(matches):
        name = match.group(1)
        start = match.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
        block = text[start:end].strip()
        # Remove comment-only lines and keep the SQL statement
        sql_lines = [line for line in block.splitlines() if not line.strip().startswith("--")]
        stmt = "\n".join(sql_lines).strip()
        if stmt:
            parsed.append((name, stmt))
    return parsed


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    schema_path = root / "sql" / "schema.sql"
    queries_path = root / "sql" / "queries.sql"
    clean_dir = root / "data" / "clean"
    db_path = root / "data" / "student_analytics.db"
    outputs_dir = root / "reports" / "sql_outputs"
    outputs_dir.mkdir(parents=True, exist_ok=True)

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(schema_path.read_text(encoding="utf-8"))

        load_order = [
            ("dim_semester", clean_dir / "dim_semester.csv"),
            ("dim_student", clean_dir / "dim_student.csv"),
            ("dim_subject", clean_dir / "dim_subject.csv"),
            ("fact_student_performance", clean_dir / "fact_student_performance.csv"),
        ]
        print(f"Created SQLite database: {db_path}")
        for table, csv_file in load_order:
            count = load_csv_into_table(conn, table, csv_file)
            print(f"  Loaded {count} rows into {table}")
        conn.commit()

        queries = parse_named_queries(queries_path)
        print(f"\nExecuting {len(queries)} analytical queries:")
        for q_name, stmt in queries:
            cursor = conn.execute(stmt)
            cols = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            out_csv = outputs_dir / f"{q_name}.csv"
            with out_csv.open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(cols)
                writer.writerows(rows)
            print(f"  {q_name}.csv -> {len(rows)} rows")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
