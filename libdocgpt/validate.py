from functools import partial

from jsonschema import validate as json_validate

from libdocgpt.io_utils import (pwd, read_json)

job_schema = read_json(f"{pwd()}/job-schema.json")
validate_job = partial(json_validate, schema=job_schema)
validate_job.__doc__ = """
Validate a potential JSON-based job posting against the job JSON schema.
"""

cv_schema = read_json(f"{pwd()}/cv-schema.json")
validate_cv = partial(json_validate, schema=cv_schema)
validate_cv.__doc__ = """
Validate a potential JSON-based cv against the job JSON schema.
"""
