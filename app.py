import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session

import book_dao
import student_dao
import librarian_dao
import publisher_dao
import issue_dao
from pymongo_connector import collection_user, collection_book

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('user'):
            flash('Please log in to access the system.', 'danger')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# ----------------- Auth Routes -----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        users = list(collection_user.find({'username': username}))
        if users and users[0].get('password') == password:
            user_info = users[0]
            session['user'] = {
                'username': user_info.get('username'),
                'name': user_info.get('name', username),
                'role': user_info.get('role', 'Librarian')
            }
            flash(f"Welcome back, {session['user']['name']}!", 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('students_page'))
        else:
            flash('Invalid username or password. Please try again.', 'danger')
            return render_template('login.html', active_page='login')

    return render_template('login.html', active_page='login')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

# ----------------- Root Redirect -----------------
@app.route('/')
def index():
    if session.get('user'):
        return redirect(url_for('students_page'))
    return redirect(url_for('login'))

# ----------------- Students Routes -----------------
@app.route('/students')
@login_required
def students_page():
    students = student_dao.findAllStudents()
    return render_template('students.html', students=students, active_page='students')

@app.route('/students/add', methods=['POST'])
@login_required
def add_student():
    student_id = request.form.get('student_id', '').strip()
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()

    success, message = student_dao.insertStudent(name, email, phone, student_id if student_id else None)
    if success:
        flash(f'Student "{name}" added successfully with ID {message}!', 'success')
    else:
        flash(f'Error adding student: {message}', 'danger')

    return redirect(url_for('students_page'))

@app.route('/students/edit/<student_id>', methods=['POST'])
@login_required
def edit_student(student_id):
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()

    success, message = student_dao.updateStudent(student_id, name, email, phone)
    if success:
        flash(f'Student {student_id} updated successfully!', 'success')
    else:
        flash(f'Error updating student: {message}', 'danger')

    return redirect(url_for('students_page'))

@app.route('/students/delete/<student_id>', methods=['POST'])
@login_required
def delete_student(student_id):
    success, message = student_dao.deleteStudent(student_id)
    if success:
        flash(f'Student {student_id} deleted successfully.', 'success')
    else:
        flash(f'Error deleting student: {message}', 'danger')

    return redirect(url_for('students_page'))

# ----------------- Books Routes -----------------
@app.route('/books')
@login_required
def books_page():
    books = list(book_dao.findAll())
    publishers = publisher_dao.findAllPublishers()
    return render_template('books.html', books=books, publishers=publishers, active_page='books')

@app.route('/books/add', methods=['POST'])
@login_required
def add_book():
    isbn = request.form.get('isbn', '').strip()
    title = request.form.get('title', '').strip()
    year = request.form.get('year', '').strip()
    published_by = request.form.get('published_by', '').strip()
    price = request.form.get('price', '').strip()
    quantity = request.form.get('quantity', '5').strip()

    if not isbn or not title:
        flash('Error: ISBN and Title are required fields.', 'danger')
        return redirect(url_for('books_page'))

    if collection_book.count_documents({"ISBN": isbn}) > 0:
        flash(f'Error: Book with ISBN {isbn} already exists!', 'danger')
        return redirect(url_for('books_page'))

    success, msg = book_dao.insertBook(isbn, title, year, published_by, None, price if price else "0.00", quantity=quantity)
    if success:
        flash(f'Book "{title}" added successfully!', 'success')
    else:
        flash(f'Error adding book: {msg}', 'danger')
    return redirect(url_for('books_page'))

@app.route('/books/edit/<path:old_isbn>', methods=['POST'])
@login_required
def edit_book(old_isbn):
    isbn = request.form.get('isbn', '').strip()
    title = request.form.get('title', '').strip()
    year = request.form.get('year', '').strip()
    published_by = request.form.get('published_by', '').strip()
    price = request.form.get('price', '').strip()
    quantity = request.form.get('quantity', '').strip()

    success, message = book_dao.updateBook(old_isbn, isbn, title, year, published_by, price, quantity=quantity)
    if success:
        flash(f'Book "{title}" updated successfully!', 'success')
    else:
        flash(f'Error updating book: {message}', 'danger')

    return redirect(url_for('books_page'))

@app.route('/books/delete/<path:isbn>', methods=['POST'])
@login_required
def delete_book(isbn):
    book_dao.deleteBookByISBN(isbn)
    flash(f'Book with ISBN {isbn} deleted successfully.', 'success')
    return redirect(url_for('books_page'))

# ----------------- Issue & Return Book Routes -----------------
@app.route('/issues')
@login_required
def issues_page():
    issues = issue_dao.findAllIssues()
    students = student_dao.findAllStudents()
    books = [b for b in list(book_dao.findAll()) if int(b.get('available_quantity', 1)) > 0]
    return render_template('issues.html', issues=issues, students=students, books=books, active_page='issues')

@app.route('/issues/add', methods=['POST'])
@login_required
def issue_book_route():
    student_id = request.form.get('student_id', '').strip()
    isbn = request.form.get('isbn', '').strip()
    due_date = request.form.get('due_date', '').strip()

    if not student_id or not isbn:
        flash('Error: Student ID and Book ISBN are required to issue a book.', 'danger')
        return redirect(url_for('issues_page'))

    success, message = issue_dao.issueBook(student_id, isbn, due_date if due_date else None)
    if success:
        flash(f'Book issued successfully! Issue ID: {message}', 'success')
    else:
        flash(f'Error issuing book: {message}', 'danger')

    return redirect(url_for('issues_page'))

@app.route('/issues/return/<issue_id>', methods=['POST'])
@login_required
def return_book_route(issue_id):
    success, message = issue_dao.returnBook(issue_id)
    if success:
        flash(f'{message}', 'success')
    else:
        flash(f'Error returning book: {message}', 'danger')

    return redirect(url_for('issues_page'))

# ----------------- Publishers Routes -----------------
@app.route('/publishers')
@login_required
def publishers_page():
    publishers = publisher_dao.findAllPublishers()
    return render_template('publishers.html', publishers=publishers, active_page='publishers')

@app.route('/publishers/add', methods=['POST'])
@login_required
def add_publisher():
    name = request.form.get('name', '').strip()
    phone = request.form.get('phone', '').strip()
    city = request.form.get('city', '').strip()

    success, message = publisher_dao.insertPublisher(name, phone, city)
    if success:
        flash(f'Publisher "{name}" added successfully!', 'success')
    else:
        flash(f'Error adding publisher: {message}', 'danger')

    return redirect(url_for('publishers_page'))

@app.route('/publishers/edit/<path:old_name>', methods=['POST'])
@login_required
def edit_publisher(old_name):
    name = request.form.get('name', '').strip()
    phone = request.form.get('phone', '').strip()
    city = request.form.get('city', '').strip()

    success, message = publisher_dao.updatePublisher(old_name, name, phone, city)
    if success:
        flash(f'Publisher "{name}" updated successfully!', 'success')
    else:
        flash(f'Error updating publisher: {message}', 'danger')

    return redirect(url_for('publishers_page'))

@app.route('/publishers/delete/<path:name>', methods=['POST'])
@login_required
def delete_publisher(name):
    success, message = publisher_dao.deletePublisher(name)
    if success:
        flash(f'Publisher "{name}" deleted successfully.', 'success')
    else:
        flash(f'Error deleting publisher: {message}', 'danger')

    return redirect(url_for('publishers_page'))

# ----------------- Librarians Routes -----------------
@app.route('/librarians')
@login_required
def librarians_page():
    librarians = librarian_dao.findAllLibrarians()
    return render_template('librarians.html', librarians=librarians, active_page='librarians')

@app.route('/librarians/add', methods=['POST'])
@login_required
def add_librarian():
    librarian_id = request.form.get('librarian_id', '').strip()
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()
    shift = request.form.get('shift', '').strip()

    success, message = librarian_dao.insertLibrarian(name, email, phone, shift, librarian_id if librarian_id else None)
    if success:
        flash(f'Librarian "{name}" added successfully with ID {message}!', 'success')
    else:
        flash(f'Error adding librarian: {message}', 'danger')

    return redirect(url_for('librarians_page'))

@app.route('/librarians/edit/<librarian_id>', methods=['POST'])
@login_required
def edit_librarian(librarian_id):
    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()
    phone = request.form.get('phone', '').strip()
    shift = request.form.get('shift', '').strip()

    success, message = librarian_dao.updateLibrarian(librarian_id, name, email, phone, shift)
    if success:
        flash(f'Librarian {librarian_id} updated successfully!', 'success')
    else:
        flash(f'Error updating librarian: {message}', 'danger')

    return redirect(url_for('librarians_page'))

@app.route('/librarians/delete/<librarian_id>', methods=['POST'])
@login_required
def delete_librarian(librarian_id):
    success, message = librarian_dao.deleteLibrarian(librarian_id)
    if success:
        flash(f'Librarian {librarian_id} deleted successfully.', 'success')
    else:
        flash(f'Error deleting librarian: {message}', 'danger')

    return redirect(url_for('librarians_page'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)


