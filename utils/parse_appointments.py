import json
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError

from models.afspraak import Afspraak


@dataclass
class AppointmentParseResult:
    appointments: list[Afspraak]
    tried: int
    succeeded: int
    failed: int
    errors: list[ValidationError]


def parse_appointments(input_paths: list[Path]) -> AppointmentParseResult:
    appointments = []
    errors = []
    tried = succeeded = failed = 0
    for path in input_paths:
        with open(path, "r") as f:
            input_json = json.load(f)
            for afspraak in input_json.get("Items"):
                tried += 1
                try:
                    appointments.append(Afspraak.model_validate(afspraak))
                    succeeded += 1
                except ValidationError as e:
                    failed += 1
                    errors.append(e)
    return AppointmentParseResult(appointments, tried, succeeded, failed, errors)
