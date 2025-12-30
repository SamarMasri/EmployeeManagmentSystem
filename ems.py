import pymysql
from tkinter import messagebox, ttk, END
from customtkinter import *
from PIL import Image
import bcrypt
import os
import sys


def connect_database():
    """Establishes a connection to the MySQL database and creates tables if they don't exist."""
    global mycursor, conn
    try:
        conn = pymysql.connect(host='localhost', user='root', password='12345678')
        mycursor = conn.cursor()
    except Exception as e:
        messagebox.showerror('Error', f'Something went wrong: {e}\nPlease ensure MySQL is running and the credentials are correct.')
        return False

    mycursor.execute('CREATE DATABASE IF NOT EXISTS employee_db')
    mycursor.execute('USE employee_db')

    mycursor.execute('''CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password VARCHAR(100) NOT NULL)''')

    mycursor.execute('''CREATE TABLE IF NOT EXISTS employees (
        Id VARCHAR(20) PRIMARY KEY,
        Name VARCHAR(50),
        Phone VARCHAR(15),
        Role VARCHAR(50),
        Gender VARCHAR(20),
        Salary DECIMAL(10,2))''')

    return True

def insert_employee(id, name, phone, role, gender, salary):
    mycursor.execute('INSERT INTO employees VALUES (%s,%s,%s,%s,%s,%s)', (id, name, phone, role, gender, salary))
    conn.commit()

def employee_id_exists(id):
    mycursor.execute('SELECT COUNT(*) FROM employees WHERE Id=%s', (id,))
    return mycursor.fetchone()[0] > 0

def fetch_employees():
    mycursor.execute('SELECT * FROM employees')
    return mycursor.fetchall()

def update_employee(id, new_name, new_phone, new_role, new_gender, new_salary):
    mycursor.execute('''UPDATE employees SET Name=%s, Phone=%s, Role=%s, Gender=%s, Salary=%s WHERE Id=%s''', 
                    (new_name, new_phone, new_role, new_gender, new_salary, id))
    conn.commit()

def delete_employee(id):
    mycursor.execute('DELETE FROM employees WHERE Id=%s', (id,))
    conn.commit()

def search_employees(option, value):
    sql = f"SELECT * FROM employees WHERE {option} LIKE %s"
    mycursor.execute(sql, (f"%{value}%",))
    return mycursor.fetchall()

def delete_all_employees():
    mycursor.execute('TRUNCATE TABLE employees')
    conn.commit()

def save_user(username, password):
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    try:
        mycursor.execute("INSERT INTO users (username, password) VALUES (%s,%s)", (username, hashed))
        conn.commit()
        return True
    except Exception:
        return False

def verify_user(username, password):
    mycursor.execute("SELECT password FROM users WHERE username=%s", (username,))
    row = mycursor.fetchone()
    if not row:
        return False
    stored_hash = row[0]
    return bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8'))

def user_exists(username):
    mycursor.execute('SELECT COUNT(*) FROM users WHERE username=%s', (username,))
    return mycursor.fetchone()[0] > 0


def generate_summary_report():
    employees = fetch_employees()
    if not employees:
        return {
            "Total Employees": 0,
            "Total Salary": 0,
            "Highest Salary": 0,
            "Lowest Salary": 0
        }

    total_salary = sum(float(emp[5]) for emp in employees)
    highest_salary = max(float(emp[5]) for emp in employees)
    lowest_salary = min(float(emp[5]) for emp in employees)

    return {
        "Total Employees": len(employees),
        "Total Salary": total_salary,
        "Highest Salary": highest_salary,
        "Lowest Salary": lowest_salary
    }

def export_report_to_txt(filename="employee_report.txt"):
    report = generate_summary_report()
    employees = fetch_employees()

    with open(filename, "w", encoding="utf-8") as file:
        file.write("=== Employee Summary Report ===\n\n")
        file.write(f"Total Employees: {report['Total Employees']}\n")
        file.write(f"Total Salary: {report['Total Salary']}\n")
        file.write(f"Highest Salary: {report['Highest Salary']}\n")
        file.write(f"Lowest Salary: {report['Lowest Salary']}\n")
        file.write("\n--- Employee Details ---\n")

        if employees:
            for emp in employees:
                file.write(f"ID: {emp[0]}, Name: {emp[1]}, Role: {emp[3]}, Salary: {emp[5]}\n")
        else:
            file.write("No employees found.\n")

    messagebox.showinfo("Success", f"Report generated successfully and saved as {filename}")

def export_report_to_pdf(filename="employee_report.pdf"):
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    report = generate_summary_report()
    employees = fetch_employees()

    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("<b>Employee Summary Report</b>", styles['Title']))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph(f"Total Employees: {report['Total Employees']}", styles['Normal']))
    elements.append(Paragraph(f"Total Salary: {report['Total Salary']}", styles['Normal']))
    elements.append(Paragraph(f"Highest Salary: {report['Highest Salary']}", styles['Normal']))
    elements.append(Paragraph(f"Lowest Salary: {report['Lowest Salary']}", styles['Normal']))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("<b>Employee Details:</b>", styles['Heading2']))
    if employees:
        for emp in employees:
            elements.append(Paragraph(f"ID: {emp[0]}, Name: {emp[1]}, Role: {emp[3]}, Salary: {emp[5]}", styles['Normal']))
    else:
        elements.append(Paragraph("No employees found.", styles['Normal']))

    doc.build(elements)
    messagebox.showinfo("Success", f"Report exported successfully as {filename}")


class LoginScreen(CTkFrame):
    def __init__(self, master, switch_callback):
        super().__init__(master, fg_color='#FFFFFF')
        self.switch_callback = switch_callback
       
        if os.path.exists("cover.jpg"):
            try:
                self.bg_image = CTkImage(Image.open("cover.jpg"), size=(928, 487))
                CTkLabel(self, image=self.bg_image, text='').place(x=0, y=0)
            except Exception as e:
                print("Error loading image:", e)
        else:
            self.configure(fg_color="#2E4053")

        self.login_frame = CTkFrame(self, bg_color='#FAFAFA', fg_color='#FAFAFA', width=300, height=350)
        self.login_frame.place(x=40, y=40)
        
        CTkLabel(self.login_frame, text="Employee Management System",
                 bg_color='#FAFAFA', text_color='dark blue',
                 font=('Goudy Old Style', 20, 'bold')).place(x=20, y=20)

        self.username_entry = CTkEntry(self.login_frame, placeholder_text='Enter Your Username',
                                       width=200, fg_color='#FAFAFA', text_color='dark blue')
        self.username_entry.place(x=50, y=80)

        self.password_entry = CTkEntry(self.login_frame, placeholder_text='Enter Your Password',
                                       width=200, show='*', fg_color='#FAFAFA', text_color='dark blue')
        self.password_entry.place(x=50, y=130)

        CTkButton(self.login_frame, text='Login', cursor='hand2', command=self.login).place(x=70, y=180)
        CTkButton(self.login_frame, text='Create Account', cursor='hand2', command=lambda: self.switch_callback("signup")).place(x=70, y=230)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        if username == '' or password == '':
            messagebox.showerror('Error', 'All Fields are required')
        elif verify_user(username, password):
            messagebox.showinfo('Success', f'Welcome {username}')
            self.switch_callback("ems")
        else:
            messagebox.showerror('Error', 'Invalid Username or Password')

class SignupScreen(CTkFrame):
    def __init__(self, master, switch_callback):
        super().__init__(master, fg_color='#FFFFFF')
        self.switch_callback = switch_callback

        if os.path.exists("cover.jpg"):
            try:
                self.bg_image = CTkImage(Image.open("cover.jpg"), size=(928, 487))
                CTkLabel(self, image=self.bg_image, text='').place(x=0, y=0)
            except Exception as e:
                print("Error loading image:", e)
        else:
            self.configure(fg_color="#2E4053")

        self.signup_frame = CTkFrame(self, bg_color='#FAFAFA', fg_color='#FAFAFA', width=300, height=350)
        self.signup_frame.place(x=40, y=40)
        
        CTkLabel(self.signup_frame, text="Create Account",
                 font=('Goudy Old Style', 24, 'bold'),
                 text_color='dark blue', bg_color='#FAFAFA').place(x=50, y=20)

        self.username_entry = CTkEntry(self.signup_frame, placeholder_text='Enter Username',
                                       width=200, fg_color='#FAFAFA', text_color='dark blue')
        self.username_entry.place(x=50, y=80)

        self.password_entry = CTkEntry(self.signup_frame, placeholder_text='Enter Password',
                                       width=200, show='*', fg_color="#FDFCFC", text_color='black')
        self.password_entry.place(x=50, y=130)

        self.signup_button = CTkButton(self.signup_frame, text='Sign Up', cursor='hand2', command=self.create_account)
        self.signup_button.place(x=70, y=180)
        CTkButton(self.signup_frame, text='Back to Login', cursor='hand2', command=lambda: self.switch_callback("login")).place(x=70, y=230)

    def create_account(self):
        u = self.username_entry.get()
        p = self.password_entry.get()
        if u == "" or p == "":
            messagebox.showerror("Error", "Username and Password are required")
            return
        try:
            if save_user(u, p):
                messagebox.showinfo("Success", "Account Created")
                self.switch_callback("login")
            else:
                messagebox.showerror("Error", "Username already exists!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

class EmployeeManagementSystem(CTkFrame):
    def __init__(self, master, logout_callback):
        super().__init__(master, fg_color='#161C30')
        self.logout_callback = logout_callback

        if os.path.exists('bg.jpg'):
            try:
                self.bg_image = CTkImage(Image.open('bg.jpg'), size=(930, 158))
                CTkLabel(self, image=self.bg_image, text='').grid(row=0, column=0, columnspan=2, sticky='nsew')
            except Exception as e:
                print("Error loading image:", e)
        
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=3)

       
        self.left_frame = CTkFrame(self, fg_color='#161C30')
        self.left_frame.grid(row=1, column=0, padx=10, pady=10, sticky='nsew')
        self.left_frame.grid_columnconfigure(1, weight=1)

        self.id_label = CTkLabel(self.left_frame, text='Id', font=('arial', 18, 'bold'), text_color='white')
        self.id_label.grid(row=0, column=0, padx=(20, 5), pady=5, sticky='w')
        self.id_entry = CTkEntry(self.left_frame, font=('arial', 15, 'bold'))
        self.id_entry.grid(row=0, column=1, padx=(5, 20), pady=5, sticky='ew')

        self.name_label = CTkLabel(self.left_frame, text='Name', font=('arial', 18, 'bold'), text_color='white')
        self.name_label.grid(row=1, column=0, padx=(20, 5), pady=5, sticky='w')
        self.name_entry = CTkEntry(self.left_frame, font=('arial', 15, 'bold'))
        self.name_entry.grid(row=1, column=1, padx=(5, 20), pady=5, sticky='ew')

        self.phone_label = CTkLabel(self.left_frame, text='Phone', font=('arial', 18, 'bold'), text_color='white')
        self.phone_label.grid(row=2, column=0, padx=(20, 5), pady=5, sticky='w')
        self.phone_entry = CTkEntry(self.left_frame, font=('arial', 15, 'bold'))
        self.phone_entry.grid(row=2, column=1, padx=(5, 20), pady=5, sticky='ew')

        self.role_label = CTkLabel(self.left_frame, text='Role', font=('arial', 18, 'bold'), text_color='white')
        self.role_label.grid(row=3, column=0, padx=(20, 5), pady=5, sticky='w')
        self.role_options = ['Web Developer', 'Cloud Architect', 'Technical Writer', 'Network Engineer', 'Data Scientist', 'Business']
        self.role_box = CTkComboBox(self.left_frame, values=self.role_options, font=('arial', 15, 'bold'))
        self.role_box.grid(row=3, column=1, padx=(5, 20), pady=5, sticky='ew')

        self.gender_label = CTkLabel(self.left_frame, text='Gender', font=('arial', 18, 'bold'), text_color='white')
        self.gender_label.grid(row=4, column=0, padx=(20, 5), pady=5, sticky='w')
        self.gender_options = ['Male', 'Female']
        self.gender_box = CTkComboBox(self.left_frame, values=self.gender_options, font=('arial', 15, 'bold'))
        self.gender_box.grid(row=4, column=1, padx=(5, 20), pady=5, sticky='ew')

        self.salary_label = CTkLabel(self.left_frame, text='Salary', font=('arial', 18, 'bold'), text_color='white')
        self.salary_label.grid(row=5, column=0, padx=(20, 5), pady=5, sticky='w')
        self.salary_entry = CTkEntry(self.left_frame, font=('arial', 15, 'bold'))
        self.salary_entry.grid(row=5, column=1, padx=(5, 20), pady=5, sticky='ew')

        
        self.right_frame = CTkFrame(self)
        self.right_frame.grid(row=1, column=1, padx=10, pady=10, sticky='nsew')
        self.right_frame.grid_columnconfigure(1, weight=1)
        self.right_frame.grid_rowconfigure(1, weight=1)

        self.search_frame = CTkFrame(self.right_frame, fg_color='transparent')
        self.search_frame.grid(row=0, column=0, columnspan=4, pady=5, sticky='ew')
        self.search_frame.grid_columnconfigure(1, weight=1)

        self.search_options = ['Id', 'Name', 'Phone', 'Role', 'Gender', 'Salary']
        self.search_box = CTkComboBox(self.search_frame, values=self.search_options, state='readonly', width=120)
        self.search_box.grid(row=0, column=0, padx=5, sticky='w')
        self.search_box.set('Search By')
        self.search_entry = CTkEntry(self.search_frame, placeholder_text="Search...")
        self.search_entry.grid(row=0, column=1, padx=5, sticky='ew')

        CTkButton(self.search_frame, text='Search', command=self.search_employee, width=100).grid(row=0, column=2, padx=5)
        CTkButton(self.search_frame, text='Show All', command=self.show_all, width=100).grid(row=0, column=3, padx=5)

        self.tree = ttk.Treeview(self.right_frame)
        self.tree.grid(row=1, column=0, columnspan=4, pady=(0,10), padx=5, sticky='nsew')
        self.tree['columns'] = ('Id', 'Name', 'Phone', 'Role', 'Gender', 'Salary')
        for col in self.tree['columns']:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        self.tree.column('Id', width=80, anchor='center')
        self.tree.column('Name', width=150)
        self.tree.column('Phone', width=120)
        self.tree.column('Role', width=160)
        self.tree.column('Gender', width=90)
        self.tree.column('Salary', width=100, anchor='e')

        style = ttk.Style()
        style.configure('Treeview.Heading', font=('arial', 12, 'bold'))
        style.configure('Treeview', rowheight=25, font=('arial', 10), background='#D3D3D3', foreground='black')
        self.tree.bind('<ButtonRelease-1>', self.selection)

      
        self.button_frame = CTkFrame(self, fg_color='#161C30')
        self.button_frame.grid(row=2, column=0, columnspan=2, pady=(0, 10))
        self.button_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5, 6, 7, 8), weight=1)

        CTkButton(self.button_frame, text='New Employee', command=lambda: self.clear(True)).grid(row=0, column=0, padx=5, pady=5)
        CTkButton(self.button_frame, text='Update Employee', command=self.update_employee).grid(row=0, column=1, padx=5, pady=5)
        CTkButton(self.button_frame, text='Delete Employee', command=self.delete_employee).grid(row=0, column=2, padx=5, pady=5)
        CTkButton(self.button_frame, text='Delete All', command=self.delete_all).grid(row=0, column=3, padx=5, pady=5)
        CTkButton(self.button_frame, text='Clear Fields', command=self.clear).grid(row=0, column=4, padx=5, pady=5)
        CTkButton(self.button_frame, text='Export TXT', command=export_report_to_txt).grid(row=0, column=5, padx=5, pady=5)
        CTkButton(self.button_frame, text='Export PDF', command=export_report_to_pdf).grid(row=0, column=6, padx=5, pady=5)
        CTkButton(self.button_frame, text='Logout', command=self.logout_callback).grid(row=0, column=7, padx=5, pady=5)
        CTkButton(self.button_frame, text='Exit', command=sys.exit).grid(row=0, column=8, padx=5, pady=5)

        self.show_all()

    def show_all(self):
        self.tree.delete(*self.tree.get_children())
        for row in fetch_employees():
            self.tree.insert('', END, values=row)

    def selection(self, event):
        selected_item = self.tree.focus()
        if not selected_item:
            return
        values = self.tree.item(selected_item)['values']
        if values:
            self.clear()
            self.id_entry.insert(0, values[0])
            self.name_entry.insert(0, values[1])
            self.phone_entry.insert(0, values[2])
            self.role_box.set(values[3])
            self.gender_box.set(values[4])
            self.salary_entry.insert(0, values[5])

    def clear(self, with_message=False):
        self.id_entry.delete(0, END)
        self.name_entry.delete(0, END)
        self.phone_entry.delete(0, END)
        self.salary_entry.delete(0, END)
        self.role_box.set('')
        self.gender_box.set('')
        if with_message:
            messagebox.showinfo("New", "Ready to add a new employee.")

    def update_employee(self):
        id = self.id_entry.get()
        if not id:
            messagebox.showerror('Error', 'Employee ID is required')
            return
        if not employee_id_exists(id):
            messagebox.showerror('Error', 'Employee ID not found')
            return
        update_employee(id, self.name_entry.get(), self.phone_entry.get(), self.role_box.get(), self.gender_box.get(), self.salary_entry.get())
        messagebox.showinfo('Updated', 'Employee updated successfully')
        self.show_all()
        self.clear()

    def delete_employee(self):
        id = self.id_entry.get()
        if not id:
            messagebox.showerror('Error', 'Employee ID is required')
            return
        if not employee_id_exists(id):
            messagebox.showerror('Error', 'Employee ID not found')
            return
        delete_employee(id)
        messagebox.showinfo('Deleted', 'Employee deleted successfully')
        self.show_all()
        self.clear()

    def delete_all(self):
        if messagebox.askyesno("Confirm", "Are you sure you want to delete all employees?"):
            delete_all_employees()
            self.show_all()
            self.clear()

    def search_employee(self):
        option = self.search_box.get()
        value = self.search_entry.get()
        if option == 'Search By' or value == '':
            messagebox.showerror('Error', 'Please select a field and enter a search value')
            return
        results = search_employees(option, value)
        self.tree.delete(*self.tree.get_children())
        for row in results:
            self.tree.insert('', END, values=row)


class App(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('928x487')
        self.title('Employee Management System')
        self.resizable(0, 0)

        connect_database()
        self.current_frame = None
        self.switch_frame("login")

    def switch_frame(self, frame_name):
        if self.current_frame:
            self.current_frame.destroy()

        if frame_name == "login":
            self.current_frame = LoginScreen(self, self.switch_frame)
        elif frame_name == "signup":
            self.current_frame = SignupScreen(self, self.switch_frame)
        elif frame_name == "ems":
            self.current_frame = EmployeeManagementSystem(self, lambda: self.switch_frame("login"))

        self.current_frame.pack(fill="both", expand=True)

if __name__ == "__main__":
    app = App()
    app.mainloop()
