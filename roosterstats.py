import argparse
import sys
from datetime import datetime
from pathlib import Path

from rich.table import Table

from data.database.roosterdb import RoosterDB
from utils.console import console
from utils.parse_appointments import parse_appointments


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

    input_appointments = parse_appointments(input_files)
    db = RoosterDB(arguments.start_date, arguments.end_date)
    db.add_afspraak(input_appointments)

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

    console.print(f"Eerste les in dataset: {db.first_appointment_date}")
    console.print(f"Laatste les in dataset: {db.last_appointment_date}")

    stats_table = Table()
    stats_table.add_column("", justify="right")
    stats_table.add_column("Gepland", justify="center", width=15, style="white")
    stats_table.add_column("Gegeven", justify="center", width=15, style="green")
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
        str(db.average_lessons_planned),
        str(db.average_lessons_given),
        str(db.average_lessons_cancelled),
    )
    stats_table.add_row(
        "Klokuren Gem. p. dag",
        str(db.average_hours_planned),
        str(db.average_hours_given),
        str(db.average_hours_cancelled),
    )

    console.print(stats_table)


if __name__ == "__main__":
    args = parse_arguments()
    main(args)
