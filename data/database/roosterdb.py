from dataclasses import dataclass
from datetime import datetime, date

from models.afspraak import Afspraak, AfspraakStatus


@dataclass
class Appointment:
    start_datetime: datetime
    lessons: int
    length_minutes: int
    cancelled: bool
    course: str
    teacher: str


class RoosterDB:
    def __init__(
        self, start_date: datetime | None = None, end_date: datetime | None = None
    ):
        self._start_date = start_date
        self._end_date = end_date
        self._raw_db = []

    def add_afspraak(
        self, afspraak: Afspraak | list[Afspraak], skip_coach_and_go: bool = False
    ) -> None:
        if isinstance(afspraak, list):
            for item in afspraak:
                self.add_afspraak(item, skip_coach_and_go)
        else:
            if (
                not afspraak.status == AfspraakStatus.LES_VERVALLEN
                and not afspraak.status == AfspraakStatus.LES_INGEROOSTERD
            ) or (afspraak.lesuur_van is None or afspraak.lesuur_tot_met is None):
                # We are currently only interested in LESSONS with HOURS registered
                return

            length_minutes = (afspraak.einde - afspraak.start).seconds // 60
            lessons = (afspraak.lesuur_tot_met - afspraak.lesuur_van) + 1
            cancelled = afspraak.status == AfspraakStatus.LES_VERVALLEN
            course = (" ".join([course.naam for course in afspraak.vakken])).strip()
            teacher = (
                " ".join([teacher.naam for teacher in afspraak.docenten])
            ).strip()

            appointment = Appointment(
                start_datetime=afspraak.start,
                length_minutes=length_minutes,
                lessons=lessons,
                cancelled=cancelled,
                course=course,
                teacher=teacher,
            )

            if skip_coach_and_go and (
                appointment.course == "GO" or appointment.course == "coach"
            ):
                return
            else:
                self._raw_db.append(appointment)

    @property
    def _db(self) -> list[Appointment]:
        self._raw_db.sort(key=lambda x: x.start_datetime)

        if not self._start_date and not self._end_date:
            return self._raw_db

        start_index = 0
        if self._start_date:
            for index, appointment in enumerate(self._raw_db):
                if appointment.start_datetime.date() >= self._start_date.date():
                    start_index = index
                    break

        end_index = -1
        if self._end_date:
            for index, appointment in enumerate(self._raw_db):
                if appointment.start_datetime.date() > self._end_date.date():
                    end_index = index - 1
                    break

        return self._raw_db[start_index:end_index]

    @property
    def total_appointments(self) -> int:
        return len(self._db)

    @property
    def total_appointments_no_filter(self):
        return len(self._raw_db)

    @property
    def first_appointment_date(self) -> datetime:
        return self._db[0].start_datetime

    @property
    def last_appointment_date(self) -> datetime:
        return self._db[-1].start_datetime

    @property
    def lessons_planned(self) -> int:
        return len(self._db)

    @property
    def lessons_given(self) -> int:
        return len(list(filter(lambda a: not a.cancelled, self._db)))

    @property
    def lessons_cancelled(self) -> int:
        return len(list(filter(lambda a: a.cancelled, self._db)))

    @property
    def hours_planned(self) -> int:
        total_minutes = sum(map(lambda x: x.length_minutes, self._db))
        return total_minutes // 60

    @property
    def hours_given(self) -> int:
        lessons_given = list(filter(lambda a: not a.cancelled, self._db))
        total_minutes = sum(map(lambda x: x.length_minutes, lessons_given))
        return total_minutes // 60

    @property
    def hours_cancelled(self) -> int:
        lessons_cancelled = list(filter(lambda a: a.cancelled, self._db))
        total_minutes = sum(map(lambda x: x.length_minutes, lessons_cancelled))
        return total_minutes // 60

    @property
    def average_lessons_planned_per_day(self) -> float:
        tally = {}
        for appointment in self._db:
            date = appointment.start_datetime.date()
            if date not in tally:
                tally[date] = appointment.lessons
            else:
                tally[date] += appointment.lessons
        return sum(tally.values()) / len(tally)

    @property
    def average_lessons_given_per_day(self) -> float:
        tally = {}
        for appointment in self._db:
            date = appointment.start_datetime.date()
            if date not in tally:
                if not appointment.cancelled:
                    tally[date] = appointment.lessons
                else:
                    tally[date] = 0
            else:
                if not appointment.cancelled:
                    tally[date] += appointment.lessons
        return sum(tally.values()) / len(tally)

    @property
    def average_lessons_cancelled_per_day(self) -> float:
        tally = {}
        for appointment in self._db:
            date = appointment.start_datetime.date()
            if date not in tally:
                if appointment.cancelled:
                    tally[date] = appointment.lessons
                else:
                    tally[date] = 0
            else:
                if appointment.cancelled:
                    tally[date] += appointment.lessons
        return sum(tally.values()) / len(tally)

    @property
    def average_hours_planned_per_day(self) -> float:
        tally = {}
        for appointment in self._db:
            date = appointment.start_datetime.date()
            if date not in tally:
                tally[date] = appointment.length_minutes
            else:
                tally[date] += appointment.length_minutes
        return (sum(tally.values()) / len(tally)) / 60

    @property
    def average_hours_given_per_day(self) -> float:
        tally = {}
        for appointment in self._db:
            date = appointment.start_datetime.date()
            if date not in tally:
                if not appointment.cancelled:
                    tally[date] = appointment.length_minutes
                else:
                    tally[date] = 0
            else:
                if not appointment.cancelled:
                    tally[date] += appointment.length_minutes
        return (sum(tally.values()) / len(tally)) / 60

    @property
    def average_hours_cancelled_per_day(self) -> float:
        tally = {}
        for appointment in self._db:
            date = appointment.start_datetime.date()
            if date not in tally:
                if appointment.cancelled:
                    tally[date] = appointment.length_minutes
                else:
                    tally[date] = 0
            else:
                if appointment.cancelled:
                    tally[date] += appointment.length_minutes
        return (sum(tally.values()) / len(tally)) / 60

    @property
    def top_ten_most_cancelled_courses(self) -> list[tuple[str, int]]:
        tally = {}
        for appointment in self._db:
            if appointment.cancelled:
                if appointment.course not in tally:
                    tally[appointment.course] = 1
                else:
                    tally[appointment.course] += 1
        tally = sorted(tally.items(), key=lambda x: x[1], reverse=True)[:10]
        return tally

    @property
    def top_ten_days_with_least_lessons(self) -> list[tuple[date, int]]:
        tally = {}
        for appointment in self._db:
            date = appointment.start_datetime.date()
            if date not in tally:
                if not appointment.cancelled:
                    tally[date] = appointment.lessons
                else:
                    tally[date] = 0
            else:
                if not appointment.cancelled:
                    tally[date] += appointment.lessons
        tally = sorted(tally.items(), key=lambda x: x[1], reverse=False)[:10]
        return tally
