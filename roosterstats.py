import argparse
import sys
from datetime import datetime
from pathlib import Path

from rich.table import Table

from data.database.roosterdb import RoosterDB
from utils.parse_appointments import parse_appointments

from rich.console import Console

from utils.status_stats import get_sum_of_statuses


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("-f", "--file", help="input file containing rooster data")
    parser.add_argument(
        "-d", "--dir", help="directory containing files of rooster data"
    )
    parser.add_argument(
        "-s",
        "--start-date",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d"),
        metavar="YYYY-MM-DD",
        help="starting date of rooster data statistics",
    )
    parser.add_argument(
        "-e",
        "--end-date",
        type=lambda s: datetime.strptime(s, "%Y-%m-%d"),
        metavar="YYYY-MM-DD",
        help="ending date of rooster data statistics",
    )
    parser.add_argument(
        "-k",
        "--skip",
        type=str,
        help="comma-separated list of appointments (course names) to skip",
    )
    parser.add_argument(
        "-x",
        "--export",
        action="store_true",
        help="export statistics as SVG",
    )
    parser.add_argument(
        "-v",
        "--print-validation-errors",
        action="store_true",
        help="print import data validation errors",
    )
    parser.add_argument(
        "-t",
        "--print-status-totals",
        action="store_true",
        help="print summary of status's in input dataset",
    )
    args = parser.parse_args()

    if (not args.file and not args.dir) or (args.file and args.dir):
        print("Either file or directory is required.")
        parser.print_help()
        sys.exit(0)

    return args


def main(arguments: argparse.Namespace) -> None:
    if arguments.file:
        input_file = Path(arguments.file)
        if not input_file.is_file():
            print("Input file does not exist")
            sys.exit(1)
        input_files = [input_file]
    else:
        input_dir = Path(arguments.dir)
        if not input_dir.is_dir():
            print("Input directory does not exist")
            sys.exit(1)
        input_files = [
            input_file for input_file in input_dir.rglob("*.json", case_sensitive=False)
        ]

    parse_results = parse_appointments(input_files)

    console = Console(record=args.export)
    console.print(f"> {' '.join(sys.argv)}")
    console.print(
        f"{parse_results.tried} datapunten verwerkt. Succesvol: {parse_results.succeeded}, Gefaald: {parse_results.failed}.\n"
    )

    if arguments.print_status_totals:
        totals = get_sum_of_statuses(parse_results.appointments)
        for key, value in totals.items():
            console.print(f"{key}: {value}")

    if arguments.print_validation_errors:
        console.print(parse_results.errors)

    if arguments.skip:
        skip_courses = arguments.skip.split(",")
        console.print(
            f"Lessen met naam/namen[yellow]: {skip_courses}[/yellow] lessen tellen [red]niet als lesuren.\n"
        )
    else:
        skip_courses = []

    db = RoosterDB(arguments.start_date, arguments.end_date)
    db.add_afspraak(parse_results.appointments, skip_courses)

    header_table = Table(
        title="Lesuren Statistieken Amsfort College - Swen",
        show_header=True,
    )
    header_table.add_column("Lesuren Totaal")
    header_table.add_column("Lesuren Gefilterd")
    header_table.add_column("Filter Van")
    header_table.add_column("Filter Tot")
    header_table.add_row(
        str(db.total_appointments_no_filter),
        str(db.total_appointments),
        arguments.start_date.strftime("%Y-%m-%d") if arguments.start_date else "Geen",
        arguments.end_date.strftime("%Y-%m-%d") if arguments.end_date else "Geen",
    )
    console.print(header_table)
    console.print("\n")

    console.print(f"Eerste les in dataset: {db.first_appointment_date} (UTC)")
    console.print(f"Laatste les in dataset: {db.last_appointment_date} (UTC)")
    console.print("\n")

    stats_table = Table()
    stats_table.add_column("", justify="right")
    stats_table.add_column("Gepland", justify="center", width=15, style="white")
    stats_table.add_column("Gegeven", justify="center", width=15, style="yellow")
    stats_table.add_column("Uitval", justify="center", width=15, style="red")

    stats_table.add_row(
        "Lesuren Totaal",
        str(db.lessons_planned),
        str(db.lessons_given),
        str(db.lessons_cancelled),
    )
    stats_table.add_row(
        "Klokuren Totaal",
        str(db.hours_planned),
        str(db.hours_given),
        str(db.hours_cancelled),
    )
    stats_table.add_row(
        "Lesuren Gem. p. dag",
        f"{db.average_lessons_planned_per_day:.2f}",
        f"{db.average_lessons_given_per_day:.2f}",
        f"{db.average_lessons_cancelled_per_day:.2f}",
    )
    stats_table.add_row(
        "Klokuren Gem. p. dag",
        f"{db.average_hours_planned_per_day:.2f}",
        f"{db.average_hours_given_per_day:.2f}",
        f"{db.average_hours_cancelled_per_day:.2f}",
    )

    console.print(stats_table)
    console.print("\n")

    ten_worst_courses_table = Table(title="Top 10 Meest uitgevallen vakken")
    ten_worst_courses_table.add_column("#", justify="right")
    ten_worst_courses_table.add_column("Vak", justify="center")
    ten_worst_courses_table.add_column("Uitval", justify="center")

    for i, course in enumerate(db.top_ten_most_cancelled_courses, start=1):
        ten_worst_courses_table.add_row(
            str(i),
            str(course[0]),
            str(course[1]),
        )
    console.print(ten_worst_courses_table)
    console.print("\n")

    top_worst_days = Table(title="Dagen met minste les")
    top_worst_days.add_column("#", justify="right")
    top_worst_days.add_column("Dag", justify="center")
    top_worst_days.add_column("Lessen", justify="center")

    for i, day in enumerate(db.top_twenty_days_with_least_lessons, start=1):
        top_worst_days.add_row(
            str(i),
            str(day[0]),
            str(day[1]),
        )
    console.print(top_worst_days)
    console.print("\n")
    if arguments.export:
        console.save_svg(f"export/{str(datetime.now())}.svg")


if __name__ == "__main__":
    args = parse_arguments()
    main(args)
