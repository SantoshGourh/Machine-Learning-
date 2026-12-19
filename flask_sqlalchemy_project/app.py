
from flask import Flask, request, jsonify
import sqlite3

from database import get_db_connection, get_cursor, init_db

app = Flask(__name__)


@app.route('/employees', methods=['POST'])
def insert_data():

    # 1. Validate JSON content type
    if not request.is_json:
        return jsonify({
            "message": "Request must contain JSON data"
        }), 400

    data = request.get_json()

    # 2. Validate JSON data
    if not isinstance(data, dict):
        return jsonify({
            "message": "Invalid JSON data"
        }), 400

    # 3. Validate required fields
    required_fields = ['name', 'email', 'department', 'salary']

    if not all(field in data for field in required_fields):
        return jsonify({
            "message": "All fields are required"
        }), 400

    name = data['name']
    email = data['email']
    department = data['department']
    salary = data['salary']

    # 4. Validate empty strings
    if not all(isinstance(value, str) and value.strip()
               for value in [name, email, department]):
        return jsonify({
            "message": "Name, email and department cannot be empty"
        }), 400

    # 5. Validate salary
    try:
        if isinstance(salary, bool):
            raise ValueError

        salary = float(salary)

        if salary < 0:
            raise ValueError

    except (ValueError, TypeError):
        return jsonify({
            "message": "Salary must be a valid non-negative number"
        }), 400

    # 6. Database operation
    connection = get_db_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute('''
            INSERT INTO employees(name, email, department, salary)
            VALUES (?, ?, ?, ?)
        ''', (name.strip(), email.strip(), department.strip(), salary))

        employee_id = cursor.lastrowid

        connection.commit()

        return jsonify({
            "message": "Employee created successfully",
            "employee_id": employee_id
        }), 201

    except sqlite3.IntegrityError:
        connection.rollback()

        return jsonify({
            "message": "Email already exists"
        }), 409

    finally:
        connection.close()

@app.route('/employees',methods=['GET'])
def get_employees_data():
    connection = get_db_connection()
    try:
        cursor = get_cursor(connection)
        cursor.execute('''
                           SELECT * FROM employees
                           ''')
        rows = cursor.fetchall()
        employees = [dict(row) for row in rows]
        return jsonify(employees),200
    except sqlite3.Error as e:        
        return jsonify({
            "message":"Error occured"
        }),500
    finally :
        connection.close()    
@app.route('/employees/<int:employee_id>',methods=['GET'])
def get_employee_by_id(employee_id):
    connection = get_db_connection()
    try:
        cursor = get_cursor(connection)
        cursor.execute('''
                           SELECT * FROM employees WHERE id = ? 
                           ''',(employee_id,))
        row = cursor.fetchone()
        if row is None:
            return jsonify({
                "message" : "Data not found"
            }),404
            
        return jsonify(dict(row)),200
    except sqlite3.Error as e:
        print("Database error:", repr(e))
        return jsonify({
            "message": "Database error occurred"
        }), 500

    except Exception as e:
        print("Unexpected error:", e)

        return jsonify({
            "message": "Internal server error"
        }), 500
    finally :
        connection.close()     
@app.route('/employees/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):
        # 1. Validate JSON content type
    if not request.is_json:
        return jsonify({
            "message": "Request must contain JSON data"
        }), 400

    data = request.get_json()

    # 2. Validate JSON data
    if not isinstance(data, dict):
        return jsonify({
            "message": "Invalid JSON data"
        }), 400

    # 3. Validate required fields
    required_fields = ['name', 'email', 'department', 'salary']

    if not all(field in data for field in required_fields):
        return jsonify({
            "message": "All fields are required"
        }), 400

    name = data['name']
    email = data['email']
    department = data['department']
    salary = data['salary']

    # 4. Validate empty strings
    if not all(isinstance(value, str) and value.strip()
               for value in [name, email, department]):
        return jsonify({
            "message": "Name, email and department cannot be empty"
        }), 400

    # 5. Validate salary
    try:
        if isinstance(salary, bool):
            raise ValueError

        salary = float(salary)

        if salary < 0:
            raise ValueError

    except (ValueError, TypeError):
        return jsonify({
            "message": "Salary must be a valid non-negative number"
        }), 400

    # 6. Database operation
    connection = get_db_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute('''
                       UPDATE employees 
                       SET name=? , email=?,department=?,salary=? WHERE id = ? ''',
                       (name.strip(), email.strip(), department.strip(), salary, employee_id))

        

        if cursor.rowcount == 0:
            connection.rollback()
            return jsonify({
                "message": "Rows not updated , Possibly user with id is not present",
            }), 404
        
        connection.commit()
             
        return jsonify({
            "message": "Employee updated successfully",
            "employee_id": employee_id
        }), 200

    except sqlite3.IntegrityError:
        connection.rollback()

        return jsonify({
            "message": "Email already exists"
        }), 409

    finally:
        connection.close()
@app.route('/employees/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    connection = get_db_connection()
    try:
        cursor = get_cursor(connection)
        cursor.execute('''
                           DELETE FROM employees WHERE id = ? 
                           ''',(employee_id,))
        
        if cursor.rowcount == 0:
            connection.rollback()
            return jsonify({
                "message": "Rows not updated , Possibly user with id is not present",
            }), 404
        connection.commit()    
        return jsonify({
            "message": "Employee deleted successfully",
            "employee_id": employee_id
        }),         200
    except sqlite3.Error as e:
        print("Database error:", repr(e))
        return jsonify({
            "message": "Database error occurred"
        }), 500

    except Exception as e:
        print("Unexpected error:", e)

        return jsonify({
            "message": "Internal server error"
        }), 500
    finally :
        connection.close()  
    
if __name__ == '__main__':
    init_db()
    app.run(debug=True)
