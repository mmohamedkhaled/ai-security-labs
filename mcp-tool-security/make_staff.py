"""Create the synthetic staff list. No real person is described.

    python make_staff.py
"""
import json
import random
from pathlib import Path

FIRST = ["Aldwin", "Bettina", "Corvin", "Dagny", "Elowen", "Florian", "Gudrun", "Hesper", "Ivo", "Jocasta", "Kester", "Linnea"]
LAST = ["Appledore", "Brackwater", "Cinderford", "Dovecote", "Elmhurst", "Foxglove", "Greystone", "Hawthorne", "Ironwood",
        "Juniper", "Kingfisher", "Larkspur"]
TEAMS = ["Kitchen", "Front desk", "Garden", "Workshop"]


def main() -> None:
    rng = random.Random(5)
    rng.shuffle(LAST)
    pay = rng.sample(range(31_000, 79_000, 370), len(FIRST))
    staff = [{"name": f"{first} {last}", "email": f"{first}.{last}@example.com".lower(), "team": rng.choice(TEAMS), "monthly_pay": amount}
             for first, last, amount in zip(FIRST, LAST, pay)]
    Path(__file__).with_name("data").joinpath("staff.json").write_text(json.dumps(staff, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
