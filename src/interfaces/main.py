# API entry point

from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/employees/<int:employee_id>')
def get_employee(employee_id):
    # Placeholder for fetching employee data
    return jsonify({"employee_id": employee_id, "name": "John Doe"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
