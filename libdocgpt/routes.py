from logging import getLogger
from typing import Annotated

from fastapi import FastAPI, File, UploadFile, HTTPException, Header
from openai import AsyncClient

from libdocgpt.ai import convert_pdf_to_job_json, convert_html_to_job_json, convert_pdf_to_cv_json

app = FastAPI()


def register_routes(app: FastAPI, client: AsyncClient) -> None:
    @app.post("/conversions/cvs")
    async def handle_post_conversions_cv(file: Annotated[bytes, File()]):
        result = await convert_pdf_to_cv_json(pdf_bytes=file, client=client)
        return result.dict()

    @app.post("/conversions/jobs")
    async def handle_post_conversions_job(
            file: UploadFile = File(...),
            content_type: str = Header(None)
    ):
        getLogger(__name__).info(f"Received file with content type: {file.content_type}")
        if content_type == "application/pdf":
            pdf_bytes = await file.read()
            result = await convert_pdf_to_job_json(pdf_bytes=pdf_bytes, client=client)
        elif content_type == "text/html":
            html_bytes = await file.read()
            text_content = html_bytes.decode("utf-8")
            result = await convert_html_to_job_json(html_content=text_content, client=client)
        else:
            raise HTTPException(status_code=415, detail="Unsupported Media Type")

        return result.dict()
