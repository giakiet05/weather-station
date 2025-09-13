from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import paho.mqtt.client as mqtt
import asyncio
import json

loop = asyncio.get_event_loop()  # lấy loop chính của FastAPI

app = FastAPI()
templates = Jinja2Templates(directory="templates")

MQTT_BROKER = "192.168.1.63"
MQTT_PORT = 1883
TOPIC_TEMP = "esp32/temperature"
TOPIC_HUM = "esp32/humidity"

active_connections: list[WebSocket] = []
latest_data = {"temp": None, "hum": None}


# MQTT setup
def on_connect(client, userdata, flags, rc):
    print("Connected to MQTT broker" if rc == 0 else f"Failed, code {rc}")
    client.subscribe(TOPIC_TEMP)
    client.subscribe(TOPIC_HUM)


def on_message(client, userdata, msg):
    payload = msg.payload.decode()
    if msg.topic == TOPIC_TEMP:
        latest_data["temp"] = payload
        print(f"Temperature received: {payload}")
    elif msg.topic == TOPIC_HUM:
        latest_data["hum"] = payload
        print(f"Humidity received: {payload}")

    data = {"temp": latest_data["temp"], "hum": latest_data["hum"]}
    for ws in active_connections:
        try:
            loop.create_task(ws.send_text(json.dumps(data)))
        except Exception as e:
            print("Error sending to WS:", e)


mqtt_client = mqtt.Client(client_id="fastapi_server")
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
mqtt_client.loop_start()


# FastAPI routes
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse(
        "index.html", {"request": request, "data": latest_data}
    )


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    active_connections.append(ws)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(ws)


@app.get("/latest")
def latest():
    return latest_data
