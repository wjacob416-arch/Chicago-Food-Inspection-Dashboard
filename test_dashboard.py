
import database
import fetch_data
import tempfile
import json
import re

from pathlib import Path
from unittest.mock import patch


def check(name, condition):
    assert condition, f"FAIL: {name}"
    print(f"PASS: {name}")


with tempfile.TemporaryDirectory() as directory:
    with patch.object(
        database, "DB_PATH",
        Path(directory) / "test.db"
    ):
        database.create_database()

        base = {
            "license_": "12345",
            "dba_name": "Test Restaurant",
            "address": "123 Test Street",
            "zip": "60636",
            "inspection_date": "2026-12-01",
            "inspection_type": "Canvass"
        }

        records = [
            dict(base, inspection_id="101",
                 results="Pass",
                 violations="Violation A|Violation B|Violation C"),

            dict(base, inspection_id="102",
                 results="Fail", violations=""),

            dict(base, inspection_id="103",
                 results="Pass w/ Conditions", violations=""),

            dict(base, inspection_id="104",
                 results="No Entry", violations="")
        ]

        fetch_data.load_data(records)
        fetch_data.load_data(records)

        conn = database.get_connection()

        try:
            check("Unique establishments",
                  conn.execute(
                      "SELECT COUNT(*) FROM establishment"
                  ).fetchone()[0] == 1)

            check("No duplicate inspections",
                  conn.execute(
                      "SELECT COUNT(*) FROM inspection"
                  ).fetchone()[0] == 4)

            check("No duplicate violations",
                  conn.execute(
                      "SELECT COUNT(*) FROM violation"
                  ).fetchone()[0] == 3)

            check("Foreign key integrity",
                  not conn.execute(
                      "PRAGMA foreign_key_check"
                  ).fetchall())
        finally:
            conn.close()

        with patch.object(
            fetch_data, "fetch_url",
            side_effect=AssertionError("Unexpected API request")
        ):
            from app import app

            client = app.test_client()

            check("Home page",
                  client.get("/").status_code == 200)

            check("ZIP search",
                  b"Test Restaurant" in
                  client.get("/search?zip=60636").data)

            check("Name search",
                  b"Test Restaurant" in
                  client.get("/search?q=Test").data)

            check("Nonmatching ZIP",
                  b"Test Restaurant" not in
                  client.get("/search?zip=00000").data)

            response = client.get("/restaurant/12345")
            page = response.get_data(as_text=True)

            check("Inspection detail page",
                  response.status_code == 200)

            check("One row per inspection",
                  page.count("<tr>") == 5)

            match = re.search(
                r"const results\s*=\s*(\[.*?\]);",
                page, re.DOTALL
            )

            check("Chart data available", match is not None)

            results = json.loads(match.group(1))

            check("Accurate chart counts",
                  sorted(results) == sorted([
                      "Pass", "Fail",
                      "Pass w/ Conditions", "No Entry"
                  ]))

            check("All violations displayed",
                  all(v in page for v in [
                      "Violation A",
                      "Violation B",
                      "Violation C"
                  ]))

            check("Missing establishment returns 404",
                  client.get("/restaurant/99999").status_code == 404)

        print("\nALL 14 TESTS PASSED")
