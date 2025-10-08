from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from database import init_db, get_db_connection, get_topic_tree
from werkzeug.security import generate_password_hash, check_password_hash
import os
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
init_db()

# ... остальной код app.py ...

# ... остальной код app.py ...
# ... остальной код app.py ...

@app.context_processor
def inject_topics():
    # Передаем дерево тем только для не-админских страниц
    if not request.path.startswith('/admin'):
        conn = get_db_connection()
        topics = get_topic_tree()
        conn.close()
        return dict(topics=topics)
    return dict(topics=[])

# ... остальной код app.py ...

# ... остальной код app.py ...

# Главная страница
@app.route('/')
def index():
    conn = get_db_connection()
    topics = get_topic_tree()
    
    # Получаем настройки внешнего вида
    c = conn.cursor()
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    conn.close()
    
    return render_template('index.html', topics=topics, appearance=appearance)

# Просмотр темы
@app.route('/topic/<int:topic_id>')
def topic(topic_id):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM topics WHERE id=?", (topic_id,))
    topic = c.fetchone()
    
    # Получаем настройки внешнего вида
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    conn.close()
    
    if topic is None:
        flash('Тема не найдена')
        return redirect(url_for('index'))
    
    return render_template('topic.html', topic=topic, appearance=appearance)

# Авторизация
@app.route('/login', methods=['GET', 'POST'])
def login():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    conn.close()
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=?", (username,))
        user = c.fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('Вы успешно вошли в систему')
            return redirect(url_for('index'))
        else:
            flash('Неверные учетные данные')
    
    return render_template('login.html', appearance=appearance)

# Выход
@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы')
    return redirect(url_for('index'))

# Админ-панель
@app.route('/admin')
def admin():
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    conn.close()
    
    return render_template('admin/base.html', appearance=appearance)

# Управление темами
@app.route('/admin/topics')
def admin_topics():
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    topics = get_topic_tree()
    
    c = conn.cursor()
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    conn.close()
    
    return render_template('admin/topics.html', topics=topics, appearance=appearance)

# Редактирование темы
@app.route('/admin/topic/<int:topic_id>', methods=['GET', 'POST'])
def admin_topic_edit(topic_id):
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        content = request.form['content']
        c = conn.cursor()
        c.execute("UPDATE topics SET content=? WHERE id=?", (content, topic_id))
        conn.commit()
        flash('Тема успешно обновлена')
    
    c = conn.cursor()
    c.execute("SELECT * FROM topics WHERE id=?", (topic_id,))
    topic = c.fetchone()
    
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    conn.close()
    
    if topic is None:
        flash('Тема не найдена')
        return redirect(url_for('admin_topics'))
    
    return render_template('admin/topic_editor.html', topic=topic, appearance=appearance)

# Загрузка файла в редактор
@app.route('/admin/topic/<int:topic_id>/upload', methods=['POST'])
def admin_topic_upload(topic_id):
    if 'user_id' not in session or session['role'] != 'teacher':
        return jsonify({'error': 'Доступ запрещен'}), 403
    
    if 'file' not in request.files:
        return jsonify({'error': 'Файл не найден'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Файл не выбран'}), 400
    
    if file and file.filename.endswith('.html'):
        content = file.read().decode('utf-8')
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("UPDATE topics SET content=? WHERE id=?", (content, topic_id))
        conn.commit()
        conn.close()
        
        return jsonify({'content': content})
    
    return jsonify({'error': 'Неверный формат файла'}), 400

# Создание темы
@app.route('/admin/topic/create', methods=['POST'])
def admin_topic_create():
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    title = request.form['title']
    parent_id = request.form.get('parent_id', None)
    
    if parent_id == '':
        parent_id = None
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("INSERT INTO topics (title, content, parent_id) VALUES (?, ?, ?)",
              (title, '', parent_id))
    conn.commit()
    conn.close()
    
    flash('Тема успешно создана')
    return redirect(url_for('admin_topics'))

# Удаление темы
@app.route('/admin/topic/<int:topic_id>/delete')
def admin_topic_delete(topic_id):
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM topics WHERE id=?", (topic_id,))
    conn.commit()
    conn.close()
    
    flash('Тема успешно удалена')
    return redirect(url_for('admin_topics'))

# Управление аккаунтами
@app.route('/admin/accounts')
def admin_accounts():
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users")
    users = c.fetchall()
    
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    conn.close()
    
    return render_template('admin/accounts.html', users=users, appearance=appearance)

# Создание аккаунта
@app.route('/admin/account/create', methods=['GET', 'POST'])
def admin_account_create():
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        
        hashed_password = generate_password_hash(password)
        
        try:
            c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                      (username, hashed_password, role))
            conn.commit()
            flash('Аккаунт успешно создан')
            conn.close()
            return redirect(url_for('admin_accounts'))
        except sqlite3.IntegrityError:
            flash('Пользователь с таким именем уже существует')
    
    conn.close()
    return render_template('admin/account_edit.html', user=None, appearance=appearance)

# Редактирование аккаунта
@app.route('/admin/account/<int:user_id>/edit', methods=['GET', 'POST'])
def admin_account_edit(user_id):
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id=?", (user_id,))
    user = c.fetchone()
    
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        
        if password:
            hashed_password = generate_password_hash(password)
            c.execute("UPDATE users SET username=?, password=?, role=? WHERE id=?",
                      (username, hashed_password, role, user_id))
        else:
            c.execute("UPDATE users SET username=?, role=? WHERE id=?",
                      (username, role, user_id))
        
        conn.commit()
        flash('Аккаунт успешно обновлен')
        conn.close()
        return redirect(url_for('admin_accounts'))
    
    conn.close()
    return render_template('admin/account_edit.html', user=user, appearance=appearance)

# Удаление аккаунта
@app.route('/admin/account/<int:user_id>/delete')
def admin_account_delete(user_id):
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    if user_id == session['user_id']:
        flash('Вы не можете удалить свой собственный аккаунт')
        return redirect(url_for('admin_accounts'))
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("DELETE FROM users WHERE id=?", (user_id,))
    conn.commit()
    conn.close()
    
    flash('Аккаунт успешно удален')
    return redirect(url_for('admin_accounts'))

# Управление внешним видом
@app.route('/admin/appearance', methods=['GET', 'POST'])
def admin_appearance():
    if 'user_id' not in session or session['role'] != 'teacher':
        flash('Доступ запрещен')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM appearance WHERE id=1")
    appearance = c.fetchone()
    
    if request.method == 'POST':
        title = request.form['title']
        primary_color = request.form['primary_color']
        secondary_color = request.form['secondary_color']
        
        c.execute("UPDATE appearance SET title=?, primary_color=?, secondary_color=? WHERE id=1",
                  (title, primary_color, secondary_color))
        conn.commit()
        flash('Настройки внешнего вида успешно обновлены')
    
    conn.close()
    return render_template('admin/appearance.html', appearance=appearance)

if __name__ == '__main__':
    app.run(debug=True)