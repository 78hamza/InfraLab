import sqlite3


connect = sqlite3.connect("burnning.db", autocommit=False)

cursor = connect.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS Users (id INT PRIMARY KEY, name VARCHAR(50), email VARCHAR(50));")

cursor.execute("""
INSERT OR IGNORE INTO Users (id, name, email)
    VALUES
        (1, 'hamza', 'hamza@gmail.com'),
        (2, 'hassan', 'hassan@gmail.com');
"""
)

cursor.execute("""
DELETE FROM Users
WHERE id IS NULL;
    """)

connect.commit()

cursor.execute("INSERT INTO Users (id, name, email) VALUES (3, 'ahmed', 'ahmed@gmail.com');")
cursor.execute("INSERT INTO Users (id, name, email) VALUES (4, 'farah', 'farah@gmail.com');")

db = cursor.execute('SELECT * FROM Users;').fetchall()


if __name__ == "__main__":
    print(db)
