from os.path import (
    dirname, realpath

)

from orjson import (
    loads, dumps
)


def read_json(path: str) -> dict:
    with open(path, 'r') as f:
        return loads(f.read())


def write_json(path: str, data: dict) -> None:
    with open(path, 'wb') as f:
        f.write(dumps(data))


def write(path: str, data: str) -> None:
    with open(path, 'w') as f:
        f.write(data)


def write_binary(path: str, data: bytes) -> None:
    with open(path, 'wb') as f:
        f.write(data)


def read(path: str) -> str:
    with open(path, 'r') as f:
        return f.read()


def read_binary(path: str) -> bytes:
    with open(path, 'rb') as f:
        return f.read()


def pwd() -> str:
    return dirname(realpath(__file__))

