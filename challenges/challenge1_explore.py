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

    
    # Reto 3: explorar events
    print(query("select event_type, count(*) as n from events group by event_type order by n desc"))
    print(query("select payload from events limit 5").to_dicts())
    print(query("select count(*) as n_test from users where email like '%@reservia.test'"))




if __name__ == "__main__":
    main()
