import sqlite3
from werkzeug.security import generate_password_hash

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    
    # Таблица пользователей
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE NOT NULL,
                 password TEXT NOT NULL,
                 role TEXT NOT NULL)''')
    
    # Таблица тем
    c.execute('''CREATE TABLE IF NOT EXISTS topics
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                 title TEXT NOT NULL,
                 content TEXT,
                 parent_id INTEGER,
                 FOREIGN KEY (parent_id) REFERENCES topics (id))''')
    
    # Настройки внешнего вида
    c.execute('''CREATE TABLE IF NOT EXISTS appearance
                 (id INTEGER PRIMARY KEY,
                 title TEXT,
                 primary_color TEXT,
                 secondary_color TEXT)''')
    
    # Создаем администратора по умолчанию
    try:
        c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                  ('admin', generate_password_hash('admin'), 'teacher'))
    except sqlite3.IntegrityError:
        pass
    
    # Создаем настройки внешнего вида по умолчанию
    c.execute("INSERT OR IGNORE INTO appearance (id, title, primary_color, secondary_color) VALUES (1, 'Образовательная платформа', '#0d6efd', '#6c757d')")
        
    conn.commit()
    conn.close()

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def get_topic_tree(parent_id=None):
    conn = get_db_connection()
    if parent_id is None:
        c = conn.cursor()
        c.execute("SELECT * FROM topics WHERE parent_id IS NULL")
    else:
        c = conn.cursor()
        c.execute("SELECT * FROM topics WHERE parent_id=?", (parent_id,))
    
    topics = c.fetchall()
    result = []
    for topic in topics:
        topic_dict = dict(topic)
        topic_dict['children'] = get_topic_tree(topic['id'])
        result.append(topic_dict)
    
    conn.close()
    return result