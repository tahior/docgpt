from bs4 import BeautifulSoup


async def url_to_html(url: str) -> str:
    """
    Fetch the HTML content of a URL.

    Args:
        url (str): The URL to fetch.

    Returns:
        str: The HTML content as a string.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.text


async def url_to_prerendered_html(prerender_base_url: str, url: str) -> str:
    """
    Fetch the pre-rendered HTML content of a URL.

    Args:
        prerender_base_url (str): The base url of the prerender server.
        url (str): The URL to fetch.

    Returns:
        str: The prerendered HTML content as a string.
    """
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{prerender_base_url}/render?url={url}")
        response.raise_for_status()
        return response.text


def html_to_text(html_content: str) -> str:
    """
    Convert HTML content to plain text.

    Args:
        html_content (str): The HTML content as a string.

    Returns:
        str: The extracted plain text.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    # Remove script and style elements
    for script_or_style in soup(["script", "style"]):
        script_or_style.decompose()
    text = soup.get_text(separator="\n")
    # Collapse multiple newlines into a single newline
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = "\n".join(chunk for chunk in chunks if chunk)
    return text
