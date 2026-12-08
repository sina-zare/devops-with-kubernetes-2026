
import os
import time
import urllib.request
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse

PORT = int(os.getenv("PORT", "8080"))

IMAGE_DIR = os.getenv("IMAGE_DIR", "/usr/src/app/data")
IMAGE_PATH = os.path.join(IMAGE_DIR, "image.jpg")
TEMP_IMAGE_PATH = os.path.join(IMAGE_DIR, "image.tmp")

IMAGE_URL = "https://picsum.photos/1200"
CACHE_DURATION = int(os.getenv("CACHE_DURATION", "600")) # 10 mins

app = FastAPI()

def download_image():
    try:
        urllib.request.urlretrieve(IMAGE_URL, TEMP_IMAGE_PATH)
        os.replace(TEMP_IMAGE_PATH, IMAGE_PATH)

        print("Image cache refreshed.", flush=True)
        return True

    except Exception as e:
        if os.path.exists(TEMP_IMAGE_PATH):
            os.remove(TEMP_IMAGE_PATH)

        print(f"Image download failed: {e}", flush=True)
        return False


def get_image():
    os.makedirs(IMAGE_DIR, exist_ok=True)

    if not os.path.exists(IMAGE_PATH):
        if not download_image():
            raise RuntimeError("Unable to download initial image")

        return IMAGE_PATH

    image_age = time.time() - os.path.getmtime(IMAGE_PATH)

    if image_age >= CACHE_DURATION:
        print("Image cache expired. Refreshing...", flush=True)

        if not download_image():
            print("Serving previous image as fallback.", flush=True)

    return IMAGE_PATH


@app.get("/todo", response_class=HTMLResponse)
def home():
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Todo App</title>
        <style>
            body {
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                min-height: 100vh;
                margin: 0;
                text-align: center;
            }
        </style>
    </head>
    <body>
        <h1>Todo App</h1>
        <p>The application is running successfully.</p>
        <img src="/todo/image" alt="Random Picsum image" width="500" height="400">
        <p>Image age: <span id="image-age">Loading...</span> seconds</p>

        <script>
            async function updateImageAge() {
                try {
                    const response = await fetch("/todo/image-info");
                    const data = await response.json();

                    document.getElementById("image-age").textContent =
                        data.image_age ?? "Unavailable";
                } catch (error) {
                    document.getElementById("image-age").textContent = "Error";
                }
            }

            updateImageAge();
            setInterval(updateImageAge, 1000);
        </script>
    </body>
    </html>
    """


@app.get("/todo/image")
def image():
    try:
        return FileResponse(
            get_image(),
            media_type="image/jpeg",
            headers={"Cache-Control": "no-store"}
        )
    except Exception as e:
        print(f"Image endpoint failed: {e}", flush=True)
        raise HTTPException(status_code=502, detail="Unable to retrieve image")


@app.get("/todo/image-info")
def image_info():
    if not os.path.exists(IMAGE_PATH):
        return JSONResponse({"image_age": None})

    image_age = time.time() - os.path.getmtime(IMAGE_PATH)

    return {"image_age": int(image_age)}


print(f"Server started in port {PORT}", flush=True)
uvicorn.run(app, host="0.0.0.0", port=PORT)
