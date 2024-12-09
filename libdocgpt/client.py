from json import dump

from httpx import AsyncClient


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
        content_type="html"
):
    if content_type not in ("html", "pdf"):
        raise ValueError(f"content_type must be either 'html' or 'pdf', not {content_type}")

    return await client.post(
        f"{basic_url}/conversions/jobs/{content_type}",
        files={"file": file}
    )


if __name__ == '__main__':
    from asyncio import run
    from sys import stdin, stdout


    async def main():
        client = AsyncClient(
            timeout=120,
        )

        response = await call_post_jobs_conversions(
            client,
            file=stdin.read(),
        )
        content = response.json()
        dump(content, stdout)


    run(main())
