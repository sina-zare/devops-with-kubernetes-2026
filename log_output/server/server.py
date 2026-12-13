from fastapi import FastAPI
import uvicorn
import requests
import os

app = FastAPI()
PORT = int(os.getenv("PORT", "8787"))

@app.get("/")
def home():
    try:
        with open("/shared/log.txt", "r") as file:
            lines = file.readlines()

        # get pongs from file
        # with open("/data/pingpong.txt", "r") as counter_file:
        #     counter = counter_file.read().strip()

        # get pongs from http
        response = requests.get(
            "http://ping-pong-svc:80/pongs",
            timeout=5
        )

        counter = response.json()["pongs"] 
        return {
            "logs": lines,
            "counter": f"Ping / Pongs: {counter}"
        }

    except FileNotFoundError:
        return {"logs": [], "counter": "Ping / Pongs: 0"}
    
uvicorn.run(app, host="0.0.0.0", port=PORT)