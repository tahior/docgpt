import os

from openai import AsyncClient
from openai.types.chat import ChatCompletion

from libdocgpt.pdf import pdf_to_url

SYSTEM_PROMPT = """
You will be provided with the content of a PDF page.
Your goal is to extract and transform this content into a structured JSON format suitable for a resume (CV).

Identify and extract key sections commonly found in resumes, such as:
- Personal Information
- Contact Details
- Education
- Work Experience
- Skills
- Certifications
- Projects
- Publications
- Languages
- Hobbies/Interests

Ensure the JSON output is well-structured and is valid under this json-schema:

{"$schema":"http://json-schema.org/draft-07/schema#","title":"Resume","type":"object","properties":{"name":{"type":"string","description":"Full name of the person"},"tagline":{"type":"string","description":"Brief professional title or tagline"},"image":{"type":"string","format":"uri","description":"URL of the profile image"},"email":{"type":"string","format":"email","description":"Email address"},"phone":{"type":"string","description":"Phone number"},"url":{"type":"string","format":"uri","description":"Personal website URL"},"summary":{"type":"string","description":"Personal summary or objective"},"nationalities":{"type":"array","items":{"type":"string","description":"Nationality code (ISO 3166-1 alpha-2)"}},"location":{"type":"object","properties":{"address":{"type":"string"},"post_code":{"type":"string"},"city":{"type":"string"},"country":{"type":"string"},"region":{"type":"string"}},"required":["country"]},"profiles":{"type":"array","items":{"type":"object","properties":{"network":{"type":"string"},"username":{"type":"string"},"url":{"type":"string","format":"uri"}},"required":["network","username","url"]}},"work":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"position":{"type":"string"},"url":{"type":"string","format":"uri"},"start":{"type":"string","format":"date"},"end":{"type":"string","format":"date"},"summary":{"type":"string"},"highlights":{"type":"array","items":{"type":"string"}}}}},"volunteer":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"position":{"type":"string"},"url":{"type":"string","format":"uri"},"start":{"type":"string","format":"date"},"end":{"type":"string","format":"date"},"summary":{"type":"string"},"highlights":{"type":"array","items":{"type":"string"}}}}},"education":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"type":{"type":"string"},"url":{"type":"string","format":"uri"},"area":{"type":"string"},"certificate":{"type":"string"},"start":{"type":"string","format":"date"},"end":{"type":"string","format":"date"},"score":{"type":"string"},"courses":{"type":"array","items":{"type":"string"}}}}},"awards":{"type":"array","items":{"type":"object","properties":{"title":{"type":"string"},"date":{"type":"string","format":"date"},"by":{"type":"string"},"summary":{"type":"string"}}}},"certificates":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"date":{"type":"string","format":"date"},"issuer":{"type":"string"},"url":{"type":"string","format":"uri"}}}},"publications":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"publisher":{"type":"string"},"release_date":{"type":"string","format":"date"},"url":{"type":"string","format":"uri"},"summary":{"type":"string"}}}},"skills":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"level":{"type":"string"},"keywords":{"type":"array","items":{"type":"string"}}}}},"languages":{"type":"array","items":{"type":"object","properties":{"language":{"type":"string"},"fluency":{"type":"string"},"native":{"type":"boolean"}}}},"interests":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"keywords":{"type":"array","items":{"type":"string"}}}}},"references":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"reference":{"type":"string"}}}},"projects":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string"},"start":{"type":"string","format":"date"},"end":{"type":"string","format":"date"},"description":{"type":"string"},"technologies":{"type":"array","items":{"type":"string"}},"highlights":{"type":"array","items":{"type":"string"}},"url":{"type":"string","format":"uri"}}}},"patents":{"type":"array","items":{"type":"object","properties":{"title":{"type":"string"},"number":{"type":"string"},"date":{"type":"string","format":"date"},"url":{"type":"string","format":"uri"},"summary":{"type":"string"},"keywords":{"type":"array","items":{"type":"string"}}}}},"social":{"type":"object","properties":{"twitter":{"type":"string","format":"uri"},"linkedin":{"type":"string","format":"uri"},"github":{"type":"string","format":"uri"},"facebook":{"type":"string","format":"uri"},"instagram":{"type":"string","format":"uri"},"youtube":{"type":"string","format":"uri"},"pinterest":{"type":"string","format":"uri"},"tiktok":{"type":"string","format":"uri"},"snapchat":{"type":"string","format":"uri"},"twitch":{"type":"string","format":"uri"},"reddit":{"type":"string","format":"uri"},"whatsapp":{"type":"string","format":"uri"},"telegram":{"type":"string","format":"uri"},"slack":{"type":"string","format":"uri"},"discord":{"type":"string","format":"uri"},"medium":{"type":"string","format":"uri"},"tumblr":{"type":"string","format":"uri"},"wordpress":{"type":"string","format":"uri"},"blogger":{"type":"string","format":"uri"},"quora":{"type":"string","format":"uri"},"stack_overflow":{"type":"string","format":"uri"},"behance":{"type":"string","format":"uri"},"dribbble":{"type":"string","format":"uri"},"vimeo":{"type":"string","format":"uri"},"soundcloud":{"type":"string","format":"uri"},"spotify":{"type":"string","format":"uri"},"apple_music":{"type":"string","format":"uri"},"google_play_music":{"type":"string","format":"uri"},"amazon_music":{"type":"string","format":"uri"},"deezer":{"type":"string","format":"uri"},"pandora":{"type":"string","format":"uri"},"last_fm":{"type":"string","format":"uri"},"goodreads":{"type":"string","format":"uri"},"letterboxd":{"type":"string","format":"uri"},"imdb":{"type":"string","format":"uri"},"rottentomatoes":{"type":"string","format":"uri"},"metacritic":{"type":"string","format":"uri"},"yelp":{"type":"string","format":"uri"},"tripadvisor":{"type":"string","format":"uri"},"foursquare":{"type":"string","format":"uri"},"untappd":{"type":"string","format":"uri"}},"additionalProperties":{"type":"string","format":"uri"}},"meta":{"type":"object","properties":{"version":{"type":"string"},"last_updated":{"type":"string","format":"date"}}}},"required":["name"]}

DO NOT include extraneous information or mention the format or position of the content.
Keep it concise but comprehensive, ensuring all relevant details are captured accurately.
"""


async def convert_pdf_to_json(
        pdf_bytes: bytes,
        client: AsyncClient,
) -> ChatCompletion:
    return await client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": pdf_to_url(pdf_bytes),
                            "detail": "auto",
                        },
                    },
                ],
            }
        ],
        model="gpt-4o",
        response_format={"type": "json_object"}
    )


def sanitize_filename(filename):
    return (
        filename
        .replace("/", "_")
        .replace("\\", "_")
        .replace(" ", "_")
        .replace("..", "")
        .replace("~", "")
    )


if __name__ == '__main__':
    from openai import AsyncClient
    from asyncio import run

    key = os.environ.get("OPENAI_API_KEY")


    async def main():
        client = AsyncClient(api_key=key)
        pdf_bytes = open("example.pdf", "rb").read()
        response = await convert_pdf_to_json(
            pdf_bytes=pdf_bytes,
            client=client,
        )
        print(response.json())


    run(main())
