"""Challenge 1 · Know the database.

Run:  python -m challenges.challenge1_explore
When you have the answers, write them in answers.json.
"""
from lib.connection import query


def main() -> None:
    # Starting point: which tables exist.
    print(query("select table_name from information_schema.tables where table_schema = 'public'"))

    print(query("select count(*) as n_users from users"))

    print(query("select distinct plan from users order by plan"))

    print(query("select min(ts) as first_event from events"))




if __name__ == "__main__":
    main()
