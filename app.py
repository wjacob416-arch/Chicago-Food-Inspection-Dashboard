
from flask import Flask, render_template, request, abort
import database
import fetch_data

app = Flask(__name__)

database.create_database()

conn = database.get_connection()

try:
    inspection_count = conn.execute(
        "SELECT COUNT(*) FROM inspection"
    ).fetchone()[0]
finally:
    conn.close()

if inspection_count == 0:
    fetch_data.load_data()
else:
    print(f"Using {inspection_count:,} cached inspections.")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/search")
def search():
    q = request.args.get("q", "")
    zip_code = request.args.get("zip", "")

    conn = database.get_connection()

    try:
        if zip_code:
            results = conn.execute(
                """SELECT * FROM establishment
                   WHERE zip_code = ?
                   AND name LIKE ? COLLATE NOCASE""",
                (zip_code, f"%{q}%")
            ).fetchall()
        else:
            results = conn.execute(
                """SELECT * FROM establishment
                   WHERE name LIKE ? COLLATE NOCASE""",
                (f"%{q}%",)
            ).fetchall()

    finally:
        conn.close()

    return render_template(
        "results.html",
        results=results,
        q=q,
        zip=zip_code
    )


@app.route("/restaurant/<license_number>")
def details(license_number):
    conn = database.get_connection()

    try:
        establishment = conn.execute(
            """SELECT * FROM establishment
               WHERE license_number = ?""",
            (license_number,)
        ).fetchone()

        if establishment is None:
            abort(404)

        inspections = conn.execute(
            """SELECT i.id, i.date, i.result,
                      i.inspection_type,
                      GROUP_CONCAT(
                          v.description, CHAR(10)
                      ) AS violations
               FROM inspection i
               LEFT JOIN violation v
                   ON v.inspection_id = i.id
               WHERE i.license_number = ?
               GROUP BY i.id, i.date, i.result,
                        i.inspection_type
               ORDER BY i.date DESC, i.id DESC""",
            (license_number,)
        ).fetchall()

    finally:
        conn.close()

    return render_template(
        "detail.html",
        establishment=establishment,
        inspections=inspections
    )


if __name__ == "__main__":
    app.run(debug=True)
