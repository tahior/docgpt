FROM python:latest@sha256:ad26bf20080f6b43a7f10020201fb95a678445be9040c111e034d86dc0c80d71

ARG HOST
ARG PORT

ADD --chmod=755 https://astral.sh/uv/install.sh /install.sh

ENV HOST=$HOST
ENV PORT=$PORT

RUN /install.sh && rm /install.sh
EXPOSE $PORT
ADD . /code
WORKDIR /code
RUN /root/.cargo/bin/uv venv && /root/.cargo/bin/uv pip install -p /usr/local/bin/python --no-cache -e . && /root/.cargo/bin/uv pip install -p /usr/local/bin/python --no-cache -r /code/requirements.txt

ENTRYPOINT [".venv/bin/python"]
CMD ["/code/docgpt/__main__.py"]

