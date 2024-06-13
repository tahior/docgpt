from functools import partial

from jsonschema import validate as json_validate

from libdocgpt.io_utils import (pwd, read_json)

schema = read_json(f"{pwd()}/schema.json")

validate_cv = partial(json_validate, schema=schema)
validate_cv.__doc__ = """
Validate a potential json based cv against the jsoncv schema.
"""