import sqlite3

def dump_db_to_sql():
    conn = sqlite3.connect('db.sqlite3')
    with open('database_dump.sql', 'w', encoding='utf-8') as f:
        for line in conn.iterdump():
            f.write(f'{line}\n')
    conn.close()
    print("Database has been exported to database_dump.sql")

if __name__ == '__main__':
    dump_db_to_sql()
