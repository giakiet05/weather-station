import dht
import machine
import time
import network
from umqtt.simple import MQTTClient

# Wifi config
ssid = "TestWifi"
password = "05012005"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(ssid, password)

print("Connecting to Wifi..", end="")
while not wlan.isconnected():
    time.sleep(0.5)
    print(".", end="")

print("\nWifi connected!", wlan.ifconfig())

# MQTT config
mqtt_server = "192.168.1.63"
client_id = "esp32_dht11"
topic_temp = b"esp32/temperature"
topic_hum = b"esp32/humidity"

client = MQTTClient(client_id, mqtt_server)
client.connect()
print("MQTT connected!")

# DHT11 config
dht_pin = machine.Pin(4)
sensor = dht.DHT11(dht_pin)

while True:
    try:
        sensor.measure()
        temp = sensor.temperature()
        hum = sensor.humidity()
        
        print(f"Temperature: {temp}°C\t Humidity: {hum}%")
        
        client.publish(topic_temp, str(temp))
        client.publish(topic_hum, str(hum))
        
    except Exception as e:
        print("Error reading sensor:", e)
    
    time.sleep(5)
     