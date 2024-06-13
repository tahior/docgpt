from setuptools import setup, find_packages

setup(
    name="docgpt",
    version="0.1.0",
    description="Handles translating pdfs into json",
    author="ransomware",
    author_email="4thel00z@gmail.com",
    packages=find_packages(),
    install_requires=open("requirements.txt").readlines(),
    entry_points={
        "console_scripts": [
            "docgpt = docgpt.__main__:main",
        ]
    }
)
