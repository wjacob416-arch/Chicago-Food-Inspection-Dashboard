
import requests
import database

API_URL = "https://data.cityofchicago.org/resource/4ijn-s7e5.json"


def fetch_url():
    response = requests.get(
        API_URL,
        params={
            "$limit": 10000,
            "$order": "inspection_date DESC, inspection_id DESC"
        },
        timeout=(5, 30)
    )

    response.raise_for_status()
    records = response.json()

    if not isinstance(records, list) or not records:
        raise ValueError("Invalid or empty API response")

    return records


def load_data(records=None):
    if records is None:
        records = fetch_url()

    conn = database.get_connection()
    processed = 0
    skipped = 0
    seen_inspections = set()
    seen_licenses = set()

    try:
        for record in records:
            raw_id = str(record.get("inspection_id") or "")
            license_number = str(record.get("license_") or "").strip()
            name = str(record.get("dba_name") or "").strip()
            address = str(record.get("address") or "")
            zip_code = str(record.get("zip") or "")
            date = record.get("inspection_date") or ""
            result = record.get("results") or ""
            inspection_type = record.get("inspection_type") or ""

            if (
                not raw_id.isdigit()
                or not license_number.isdigit()
                or int(license_number) <= 0
                or not name
                or not date
                or not result
            ):
                skipped += 1
                continue

            inspection_id = int(raw_id)

            if inspection_id in seen_inspections:
                skipped += 1
                continue

            seen_inspections.add(inspection_id)

            if license_number not in seen_licenses:
                conn.execute("""
                    INSERT INTO establishment
                        (license_number, name, address, zip_code)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(license_number) DO UPDATE SET
                        name = excluded.name,
                        address = excluded.address,
                        zip_code = excluded.zip_code
                """, (license_number, name, address, zip_code))

                seen_licenses.add(license_number)

            conn.execute("""
                INSERT INTO inspection
                    (id, license_number, date, result, inspection_type)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    license_number = excluded.license_number,
                    date = excluded.date,
                    result = excluded.result,
                    inspection_type = excluded.inspection_type
            """, (
                inspection_id,
                license_number,
                date,
                result,
                inspection_type
            ))

            conn.execute(
                "DELETE FROM violation WHERE inspection_id = ?",
                (inspection_id,)
            )

            violations_text = record.get("violations") or ""

            for violation in violations_text.split("|"):
                violation = violation.strip()

                if violation:
                    conn.execute("""
                        INSERT INTO violation
                            (inspection_id, description)
                        VALUES (?, ?)
                    """, (inspection_id, violation[:500]))

            processed += 1

        if processed == 0:
            raise ValueError("No valid inspections to import")

        conn.commit()

        print(f"Inspections processed: {processed:,}")
        print(f"Records skipped: {skipped:,}")
        print("Data loaded successfully.")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    database.create_database()
    load_data()
