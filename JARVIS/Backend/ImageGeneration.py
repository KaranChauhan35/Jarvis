import asyncio
from random import randint
from PIL import Image
import requests
from dotenv import get_key
import os
from time import sleep
import base64

# Function to open and display images based on a given prompt
def open_images(prompt):
    folder_path = r"Data"
    prompt = prompt.replace(" ", "_")

    Files = [f"{prompt}{i}.jpg" for i in range(1, 5)]

    for jpg_file in Files:
        image_path = os.path.join(folder_path, jpg_file)

        try:
            img = Image.open(image_path)
            print(f"Opening image: {image_path}")
            img.show()
            sleep(1)

        except IOError:
            print(f"Unable to open {image_path}")

# FREE MODEL ENDPOINT (Working)
API_URL = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-dev"

headers = {
    "Authorization": f"Bearer {get_key('.env', 'HuggingFaceAPIKey')}",
    "Content-Type": "application/json"
}

async def query(payload):
    response = await asyncio.to_thread(
        requests.post,
        API_URL,
        headers=headers,
        json=payload
    )

    if response.status_code != 200:
        print("Error:", response.text)
        return None

    try:
        data = response.json()
        img_b64 = data[0]["generated_image"]  # FREE MODEL FORMAT
        return base64.b64decode(img_b64)

    except Exception as e:
        print("Parsing error:", e)
        return None


async def generate_images(prompt: str):
    tasks = []

    for _ in range(4):
        payload = {
            "inputs": f"{prompt}, ultra detailed, 4K, seed={randint(0,999999)}"
        }
        tasks.append(asyncio.create_task(query(payload)))

    image_bytes_list = await asyncio.gather(*tasks)

    for i, image_bytes in enumerate(image_bytes_list):
        if image_bytes is None:
            print(f"Image {i+1} failed.")
            continue

        filename = fr"Data\{prompt.replace(' ', '_')}{i + 1}.jpg"
        with open(filename, "wb") as f:
            f.write(image_bytes)
            print("Saved:", filename)


def GenerateImages(prompt: str):
    asyncio.run(generate_images(prompt))
    open_images(prompt)


while True:
    try:
        base_dir = os.path.dirname(__file__)
        data_file = os.path.abspath(os.path.join(base_dir, "..", "Frontend", "Files", "ImageGeneration.data"))

        with open(data_file, "r") as f:
            Data = f.read().strip()

        parts = Data.split(",")
        if len(parts) == 2:
            Prompt, Status = parts
        else:
            Prompt, Status = "", "False"

        if Status == "True":
            print("Generating Images ...")
            GenerateImages(prompt=Prompt)

            with open(data_file, "w") as f:
                f.write("False,False")

            break

        else:
            sleep(1)

    except Exception as e:
        print(e)
