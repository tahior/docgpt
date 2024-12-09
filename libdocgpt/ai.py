import os

from openai import AsyncClient
from openai.types.chat import ChatCompletion

from libdocgpt.html import html_to_text
from libdocgpt.io_utils import pwd
from libdocgpt.pdf import pdf_to_url

CV_SYSTEM_PROMPT = """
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

JOB_SYSTEM_PROMPT = """
You will be provided with the content of a document or job posting, which may be in PDF or HTML format.
Your goal is to extract and transform this content into a structured JSON format suitable for a job description.

Identify and extract key sections commonly found in job descriptions, such as:
- Job Title
- Company Details (Name, Location, Culture, Website)
- Description
- Requirements (Skills, Qualifications, Experience)
- Salary Information
- Employment Type
- Location
- Benefits
- Application Instructions
- Meta Information (Posted Date, Expiry Date, Tags)

If the content is in HTML format, ensure to parse and extract the textual information accurately, ignoring HTML tags and scripts.

Ensure the JSON output is well-structured and is valid under this JSON schema:

{"$schema":"http://json-schema.org/draft-07/schema#","title":"Job","type":"object","properties":{"title":{"type":"string","description":"Title of the job"},"company":{"type":"object","properties":{"name":{"type":"string","description":"Name of the company"},"url":{"type":"string","format":"uri","description":"Website of the company"},"location":{"type":"string","description":"Location of the company headquarters"},"culture":{"type":"string","description":"A brief overview of company culture and values"}},"required":["name"]},"category":{"type":"string","description":"Category or industry of the job (e.g., IT, Healthcare)"},"description":{"type":"string","description":"Detailed description of the job, including responsibilities and expectations"},"requirements":{"type":"object","properties":{"skills":{"type":"array","items":{"type":"object","properties":{"name":{"type":"string","description":"Name of the skill"},"level":{"type":"string","description":"Proficiency level required (e.g., beginner, intermediate, expert)"}},"required":["name"]}},"soft_skills":{"type":"array","items":{"type":"string","description":"List of required soft skills (e.g., communication, teamwork)"}},"qualifications":{"type":"array","items":{"type":"string","description":"List of academic or professional qualifications required"}},"experience":{"type":"object","properties":{"years":{"type":"integer","description":"Minimum years of experience required"},"type":{"type":"string","description":"Type of experience (e.g., industry or role-specific)"}},"required":["years"]},"technologies":{"type":"array","items":{"type":"string","description":"List of specific tools or technologies required"}},"languages":{"type":"array","items":{"type":"object","properties":{"language":{"type":"string","description":"Name of the language"},"fluency":{"type":"string","description":"Fluency required (e.g., conversational, professional)"}}}}}},"seniority_level":{"type":"string","description":"Seniority level of the position (e.g., junior, mid-level, senior, executive)"},"employment_type":{"type":"string","enum":["full-time","part-time","contract","internship","freelance","temporary"],"description":"Type of employment for the job"},"salary":{"type":"object","properties":{"range":{"type":"object","properties":{"min":{"type":"number","description":"Minimum salary"},"max":{"type":"number","description":"Maximum salary"},"currency":{"type":"string","description":"Currency of the salary (e.g., USD, EUR)"}},"required":["min","currency"]},"type":{"type":"string","description":"Type of salary (e.g., hourly, monthly, yearly)"}}},"location":{"type":"object","properties":{"address":{"type":"string","description":"Street address"},"city":{"type":"string","description":"City where the job is located"},"region":{"type":"string","description":"State or region"},"country":{"type":"string","description":"Country where the job is located"},"remote":{"type":"boolean","description":"Indicates if the job is remote"}},"required":["city","country"]},"work_schedule":{"type":"string","description":"Details about working hours or shift type (e.g., 9-5, night shifts, flexible)"},"visa_requirements":{"type":"object","properties":{"sponsorship_available":{"type":"boolean","description":"Whether visa sponsorship is available"},"work_permit_required":{"type":"boolean","description":"Whether a work permit is required"}}},"benefits":{"type":"array","items":{"type":"string","description":"List of benefits provided (e.g., health insurance, flexible hours)"}},"application":{"type":"object","properties":{"url":{"type":"string","format":"uri","description":"URL for job applications"},"email":{"type":"string","format":"email","description":"Email address for job applications"},"instructions":{"type":"string","description":"Additional application instructions"},"screening_questions":{"type":"array","items":{"type":"string","description":"Pre-defined screening questions for applicants"}}}},"meta":{"type":"object","properties":{"posted_date":{"type":"string","format":"date","description":"Date when the job was posted"},"expiry_date":{"type":"string","format":"date","description":"Date when the job posting expires"},"tags":{"type":"array","items":{"type":"string","description":"Tags associated with the job for categorization"}}}}},"required":["title","company","description","location","employment_type"]}
"""


async def convert_pdf_to_cv_json(
        pdf_bytes: bytes,
        client: AsyncClient,
) -> ChatCompletion:
    return await client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": CV_SYSTEM_PROMPT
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


async def convert_pdf_to_job_json(
        pdf_bytes: bytes,
        client: AsyncClient,
) -> ChatCompletion:
    return await client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": JOB_SYSTEM_PROMPT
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





async def convert_html_to_job_json(
        html_content: str,
        client: AsyncClient,
) -> ChatCompletion:
    text_content = html_to_text(html_content)
    return await client.chat.completions.create(
        messages=[
            {
                "role": "system",
                "content": JOB_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": text_content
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
        pdf_bytes = open(f"{pwd()}/../assets/example.pdf", "rb").read()
        response = await convert_pdf_to_cv_json(
            pdf_bytes=pdf_bytes,
            client=client,
        )
        print(response.json())


    run(main())
