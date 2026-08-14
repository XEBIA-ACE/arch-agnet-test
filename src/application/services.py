# Application services implementation

class EmployeeService:
    def __init__(self, repository):
        self.repository = repository

    def get_employee(self, employee_id):
        # Example service logic
        return self.repository.find_by_id(employee_id)
