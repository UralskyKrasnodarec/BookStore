from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime, timedelta
import sqlite3
from database import init_db, get_db_connection, add_sample_books
from functools import wraps
import json

app = Flask(__name__)
app.secret_key = 'bookstore_secret_key_2024'

# Инициализация базы данных
init_db()
add_sample_books()

# Декораторы для проверки прав доступа
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Доступ запрещен. Требуются права администратора.', 'error')
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# Маршруты
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', 
                           (username, password)).fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Неверное имя пользователя или пароль', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    return render_template('user_dashboard.html')

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    return render_template('admin_dashboard.html')

@app.route('/books')
def books():
    # Получение параметров сортировки
    sort_by = request.args.get('sort_by', 'title')
    category = request.args.get('category', '')
    author = request.args.get('author', '')
    
    conn = get_db_connection()
    
    query = 'SELECT * FROM books WHERE available = 1'
    params = []
    
    if category:
        query += ' AND category = ?'
        params.append(category)
    
    if author:
        query += ' AND author = ?'
        params.append(author)
    
    # Сортировка
    if sort_by == 'author':
        query += ' ORDER BY author'
    elif sort_by == 'year':
        query += ' ORDER BY year DESC'
    elif sort_by == 'price':
        query += ' ORDER BY price'
    else:
        query += ' ORDER BY title'
    
    books = conn.execute(query, params).fetchall()
    
    # Получение уникальных категорий и авторов для фильтров
    categories = conn.execute('SELECT DISTINCT category FROM books WHERE available = 1 ORDER BY category').fetchall()
    authors = conn.execute('SELECT DISTINCT author FROM books WHERE available = 1 ORDER BY author').fetchall()
    
    conn.close()
    
    return render_template('books.html', books=books, categories=categories, 
                          authors=authors, current_sort=sort_by, 
                          current_category=category, current_author=author)

@app.route('/book/<int:book_id>')
def book_detail(book_id):
    conn = get_db_connection()
    book = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    conn.close()
    
    if book is None:
        flash('Книга не найдена', 'error')
        return redirect(url_for('books'))
    
    return render_template('book_detail.html', book=book)

@app.route('/purchase/<int:book_id>', methods=['POST'])
@login_required
def purchase_book(book_id):
    purchase_type = request.form.get('type')  # buy, rent_2weeks, rent_1month, rent_3months
    
    conn = get_db_connection()
    
    # Проверка доступности книги
    book = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    
    if not book or not book['available']:
        flash('Книга недоступна для покупки/аренды', 'error')
        return redirect(url_for('book_detail', book_id=book_id))
    
    user_id = session['user_id']
    purchase_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    if purchase_type == 'buy':
        # Покупка книги
        conn.execute('INSERT INTO purchases (user_id, book_id, purchase_date, type) VALUES (?, ?, ?, ?)',
                    (user_id, book_id, purchase_date, 'purchase'))
        
        # Обновляем доступность книги
        conn.execute('UPDATE books SET available = 0 WHERE id = ?', (book_id,))
        
        flash('Книга успешно куплена!', 'success')
    
    else:
        # Аренда книги
        rental_periods = {
            'rent_2weeks': 14,
            'rent_1month': 30,
            'rent_3months': 90
        }
        
        days = rental_periods.get(purchase_type, 14)
        return_date = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
        
        conn.execute('''INSERT INTO rentals (user_id, book_id, rental_date, return_date, status) 
                       VALUES (?, ?, ?, ?, ?)''',
                    (user_id, book_id, purchase_date, return_date, 'active'))
        
        # Обновляем доступность книги
        conn.execute('UPDATE books SET available = 0 WHERE id = ?', (book_id,))
        
        flash(f'Книга успешно арендована до {return_date}!', 'success')
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('book_detail', book_id=book_id))

# Административные маршруты
@app.route('/admin/books')
@admin_required
def admin_books():
    conn = get_db_connection()
    books = conn.execute('SELECT * FROM books ORDER BY id').fetchall()
    conn.close()
    
    return render_template('admin_books.html', books=books)

@app.route('/admin/book/add', methods=['POST'])
@admin_required
def add_book():
    title = request.form['title']
    author = request.form['author']
    category = request.form['category']
    year = request.form['year']
    description = request.form['description']
    price = request.form['price']
    available = 1 if 'available' in request.form else 0
    
    conn = get_db_connection()
    conn.execute('''INSERT INTO books (title, author, category, year, description, price, available) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (title, author, category, year, description, price, available))
    conn.commit()
    conn.close()
    
    flash('Книга успешно добавлена', 'success')
    return redirect(url_for('admin_books'))

@app.route('/admin/book/edit/<int:book_id>', methods=['POST'])
@admin_required
def edit_book(book_id):
    title = request.form['title']
    author = request.form['author']
    category = request.form['category']
    year = request.form['year']
    description = request.form['description']
    price = request.form['price']
    available = 1 if 'available' in request.form else 0
    
    conn = get_db_connection()
    conn.execute('''UPDATE books SET title = ?, author = ?, category = ?, year = ?, 
                   description = ?, price = ?, available = ? WHERE id = ?''',
                (title, author, category, year, description, price, available, book_id))
    conn.commit()
    conn.close()
    
    flash('Книга успешно обновлена', 'success')
    return redirect(url_for('admin_books'))

@app.route('/admin/book/delete/<int:book_id>')
@admin_required
def delete_book(book_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM books WHERE id = ?', (book_id,))
    conn.commit()
    conn.close()
    
    flash('Книга успешно удалена', 'success')
    return redirect(url_for('admin_books'))

@app.route('/admin/rentals')
@admin_required
def admin_rentals():
    conn = get_db_connection()
    rentals = conn.execute('''SELECT rentals.*, users.username, books.title 
                            FROM rentals 
                            JOIN users ON rentals.user_id = users.id 
                            JOIN books ON rentals.book_id = books.id 
                            WHERE rentals.status = "active" 
                            ORDER BY rentals.return_date''').fetchall()
    conn.close()
    
    return render_template('admin_rentals.html', rentals=rentals)

@app.route('/admin/send_reminders')
@admin_required
def send_reminders():
    # Находим аренды, срок которых истекает через 3 дня
    reminder_date = (datetime.now() + timedelta(days=3)).strftime('%Y-%m-%d')
    
    conn = get_db_connection()
    expiring_rentals = conn.execute('''SELECT rentals.*, users.username, users.email, books.title 
                                      FROM rentals 
                                      JOIN users ON rentals.user_id = users.id 
                                      JOIN books ON rentals.book_id = books.id 
                                      WHERE rentals.status = "active" AND rentals.return_date <= ?''',
                                   (reminder_date,)).fetchall()
    
    # В реальном приложении здесь будет отправка email
    # Для демо просто выводим информацию
    
    conn.close()
    
    flash(f'Найдено {len(expiring_rentals)} аренд, требующих напоминания', 'info')
    return redirect(url_for('admin_dashboard'))

# API для статистики
@app.route('/api/stats')
@admin_required
def get_stats():
    conn = get_db_connection()
    
    total_books = conn.execute('SELECT COUNT(*) as count FROM books').fetchone()['count']
    available_books = conn.execute('SELECT COUNT(*) as count FROM books WHERE available = 1').fetchone()['count']
    total_rentals = conn.execute('SELECT COUNT(*) as count FROM rentals WHERE status = "active"').fetchone()['count']
    
    conn.close()
    
    return jsonify({
        'total_books': total_books,
        'available_books': available_books,
        'active_rentals': total_rentals
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)