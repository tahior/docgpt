import os

from fastapi import FastAPI
from openai import AsyncClient
from uvicorn import run

from libdocgpt.routes import register_routes


def main(app: FastAPI, client: AsyncClient):
    register_routes(app, client)
    run(
        app,
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "1337")),
    )


__all__ = ["main"]
__license__ = "evalyou Commercial License"
__author__ = "ransomware"
