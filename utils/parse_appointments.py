import json
from pathlib import Path

from pydantic import ValidationError

from models.afspraak import Afspraak


def parse_appointments(input_paths: list[Path]) -> list[Afspraak]:
    appointments = []
    for path in input_paths:
        with open(path, "r") as f:
            input_json = json.load(f)
            for afspraak in input_json.get("Items"):
                try:
                    appointments.append(Afspraak.model_validate(afspraak))
                except ValidationError:
                    pass
    return appointments
