import os
import time
import psycopg2
from flask import Flask, request, jsonify

app = Flask(__name__)


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "progetto"),
        user=os.getenv("DB_USER", "appuser"),
        password=os.getenv("DB_PASSWORD", "apppassword"),
    )


def wait_for_db():
    last_error = None

    for _ in range(10):
        try:
            conn = get_connection()
            conn.close()
            return
        except Exception as exc:
            last_error = exc
            time.sleep(2)

    raise RuntimeError(f"Database non disponibile: {last_error}")


@app.route("/health", methods=["GET"])
def health():
    try:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        result = cur.fetchone()[0]
        cur.close()
        conn.close()

        return jsonify({
            "status": "ok",
            "database": "reachable",
            "result": result
        })
    except Exception as exc:
        return jsonify({
            "status": "error",
            "detail": str(exc)
        }), 500


@app.route("/items", methods=["POST"])
def create_item():
    data = request.get_json(silent=True)

    if not data or "name" not in data:
        return jsonify({
            "error": "Request body must be JSON with field 'name'"
        }), 400

    name = data["name"]

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "error": "Field 'name' must be a non-empty string"
        }), 400

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO items (name)
        VALUES (%s)
        RETURNING id, name, created_at;
        """,
        (name.strip(),)
    )
    item_id, item_name, created_at = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    return jsonify({
        "id": item_id,
        "name": item_name,
        "created_at": created_at.isoformat()
    }), 201


@app.route("/items", methods=["GET"])
def list_items():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT id, name, created_at
        FROM items
        ORDER BY id ASC;
        """
    )

    items = []
    for item_id, name, created_at in cur.fetchall():
        items.append({
            "id": item_id,
            "name": name,
            "created_at": created_at.isoformat()
        })

    cur.close()
    conn.close()

    return jsonify(items)


if __name__ == "__main__":
    wait_for_db()
    app.run(host="0.0.0.0", port=5000)