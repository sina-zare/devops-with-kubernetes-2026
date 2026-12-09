import os
import time
import random
import shutil
import urllib.request
import uvicorn

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse

PORT = int(os.getenv("PORT", "8080"))

# Directory containing the original local images
BASE_DIR = Path(__file__).resolve().parent
LOCAL_IMAGES_DIR = Path(os.getenv("LOCAL_IMAGES_DIR", BASE_DIR / "data"))

# Directory containing the cached image
IMAGE_DIR = Path(os.getenv("IMAGE_DIR", "/usr/src/app/cache"))
IMAGE_PATH = IMAGE_DIR / "image.jpg"
TEMP_IMAGE_PATH = IMAGE_DIR / "image.tmp"

IMAGE_URL = "https://picsum.photos/1200"
CACHE_DURATION = int(os.getenv("CACHE_DURATION", "600"))

app = FastAPI()


def download_image():
    try:
        urllib.request.urlretrieve(IMAGE_URL, TEMP_IMAGE_PATH)
        os.replace(TEMP_IMAGE_PATH, IMAGE_PATH)

        print("Image downloaded successfully.", flush=True)
        return True

    except Exception as e:
        if TEMP_IMAGE_PATH.exists():
            TEMP_IMAGE_PATH.unlink()

        print(f"Image download failed: {e}", flush=True)
        return False


def use_local_image():
    try:
        local_images = list(LOCAL_IMAGES_DIR.glob("*.jpg"))

        if not local_images:
            raise RuntimeError(f"No JPG images found in {LOCAL_IMAGES_DIR}")

        selected_image = random.choice(local_images)

        shutil.copyfile(selected_image, TEMP_IMAGE_PATH)
        os.replace(TEMP_IMAGE_PATH, IMAGE_PATH)

        print(
            f"Using local fallback image: {selected_image.name}",
            flush=True
        )
        return True

    except Exception as e:
        if TEMP_IMAGE_PATH.exists():
            TEMP_IMAGE_PATH.unlink()

        print(f"Local fallback failed: {e}", flush=True)
        return False


def refresh_image():
    if download_image():
        return True

    print("Trying local fallback...", flush=True)

    if use_local_image():
        return True

    print("Unable to refresh image.", flush=True)
    return False


def get_image():
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)

    if not IMAGE_PATH.exists():
        if not refresh_image():
            raise RuntimeError("Unable to retrieve initial image")

        return IMAGE_PATH

    image_age = time.time() - IMAGE_PATH.stat().st_mtime

    if image_age >= CACHE_DURATION:
        print("Image cache expired. Refreshing...", flush=True)

        if not refresh_image():
            print("Serving previous cached image.", flush=True)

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
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        * {
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: flex-start;
            min-height: 100vh;
            margin: 0;
            padding: 30px 20px;
            color: #333;
            background-color: #ffffff;
        }

        .app {
            width: 100%;
            max-width: 720px;
            text-align: center;
        }

        h1 {
            font-size: 30px;
            font-weight: 700;
            margin-bottom: 20px;
        }

        h2 {
            font-size: 21px;
            font-weight: 600;
            margin: 26px 0 16px;
        }

        .random-image {
            width: 180px;
            height: 180px;
            object-fit: cover;
            border-radius: 12px;
            box-shadow: 0 3px 8px rgba(0, 0, 0, 0.15);
        }

        .image-age {
            font-size: 13px;
            color: #777;
            margin-top: 8px;
        }

        .todo-form {
            display: flex;
            gap: 10px;
            width: 85%;
            margin: 45px auto 0;
        }

        .todo-form input {
            flex: 1;
            min-width: 0;
            padding: 11px;
            font-family: inherit;
            font-size: 14px;
            border: 2px solid #265b69;
            border-radius: 4px;
            outline: none;
        }

        .todo-form input:focus {
            border-color: #385f69;
        }

        .todo-form button {
            padding: 0 22px;
            font-family: inherit;
            font-size: 14px;
            font-weight: 600;
            color: white;
            background-color: #265b69;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }

        .todo-form button:hover {
            background-color: #1a3e47;
        }

        .todo-list {
            list-style: none;
            padding: 0;
            margin: 0;
            text-align: left;
        }

        .todo-list li {
            padding: 14px 16px;
            margin: 9px 0;
            background-color: #f8f8f8;
            border-left: 4px solid #265b69;
            border-radius: 5px;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.10);
            font-size: 14px;
            font-weight: 500;
        }

        @media (max-width: 500px) {
            .todo-form {
                width: 100%;
            }

            .todo-form button {
                padding: 0 15px;
            }
        }

        </style>
    </head>
    
    <body>
        <main class="app">

            <h1>Todo App</h1>

            <!-- Random image -->
            <img
                class="random-image"
                src="/todo/image"
                alt="Random image"
            >

            <p class="image-age">
                Image age:
                <span id="image-age">Loading...</span> seconds
            </p>

            <!-- Todo input -->
            <form class="todo-form">

                <input
                    type="text"
                    id="todo-input"
                    maxlength="140"
                    placeholder="Enter a new todo (max 140 characters)"
                >

                <button type="button">Send</button>

            </form>

            <!-- Todo list -->
            <h2>What needs to be done?</h2>

            <ul class="todo-list">
                <li>Learn Kubernetes basics</li>
                <li>Deploy application to cluster</li>
                <li>Configure persistent volumes</li>
            </ul>

        </main>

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
    if not IMAGE_PATH.exists():
        return JSONResponse({"image_age": None})

    image_age = time.time() - IMAGE_PATH.stat().st_mtime

    return {"image_age": int(image_age)}


print(f"Server started in port {PORT}", flush=True)
uvicorn.run(app, host="0.0.0.0", port=PORT)
