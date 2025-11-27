from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import os
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import time
from pathlib import Path

# Load environment variables correctly (FIX)
ROOT = Path(__file__).resolve().parent.parent
env_vars = dotenv_values(ROOT / ".env")
Groq_API_Key = env_vars.get("Groq_API_Key")
Username = env_vars.get("Username")  # FIX
Assistantname = env_vars.get("Assistantname")  # FIX

classes = [
    "zCubwf", "hgKElc", "LTKOO sY7ric", "Z0LcW", "gsrt vk_bk FzvWSb YwPhnf", "pclqee",
    "tw-Data-text tw-text-small tw-ta", "IZ6rdc", "O5uR6d LTKOO", "vIzY6d",
    "webanswers-webanswers_table__webanswers-table", "dDoNo ikb4Bb gsrt",
    "sXLa0e", "LWkfKe", "VQF4g", "qv3Wpe", "kno-rdesc", "SPZz6b"
]

useragent = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.75 Safari/537.36'

client = Groq(api_key=Groq_API_Key)

professional_responses = [
    "Your satisfaction is my top priority, feel free to reach out if there's anything else I can help you with.",
    "I am at your service for any additional questions or support you may need—don't hesitate to ask."
]

messages = []

# FIX: use env username instead of os.environ
SystemChatBot = [{
    "role": "system",
    "content": f"Hello, I am {Username}, You're a content writer. You have to write content like letters, codes, applications, essays, notes, songs, poems etc."
}]

def GoogleSearch(Topic):
    search(Topic)
    return True


def OpenNotepad(File):
    try:
        abs_path = os.path.abspath(File)
        print(f"Opening Notepad for file: {abs_path}")
        subprocess.Popen(["notepad.exe", abs_path])
    except Exception as e:
        print(f"Failed to open Notepad: {e}")


def Content(Topic):
    print(f"Generating content for: {Topic}")
    os.makedirs("Data", exist_ok=True)

    def ContentWriterAI(prompt):
        try:
            messages.append({"role": "user", "content": f"{prompt}"})
            completion = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=SystemChatBot + messages,
                max_tokens=2048,
                temperature=0.7,
                top_p=1,
                stream=True,
                stop=None
            )
            Answer = ""
            for chunk in completion:
                if chunk.choices[0].delta.content:
                    Answer += chunk.choices[0].delta.content
            Answer = Answer.replace("</s>", "")
            messages.append({"role": "assistant", "content": Answer})
            return Answer
        except Exception as e:
            print(f"AI call failed: {e}")
            return ""

    # FIX: lowercase version
    Topic = Topic.replace("content ", "")
    ContentByAI = ContentWriterAI(Topic)
    print(f"AI content: {ContentByAI}")

    file_path = os.path.abspath(f"Data/{Topic.lower().replace(' ', '_')}.txt")
    if not ContentByAI.strip():
        print("AI returned empty content. Not creating file or opening Notepad.")
        return False

    with open(file_path, "w", encoding="utf-8") as file:
        file.write(ContentByAI)

    time.sleep(0.5)
    OpenNotepad(file_path)
    return True


def YouTubeSearch(Topic):
    Url4Search = f"https://www.youtube.com/results?search_query={Topic}"
    webbrowser.open(Url4Search)
    return True


def PlayYouTube(query):
    playonyt(query)
    return True


def OpenApp(app, sess=requests.session()):
    try:
        print(f"Trying to open app: {app}")
        appopen(app, match_closest=True, output=True, throw_error=True)
        print("App opened successfully.")
        return True
    except Exception as e:
        print(f"AppOpener failed: {e}")

        def extract_links(html):
            if html is None:
                return []
            soup = BeautifulSoup(html, 'html.parser')
            links = soup.find_all('a', {'jsname': 'UWckNb'})
            return [link.get('href') for link in links]

        def search_google(query):
            url = f"https://www.google.com/search?q={query}"
            headers = {"User-Agent": useragent}
            response = sess.get(url, headers=headers)
            if response.status_code == 200:
                return response.text
            else:
                return None

        html = search_google(app)
        if html:
            links = extract_links(html)
            if links:
                webopen(links[0])
                return True
        return False


def CloseApp(app):
    print(f"Trying to close app: {app}")
    if "chrome" in app:
        pass
    else:
        try:
            close(app, match_closest=True, output=True, throw_error=True)
            return True
        except Exception as e:
            print(f"Failed to close app: {e}")
            return False


# ❌ FIX: Remove automatic close command on import
# CloseApp("whatsapp")


def System(command):
    def mute():
        keyboard.press_and_release("volume mute")

    def unmute():
        keyboard.press_and_release("volume mute")

    def volume_up():
        keyboard.press_and_release("volume up")

    def volume_down():
        keyboard.press_and_release("volume down")

    if command == "mute":
        mute()
    elif command == "unmute":
        unmute()
    elif command == "volume up":
        volume_up()
    elif command == "volume down":
        volume_down()

    return True


async def TranslateAndExecute(commands: list[str]):
    print(f"Received commands: {commands}")
    funcs = []
    for command in commands:
        print(f"Processing command: {command}")

        if command.startswith("open "):
            if "open it" in command:
                pass
            elif "open file" == command:
                pass
            else:
                fun = asyncio.to_thread(OpenApp, command.removeprefix("open "))
                funcs.append(fun)

        elif command.startswith("close "):
            fun = asyncio.to_thread(CloseApp, command.removeprefix("close "))
            funcs.append(fun)

        elif command.startswith("play "):
            fun = asyncio.to_thread(PlayYouTube, command.removeprefix("play "))
            funcs.append(fun)

        elif command.startswith("content "):
            fun = asyncio.to_thread(Content, command.removeprefix("content "))
            funcs.append(fun)

        elif command.startswith("google search "):
            fun = asyncio.to_thread(GoogleSearch, command.removeprefix("google search "))
            funcs.append(fun)

        elif command.startswith("youtube search "):
            fun = asyncio.to_thread(YouTubeSearch, command.removeprefix("youtube search "))
            funcs.append(fun)

        elif command.startswith("system "):
            fun = asyncio.to_thread(System, command.removeprefix("system "))
            funcs.append(fun)

        else:
            print(f"No Function Found. For {command}")

    results = await asyncio.gather(*funcs)
    for result in results:
        yield result


async def Automation(commands: list[str]):
    async for result in TranslateAndExecute(commands):
        pass
    return True
