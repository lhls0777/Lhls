import argparse,sqlite3,datetime
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--db',default=str(Path.home()/'.jurisdesk.sqlite'));s=p.add_subparsers(dest='cmd',required=True);a=s.add_parser('add');a.add_argument('date');a.add_argument('title');s.add_parser('list');v=p.parse_args()
    with sqlite3.connect(v.db) as db:
        db.execute('create table if not exists hearings (date text, title text)')
        if v.cmd=='add':db.execute('insert into hearings values (?,?)',(datetime.datetime.fromisoformat(v.date).isoformat(),v.title))
        else:
            for row in db.execute('select * from hearings order by date'):print(*row)

if __name__ == "__main__":
    main()
