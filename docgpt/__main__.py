from os import environ

from fastapi import FastAPI
from openai import AsyncClient

from docgpt import main

if __name__ == "__main__":
    app = FastAPI()
    api_key = environ.get("OPENAI_API_KEY")
    main(
        app,
        AsyncClient(api_key=api_key),
    )
