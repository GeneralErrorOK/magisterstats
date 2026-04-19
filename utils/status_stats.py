from models.afspraak import Afspraak


def get_sum_of_statuses(appointments: list[Afspraak]) -> dict[str, int]:
    output = {}
    for appointment in appointments:
        if appointment.status.name not in output:
            output[appointment.status.name] = 1
        else:
            output[appointment.status.name] += 1
    return output
