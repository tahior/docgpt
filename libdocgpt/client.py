from httpx import AsyncClient
from orjson.orjson import dumps


async def call_post_cv_conversions(
        client: AsyncClient,
        file: bytes,
        basic_url: str = "http://localhost:1337",
):
    return await client.post(
        f"{basic_url}/conversions/cvs",
        files={"file": file},
    )


async def call_post_jobs_conversions(
        client: AsyncClient,
        file: str,
        basic_url: str = "http://localhost:1337",
        content_type="text/html"
):
    return await client.post(
        f"{basic_url}/conversions/jobs",
        files=[
            ("file", ("job_posting" + (".html" if content_type else ".pdf"), file, content_type))
        ],
    )


if __name__ == '__main__':
    from asyncio import run
    from sys import stdin, stdout


    async def main():
        client = AsyncClient(
            timeout=120,
        )

        response = await call_post_cv_conversions(
            client,
            file=stdin.buffer.read(),
        )
        content = response.json().get("choices")[0].get("message").get("content")
        print(content)

    run(main())
