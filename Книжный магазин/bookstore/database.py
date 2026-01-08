import sqlite3
import os

def get_db_connection():
    conn = sqlite3.connect('data/bookstore.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    # Создаем директорию для базы данных, если ее нет
    os.makedirs('data', exist_ok=True)
    
    conn = get_db_connection()
    
    # Создание таблицы пользователей
    conn.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        email TEXT,
        role TEXT DEFAULT 'user',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Создание таблицы книг
    conn.execute('''
    CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        category TEXT NOT NULL,
        year INTEGER NOT NULL,
        description TEXT,
        price DECIMAL(10, 2) NOT NULL,
        available BOOLEAN DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # Создание таблицы покупок
    conn.execute('''
    CREATE TABLE IF NOT EXISTS purchases (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        book_id INTEGER NOT NULL,
        purchase_date TIMESTAMP NOT NULL,
        type TEXT NOT NULL, -- 'purchase' или 'rental'
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (book_id) REFERENCES books (id)
    )
    ''')
    
    # Создание таблицы аренд
    conn.execute('''
    CREATE TABLE IF NOT EXISTS rentals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        book_id INTEGER NOT NULL,
        rental_date TIMESTAMP NOT NULL,
        return_date DATE NOT NULL,
        status TEXT DEFAULT 'active', -- 'active' или 'returned'
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (book_id) REFERENCES books (id)
    )
    ''')
    
    # Создаем тестовых пользователей, если их нет
    existing_users = conn.execute('SELECT COUNT(*) as count FROM users').fetchone()['count']
    
    if existing_users == 0:
        # Администратор
        conn.execute('INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
                    ('admin', 'admin123', 'admin@bookstore.com', 'admin'))
        
        # Обычный пользователь
        conn.execute('INSERT INTO users (username, password, email, role) VALUES (?, ?, ?, ?)',
                    ('user', 'user123', 'user@bookstore.com', 'user'))
    
    conn.commit()
    conn.close()

def add_sample_books():
    conn = get_db_connection()
    
    # Проверяем, есть ли уже книги в базе
    existing_books = conn.execute('SELECT COUNT(*) as count FROM books').fetchone()['count']
    
    if existing_books == 0:
        sample_books = [
            ('Мастер и Маргарита', 'Михаил Булгаков', 'Классика', 1966, 'Роман о любви и дьяволе', 15.99),
            ('Преступление и наказание', 'Федор Достоевский', 'Классика', 1866, 'Психологический роман', 12.50),
            ('1984', 'Джордж Оруэлл', 'Антиутопия', 1949, 'Роман о тоталитаризме', 10.99),
            ('Убить пересмешника', 'Харпер Ли', 'Роман', 1960, 'Роман о расовой несправедливости', 11.99),
            ('Гордость и предубеждение', 'Джейн Остин', 'Роман', 1813, 'Любовный роман', 9.99),
            ('Война и мир', 'Лев Толстой', 'Классика', 1869, 'Эпопея о войне 1812 года', 19.99),
            ('Маленький принц', 'Антуан де Сент-Экзюпери', 'Детская литература', 1943, 'Философская сказка', 8.50),
            ('Гарри Поттер и философский камень', 'Джоан Роулинг', 'Фэнтези', 1997, 'Первая книга о Гарри Поттере', 14.99),
            ('Властелин колец', 'Дж. Р. Р. Толкин', 'Фэнтези', 1954, 'Эпическое фэнтези', 16.99),
            ('Алхимик', 'Пауло Коэльо', 'Роман', 1988, 'Философский роман', 10.50)
        ]
        
        for book in sample_books:
            conn.execute('''INSERT INTO books (title, author, category, year, description, price) 
                           VALUES (?, ?, ?, ?, ?, ?)''', book)
    
    conn.commit()
    conn.close()