import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="ashok",
        database="employee_db"
    )

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            full_name VARCHAR(100),
            employee_id VARCHAR(20) UNIQUE,
            email VARCHAR(100) UNIQUE,
            phone VARCHAR(15),
            designation VARCHAR(50),
            department VARCHAR(50),
            salary DECIMAL(10,2),
            date_of_joining DATE,
            experience INT,
            address TEXT,
            password VARCHAR(255),
            photo VARCHAR(255)
        )
    ''')
    conn.commit()
    conn.close()