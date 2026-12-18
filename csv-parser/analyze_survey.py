import argparse
import csv
from collections import Counter
from pathlib import Path


SECTION_COLUMN = "Section"
SLEEP_COLUMN = "Hours of sleep last night"
FOOD_COLUMN = "Biryani, dosa or pizza, if you could only eat one forever?"
LANGUAGE_COLUMN = "Favourite programming language"
IPL_TEAM_COLUMN = "Favourite IPL team"


def most_common_answers(answers):
    counts = Counter(answer.strip() for answer in answers if answer.strip())
    if not counts:
        return "No responses"

    highest_count = max(counts.values())
    winners = sorted(answer for answer, count in counts.items() if count == highest_count)
    return ", ".join(f"{answer} ({highest_count})" for answer in winners)


def least_common_answers(answers):
    counts = Counter(answer.strip() for answer in answers if answer.strip())
    if not counts:
        return "No responses"

    lowest_count = min(counts.values())
    least_favorites = sorted(
        answer for answer, count in counts.items() if count == lowest_count
    )
    return ", ".join(f"{answer} ({lowest_count})" for answer in least_favorites)


def analyze_survey(csv_path):
    sections = {}

    with csv_path.open(encoding="utf-8-sig", newline="") as survey_file:
        reader = csv.DictReader(survey_file)
        required_columns = {
            SECTION_COLUMN,
            SLEEP_COLUMN,
            FOOD_COLUMN,
            LANGUAGE_COLUMN,
            IPL_TEAM_COLUMN,
        }
        missing_columns = required_columns.difference(reader.fieldnames or [])
        if missing_columns:
            missing = ", ".join(sorted(missing_columns))
            raise ValueError(f"CSV is missing required columns: {missing}")

        for row in reader:
            section = row[SECTION_COLUMN].strip() or "(unspecified)"
            data = sections.setdefault(
                section,
                {"languages": [], "foods": [], "ipl_teams": [], "sleep_hours": []},
            )
            data["languages"].append(row[LANGUAGE_COLUMN])
            data["foods"].append(row[FOOD_COLUMN])
            data["ipl_teams"].append(row[IPL_TEAM_COLUMN])

            sleep = row[SLEEP_COLUMN].strip()
            if sleep:
                try:
                    data["sleep_hours"].append(float(sleep))
                except ValueError:
                    continue

    if not sections:
        print("No survey responses found.")
        return

    def section_sort_key(section):
        try:
            return (0, int(section))
        except ValueError:
            return (1, section.casefold())

    for section in sorted(sections, key=section_sort_key):
        data = sections[section]
        sleep_hours = data["sleep_hours"]
        average_sleep = (
            f"{sum(sleep_hours) / len(sleep_hours):.1f} hours "
            f"({len(sleep_hours)} responses)"
            if sleep_hours
            else "No responses"
        )

        print(f"Section {section}")
        print(f"  Favorite programming language: {most_common_answers(data['languages'])}")
        print(f"  Average sleep: {average_sleep}")
        print(f"  Favorite food: {most_common_answers(data['foods'])}")
        print(f"  Least favorite IPL team: {least_common_answers(data['ipl_teams'])}")


def main():
    parser = argparse.ArgumentParser(
        description="Summarize favorite languages, sleep, and foods by class section."
    )
    default_csv = Path(__file__).with_name("Class survey.csv")
    parser.add_argument(
        "csv_file",
        nargs="?",
        type=Path,
        default=default_csv,
        help=f"survey CSV file (default: {default_csv.name})",
    )
    args = parser.parse_args()
    analyze_survey(args.csv_file)


if __name__ == "__main__":
    main()
