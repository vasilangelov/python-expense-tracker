from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from expense_tracker_service import ExpenseTrackerService
import settings

class ExpenseTrackerApplication:
    _PADDING_X = 8
    _PADDING_Y = 4

    _amount_var: tk.StringVar
    _date_var: tk.StringVar
    _category_var: tk.StringVar
    _note_var: tk.StringVar

    _expenses_treeview: ttk.Treeview
    _upsert_button: ttk.Button
    _delete_button: ttk.Button

    def __init__(self, expense_tracker_service: ExpenseTrackerService):
        self.expense_tracker_service = expense_tracker_service

    def run(self):
        self.expense_tracker_service.on_before_init()

        self._render_application()

    def _handle_upsert_expense(self):
        selected_item = self._expenses_treeview.selection()

        if not selected_item:
            try:
                self.expense_tracker_service.add_expense(
                    amount=self._amount_var.get(),
                    date=self._date_var.get(),
                    category=self._category_var.get(),
                    note=self._note_var.get()
                )

                self._handle_clear_form()

                self._update_expenses_list()

                self._update_statistics()
            except ValueError as e:
                messagebox.showerror(title="Validation Error", message=str(e))
        else:
            expense_id = int(selected_item[0])

            try:
                self.expense_tracker_service.update_expense(
                    expense_id=expense_id,
                    amount=self._amount_var.get(),
                    date=self._date_var.get(),
                    category=self._category_var.get(),
                    note=self._note_var.get()
                )

                self._handle_clear_form()

                self._update_expenses_list()

                self._update_statistics()
            except ValueError as e:
                messagebox.showerror(title="Validation Error", message=str(e))

    def _handle_clear_form(self):
        self._amount_var.set("")
        self._date_var.set(datetime.now().strftime("%d-%m-%Y"))
        self._category_var.set("")
        self._note_var.set("")

        self._expenses_treeview.selection_remove(self._expenses_treeview.selection())

    def _handle_delete_expense(self):
        selected_item = self._expenses_treeview.selection()

        if not selected_item:
            messagebox.showerror(title="Error", message="No expense selected.")
            return

        expense_id = int(selected_item[0])

        self.expense_tracker_service.delete_expense(expense_id)

        self._update_expenses_list()
        self._update_statistics()

        self._handle_clear_form()

    def _handle_selection_change(self, event):
        expense_selection = self._expenses_treeview.selection()

        if not expense_selection:
            self._upsert_button.config(text="Add Expense")
            self._delete_button.config(state="disabled")
            return

        self._delete_button.config(state="normal")
        self._upsert_button.config(text="Update Expense")

        expense_values = self._expenses_treeview.item(expense_selection[0], "values")

        self._amount_var.set(expense_values[0])
        self._date_var.set(expense_values[1])
        self._category_var.set(expense_values[2])
        self._note_var.set(expense_values[3])

    def _render_application(self):
        window = tk.Tk()
        window.title("Expense Tracker")

        self._render_form(window)
        self._render_expenses_list(window)
        self._render_statistics(window)

        window.mainloop()

    def _render_form(self, parent: ttk.Frame):
        form_container = ttk.Frame(parent)
        form_container.pack(fill="x", anchor="n")

        form_container.columnconfigure(0, weight=1)
        form_container.columnconfigure(1, weight=1)

        self._amount_var = tk.StringVar()
        self._render_input_form_control(form_container, "Amount", variable=self._amount_var, row=0, col=0) # TODO: Perhaps make it spinbox.
        self._date_var = tk.StringVar()
        self._date_var.set(datetime.now().strftime("%d-%m-%Y"))
        self._render_input_form_control(form_container, "Date", variable=self._date_var, row=0, col=1)
        self._category_var = tk.StringVar()
        self._render_select_form_control(form_container, "Category", options=settings.CATEGORIES, variable=self._category_var, row=1, col=0)
        self._note_var = tk.StringVar()
        self._render_input_form_control(form_container, "Note", variable=self._note_var, row=1, col=1)

        self._upsert_button = ttk.Button(form_container, text="Add Expense", command=self._handle_upsert_expense)
        self._upsert_button.grid(row=2, column=0, sticky="ew", padx=self._PADDING_X, pady=2 * self._PADDING_Y)

        ttk.Button(form_container, text="Clear", command=self._handle_clear_form).grid(row=2, column=1, sticky="ew", padx=self._PADDING_X, pady=2 * self._PADDING_Y)

    def _render_input_form_control(self, parent: ttk.Frame, label: str, variable: tk.Variable = None, row = 0, col = 0):
        control = ttk.Frame(parent)
        control.grid(row=row, column=col, sticky="ew", padx=self._PADDING_X, pady=self._PADDING_Y)

        ttk.Label(control, text=label).pack(anchor="w")
        ttk.Entry(control, textvariable=variable).pack(fill="x")

    def _render_select_form_control(self, parent: ttk.Frame, label: str, options: list[str], variable: tk.Variable = None, row = 0, col = 0):
        control = ttk.Frame(parent)
        control.grid(row=row, column=col, sticky="ew", padx=self._PADDING_X, pady=self._PADDING_Y)

        ttk.Label(control, text=label).pack(anchor="w")
        ttk.Combobox(control, state="readonly", values=options, textvariable=variable).pack(fill="x")

    def _render_expenses_list(self, parent: ttk.Frame):
        columns = ("amount", "date", "category", "note")
        expenses = self.expense_tracker_service.get_expenses()

        self._expenses_treeview = ttk.Treeview(parent, columns=columns, show="headings")
        self._expenses_treeview.pack(fill="both", expand=True, padx=self._PADDING_X, pady=self._PADDING_Y)
        self._expenses_treeview.bind("<<TreeviewSelect>>", self._handle_selection_change)

        for column in columns:
            self._expenses_treeview.heading(column, text=column.capitalize())
        for expense in expenses:
            expense_values = (f"{expense[1]:.2f}", expense[2], expense[3], expense[4])
            self._expenses_treeview.insert("", "end", iid=expense[0], values=expense_values)

        self._delete_button = ttk.Button(parent, text="Delete Selected", state="disabled", command=self._handle_delete_expense)
        self._delete_button.pack(fill="x", padx=self._PADDING_X, pady=self._PADDING_Y)

    def _update_expenses_list(self):
        for item in self._expenses_treeview.get_children():
            self._expenses_treeview.delete(item)

        expenses = self.expense_tracker_service.get_expenses()

        for expense in expenses:
            expense_values = (f"{expense[1]:.2f}", expense[2], expense[3], expense[4])
            self._expenses_treeview.insert("", "end", iid=expense[0], values=expense_values)

    def _render_statistics(self, parent: ttk.Frame):
        self._statistics_container = ttk.Frame(parent)
        self._statistics_container.pack(fill="x")

        self._statistics_container.columnconfigure(0, weight=1)
        self._statistics_container.columnconfigure(1, weight=1)
        
        self._render_statistics_children(self._statistics_container)

    def _update_statistics(self):
        for child in self._statistics_container.winfo_children():
            child.destroy()

        self._render_statistics_children(self._statistics_container)

    def _render_statistics_children(self, parent: ttk.Frame):
        this_month_container = ttk.Frame(parent)
        this_month_container.grid(row=0, column=0, sticky="ew")
        this_month_container.columnconfigure(0, weight=1)

        monthly_expenses, total_monthly_expenses = self.expense_tracker_service.get_monthly_expenses()

        ttk.Label(this_month_container, text="This Month", anchor="center", font=("TkDefaultFont", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="ew", padx=self._PADDING_X, pady=self._PADDING_Y)

        for index, category in enumerate(settings.CATEGORIES):
            value = monthly_expenses.get(category, 0)

            ttk.Label(this_month_container, text=category, font=("TkDefaultFont", 10)).grid(row=index + 1, column=0, sticky="w", padx=self._PADDING_X, pady=self._PADDING_Y)
            ttk.Label(this_month_container, text=f"{value:.2f}", font=("TkDefaultFont", 10)).grid(row=index + 1, column=1, sticky="e", padx=self._PADDING_X, pady=self._PADDING_Y)
        
        ttk.Label(this_month_container, text="Total", font=("TkDefaultFont", 10, "bold")).grid(row=len(settings.CATEGORIES) + 1, column=0, sticky="w", padx=self._PADDING_X, pady=self._PADDING_Y)
        ttk.Label(this_month_container, text=f"{total_monthly_expenses:.2f}", font=("TkDefaultFont", 10, "bold")).grid(row=len(settings.CATEGORIES) + 1, column=1, sticky="e", padx=self._PADDING_X, pady=self._PADDING_Y)

        all_time_container = ttk.Frame(parent)
        all_time_container.grid(row=0, column=1, sticky="ew")
        all_time_container.columnconfigure(0, weight=1)

        all_time_expenses, total_all_time_expenses = self.expense_tracker_service.get_all_time_expenses()

        ttk.Label(all_time_container, text="All Time", anchor="center", font=("TkDefaultFont", 12, "bold")).grid(row=0, column=0, columnspan=2, sticky="ew", padx=self._PADDING_X, pady=self._PADDING_Y)

        for index, category in enumerate(settings.CATEGORIES):
            value = all_time_expenses.get(category, 0)
            ttk.Label(all_time_container, text=category, font=("TkDefaultFont", 10)).grid(row=index + 1, column=0, sticky="w", padx=self._PADDING_X, pady=self._PADDING_Y)
            ttk.Label(all_time_container, text=f"{value:.2f}", font=("TkDefaultFont", 10)).grid(row=index + 1, column=1, sticky="e", padx=self._PADDING_X, pady=self._PADDING_Y)

        ttk.Label(all_time_container, text="Total", font=("TkDefaultFont", 10, "bold")).grid(row=len(settings.CATEGORIES) + 1, column=0, sticky="w", padx=self._PADDING_X, pady=self._PADDING_Y)
        ttk.Label(all_time_container, text=f"{total_all_time_expenses:.2f}", font=("TkDefaultFont", 10, "bold")).grid(row=len(settings.CATEGORIES) + 1, column=1, sticky="e", padx=self._PADDING_X, pady=self._PADDING_Y)
        