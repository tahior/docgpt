from typing import Annotated

from fastapi import FastAPI, File
from openai import AsyncClient

from libdocgpt.ai import convert_pdf_to_json


def register_routes(app: FastAPI, client: AsyncClient) -> None:
    @app.post("/conversions")
    async def handle_post_conversions(file: Annotated[bytes, File()]):
        result = await convert_pdf_to_json(pdf_bytes=file, client=client, )
        return result.dict()
