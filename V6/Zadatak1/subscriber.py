import datetime
import json
import sqlite3
import paho.mqtt.client as mqtt

BROKER = "localhost"
PORT = 1883
TOPIC = "uredjaj/senzor/podaci"
DB_NAME = "senzor_podaci.db"


def init_db():
  conn = sqlite3.connect(DB_NAME)
  cursor = conn.cursor()
  cursor.execute("""
        CREATE TABLE IF NOT EXISTS merenja (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            temperatura REAL NOT NULL,
            vlaznost REAL NOT NULL
        )
    """)
  conn.commit()
  conn.close()


def save_to_db(temp, hum):
  try:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute(
        "INSERT INTO merenja (timestamp, temperatura, vlaznost) VALUES (?, ?,"
        " ?)",
        (timestamp, float(temp), float(hum)),
    )
    conn.commit()
    conn.close()
    print("[BAZA] Temperatura i vlažnost uspešno sačuvane.")
  except Exception as e:
    print(f"[BAZA] Greška prilikom upisa: {e}")


def on_message(client, userdata, msg):
  try:
    payload = msg.payload.decode("utf-8")
    data = json.loads(payload)

    temp = data.get("temperatura")
    hum = data.get("vlaznost")

    print(
        f"[PRIMLJENO] Tema: {msg.topic} ---> Temp: {temp}°C | Vlažnost:"
        f" {hum}%"
    )

    if temp is not None and hum is not None:
      save_to_db(temp, hum)

  except json.JSONDecodeError:
    print("[GREŠKA] Primljeni payload nije validan JSON format.")


def on_connect(client, userdata, flags, rc):
  if rc == 0:
    print("Uspešno povezan sa brokerom!")
    client.subscribe(TOPIC)
    print(f"Pretplaćen na temu: '{TOPIC}'. Čekanje poruka...\n")
  else:
    print(f"Konekcija nije uspela, kod greške: {rc}")


if __name__ == "__main__":
  init_db()

  client = mqtt.Client()
  client.on_connect = on_connect
  client.on_message = on_message

  client.connect(BROKER, PORT, 60)
  client.loop_forever()