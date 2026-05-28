from expense_tracker_application import ExpenseTrackerApplication
from expense_tracker_service import ExpenseTrackerService

expense_tracker_service = ExpenseTrackerService()

app = ExpenseTrackerApplication(expense_tracker_service)

app.run()
