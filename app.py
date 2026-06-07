import os
from flask import Flask, render_template, request, redirect, session
from database import get_connection, init_db
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "employee123"
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    return redirect('/register')

@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        full_name = request.form['full_name'].strip()
        employee_id = request.form['employee_id'].strip()
        email = request.form['email'].strip()
        phone = request.form['phone'].strip()
        designation = request.form['designation'].strip()
        department = request.form['department'].strip()
        salary = request.form['salary'].strip()
        date_of_joining = request.form['date_of_joining'].strip()
        experience = request.form['experience'].strip()
        address = request.form['address'].strip()
        password = request.form['password'].strip()

        if not all([full_name, employee_id, email, phone, designation, department, salary, date_of_joining, experience, address, password]):
            error = "All fields are required!"
        elif '@' not in email or '.' not in email:
            error = "Invalid email format!"
        else:
            photo = request.files.get('photo')
            photo_filename = None
            if photo and photo.filename != '':
                if allowed_file(photo.filename):
                    photo_filename = secure_filename(photo.filename)
                    photo.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))
                else:
                    error = "Invalid file type! Only PNG, JPG, JPEG, GIF allowed."

            if not error:
                try:
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "INSERT INTO employees (full_name, employee_id, email, phone, designation, department, salary, date_of_joining, experience, address, password, photo) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                        (full_name, employee_id, email, phone, designation, department, salary, date_of_joining, experience, address, password, photo_filename)
                    )
                    conn.commit()
                    conn.close()
                    return redirect('/login')
                except Exception as e:
                    error = f"Error: {str(e)}"

    return render_template('register.html', error=error)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password'].strip()

        if not email or not password:
            error = "All fields are required!"
        elif '@' not in email:
            error = "Invalid email format!"
        else:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM employees WHERE email=%s AND password=%s", (email, password))
            employee = cursor.fetchone()
            conn.close()

            if employee:
                session['employee_id'] = employee[0]
                session['name'] = employee[1]
                return redirect('/dashboard')
            else:
                error = "Invalid email or password!"

    return render_template('login.html', error=error)

@app.route('/dashboard')
def dashboard():
    if 'employee_id' not in session:
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE id=%s", (session['employee_id'],))
    employee = cursor.fetchone()
    conn.close()
    return render_template('dashboard.html', employee=employee)

@app.route('/edit', methods=['GET', 'POST'])
def edit():
    if 'employee_id' not in session:
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        full_name = request.form['full_name'].strip()
        phone = request.form['phone'].strip()
        designation = request.form['designation'].strip()
        department = request.form['department'].strip()
        salary = request.form['salary'].strip()
        experience = request.form['experience'].strip()
        address = request.form['address'].strip()

        if not all([full_name, phone, designation, department, salary, experience, address]):
            return render_template('edit.html', error="All fields are required!")

        photo = request.files.get('photo')
        if photo and photo.filename != '':
            if allowed_file(photo.filename):
                photo_filename = secure_filename(photo.filename)
                photo.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))
                cursor.execute("""
                    UPDATE employees SET full_name=%s, phone=%s,
                    designation=%s, department=%s, salary=%s,
                    experience=%s, address=%s, photo=%s WHERE id=%s
                """, (full_name, phone, designation, department,
                      salary, experience, address, photo_filename, session['employee_id']))
            else:
                return render_template('edit.html', error="Invalid file type!")
        else:
            cursor.execute("""
                UPDATE employees SET full_name=%s, phone=%s,
                designation=%s, department=%s, salary=%s,
                experience=%s, address=%s WHERE id=%s
            """, (full_name, phone, designation, department,
                  salary, experience, address, session['employee_id']))

        conn.commit()
        conn.close()
        return redirect('/dashboard')

    cursor.execute("SELECT * FROM employees WHERE id=%s", (session['employee_id'],))
    employee = cursor.fetchone()
    conn.close()
    return render_template('edit.html', employee=employee)

@app.route('/delete')
def delete():
    if 'employee_id' not in session:
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE id=%s", (session['employee_id'],))
    conn.commit()
    conn.close()
    session.clear()
    return redirect('/register')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    init_db()
    app.run(debug=True)