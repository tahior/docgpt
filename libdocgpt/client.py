from httpx import AsyncClient


async def call_post_conversions(
        client: AsyncClient,
        file: bytes,
        basic_url: str = "http://localhost:1337",
):
    return await client.post(
        f"{basic_url}/conversions",
        files={"file": file},
    )


if __name__ == '__main__':
    from asyncio import run
    from sys import stdin


    async def main():
        client = AsyncClient(
            timeout=120,
        )

        response = await call_post_conversions(
            client,
            file=stdin.buffer.read(),
        )
        print(response.json())


    run(main())
