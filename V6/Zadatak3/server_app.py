from flask import Flask, jsonify, render_template, request
import sqlite3

app = Flask(__name__)
DB_NAME = "senzor_podaci.db"


@app.route("/")
def index():
  return render_template("index.html")


@app.route("/data")
def get_data():
  limit = request.args.get("limit", 20, type=int)

  try:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    
    cursor.execute(
        """
            SELECT timestamp, temperatura, vlaznost 
            FROM (
                SELECT timestamp, temperatura, vlaznost 
                FROM merenja 
                ORDER BY id DESC 
                LIMIT ?
            ) ORDER BY id ASC
        """,
        (limit,),
    )
    rows = cursor.fetchall()
    conn.close()

    if not rows:
      return jsonify({
          "timestamps": [],
          "temperatures": [],
          "humidities": [],
          "min_temp": 0,
          "max_temp": 0,
          "avg_temp": 0,
      })

    timestamps = [row[0] for row in rows]
    temperatures = [row[1] for row in rows]
    humidities = [row[2] for row in rows]

    
    min_temp = min(temperatures)
    max_temp = max(temperatures)
    avg_temp = round(sum(temperatures) / len(temperatures), 2)

    return jsonify({
        "timestamps": timestamps,
        "temperatures": temperatures,
        "humidities": humidities,
        "min_temp": min_temp,
        "max_temp": max_temp,
        "avg_temp": avg_temp,
    })

  except Exception as e:
    return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
  app.run(debug=True, host="0.0.0.0", port=5000)