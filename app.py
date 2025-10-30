import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import sqlite3


class CalorieLogbookApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🍽️ Calorie Logbook")
        self.root.geometry("800x650")

        self.db_name = "calorie_logbook.db"
        self.daily_goal = 2000
        self.user_name = ""
        self.user_age = 0
        self.user_weight = 0
        self.user_height = 0
        self.view_mode = "today"
        self.create_database()
        self.check_user_profile()

    #  DATABASE 
    def create_database(self):
        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()

        c.execute('''CREATE TABLE IF NOT EXISTS user_profile (
            id INTEGER PRIMARY KEY,
            name TEXT,
            age INTEGER,
            weight REAL,
            height REAL
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS goal (
            id INTEGER PRIMARY KEY,
            calories INTEGER
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS food_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            food_name TEXT,
            calories INTEGER,
            protein REAL,
            carbs REAL,
            fat REAL,
            meal TEXT
        )''')

        c.execute("SELECT COUNT(*) FROM goal")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO goal (id, calories) VALUES (1, 2000)")

        conn.commit()
        conn.close()

    #  PROFILE 
    def check_user_profile(self):
        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM user_profile")
        count = c.fetchone()[0]
        conn.close()

        if count == 0:
            self.show_profile_setup()
        else:
            self.load_user_profile()
            self.load_goal()
            self.create_main_interface()

    def show_profile_setup(self):
        self.clear_window()
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="👤 Welcome to Calorie Logbook", font=("Arial", 18, "bold")).pack(pady=10)
        ttk.Label(frame, text="Create your profile to get started").pack(pady=5)

        ttk.Label(frame, text="Name:").pack()
        self.name_entry = ttk.Entry(frame, width=30)
        self.name_entry.pack()

        ttk.Label(frame, text="Age:").pack()
        self.age_entry = ttk.Entry(frame, width=30)
        self.age_entry.pack()

        ttk.Label(frame, text="Weight (kg):").pack()
        self.weight_entry = ttk.Entry(frame, width=30)
        self.weight_entry.pack()

        ttk.Label(frame, text="Height (cm):").pack()
        self.height_entry = ttk.Entry(frame, width=30)
        self.height_entry.pack()

        ttk.Button(frame, text="Save Profile", command=self.save_profile).pack(pady=15)

    def save_profile(self):
        name = self.name_entry.get()
        try:
            age = int(self.age_entry.get())
            weight = float(self.weight_entry.get())
            height = float(self.height_entry.get())
        except:
            messagebox.showerror("Error", "Please enter valid numeric values.")
            return

        if not name or age <= 0 or weight <= 0 or height <= 0:
            messagebox.showerror("Error", "Please fill in all fields correctly.")
            return

        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("INSERT INTO user_profile (id, name, age, weight, height) VALUES (1, ?, ?, ?, ?)",
                  (name, age, weight, height))
        conn.commit()
        conn.close()

        bmr = (10 * weight) + (6.25 * height) - (5 * age)
        self.daily_goal = int(bmr * 1.5)
        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("UPDATE goal SET calories=? WHERE id=1", (self.daily_goal,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Profile Saved", f"Profile created! Daily goal: {self.daily_goal} kcal")
        self.load_user_profile()
        self.load_goal()
        self.create_main_interface()

    def load_user_profile(self):
        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("SELECT name, age, weight, height FROM user_profile WHERE id=1")
        r = c.fetchone()
        conn.close()
        self.user_name, self.user_age, self.user_weight, self.user_height = r

    def load_goal(self):
        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("SELECT calories FROM goal WHERE id=1")
        self.daily_goal = c.fetchone()[0]
        conn.close()

    #  MAIN INTERFACE 
    def create_main_interface(self):
        self.clear_window()

        top_frame = ttk.Frame(self.root, padding=10)
        top_frame.pack(fill="x")

        ttk.Label(top_frame, text=f"🍽️ Welcome, {self.user_name}!", font=("Arial", 16, "bold")).pack(side="left")
        ttk.Button(top_frame, text="Edit Profile", command=self.show_edit_profile).pack(side="right", padx=5)
        ttk.Button(top_frame, text="14-Day History", command=self.show_history).pack(side="right", padx=5)

        # Goal setup
        goal_frame = ttk.Frame(self.root, padding=10)
        goal_frame.pack(fill="x")
        ttk.Label(goal_frame, text="Daily Calorie Goal:").pack(side="left")
        self.goal_var = tk.IntVar(value=self.daily_goal)
        ttk.Entry(goal_frame, textvariable=self.goal_var, width=10).pack(side="left", padx=5)
        ttk.Button(goal_frame, text="Save", command=self.save_goal).pack(side="left")

        # Entry form
        form_frame = ttk.LabelFrame(self.root, text="Add Food Entry", padding=10)
        form_frame.pack(fill="x", padx=10, pady=10)

        ttk.Label(form_frame, text="Food Name:").grid(row=0, column=0)
        self.food_entry = ttk.Entry(form_frame, width=30)
        self.food_entry.grid(row=0, column=1, columnspan=2)

        ttk.Label(form_frame, text="Calories:").grid(row=1, column=0)
        self.cal_entry = ttk.Entry(form_frame, width=10)
        self.cal_entry.grid(row=1, column=1)

        ttk.Label(form_frame, text="Meal:").grid(row=1, column=2)
        self.meal_var = tk.StringVar(value="Breakfast")
        ttk.Combobox(form_frame, textvariable=self.meal_var,
                     values=["Breakfast", "Lunch", "Dinner", "Snack", "Dessert"],
                     width=15).grid(row=1, column=3)

        ttk.Label(form_frame, text="Protein (g):").grid(row=2, column=0)
        self.prot_entry = ttk.Entry(form_frame, width=10)
        self.prot_entry.grid(row=2, column=1)

        ttk.Label(form_frame, text="Carbs (g):").grid(row=2, column=2)
        self.carb_entry = ttk.Entry(form_frame, width=10)
        self.carb_entry.grid(row=2, column=3)

        ttk.Label(form_frame, text="Fat (g):").grid(row=2, column=4)
        self.fat_entry = ttk.Entry(form_frame, width=10)
        self.fat_entry.grid(row=2, column=5)

        ttk.Button(form_frame, text="Add Entry", command=self.add_entry).grid(row=3, column=0, columnspan=6, pady=10)

        ttk.Button(self.root, text="Clear Today's Entries", command=self.clear_today).pack(pady=5)

        # Output area
        self.stats_label = ttk.Label(self.root, text="", font=("Arial", 12), padding=10)
        self.stats_label.pack()

        self.tree = ttk.Treeview(self.root, columns=("meal", "calories", "protein", "carbs", "fat"), show="headings")
        for col in self.tree["columns"]:
            self.tree.heading(col, text=col.title())
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        self.refresh_today()

    def save_goal(self):
        self.daily_goal = self.goal_var.get()
        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("UPDATE goal SET calories=? WHERE id=1", (self.daily_goal,))
        conn.commit()
        conn.close()
        messagebox.showinfo("Saved", "Daily goal updated.")
        self.refresh_today()

    #  ENTRIES 
    def add_entry(self):
        try:
            calories = int(self.cal_entry.get())
            protein = float(self.prot_entry.get() or 0)
            carbs = float(self.carb_entry.get() or 0)
            fat = float(self.fat_entry.get() or 0)
        except:
            messagebox.showerror("Error", "Enter valid numbers for calories and macros.")
            return

        food_name = self.food_entry.get()
        if not food_name:
            messagebox.showerror("Error", "Please enter food name.")
            return

        today = datetime.now().strftime("%Y-%m-%d")
        meal = self.meal_var.get()

        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute('''INSERT INTO food_entries (date, food_name, calories, protein, carbs, fat, meal)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (today, food_name, calories, protein, carbs, fat, meal))
        conn.commit()
        conn.close()

        self.refresh_today()

    def refresh_today(self):
        today = datetime.now().strftime("%Y-%m-%d")
        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("SELECT meal, food_name, calories, protein, carbs, fat FROM food_entries WHERE date=?", (today,))
        entries = c.fetchall()
        conn.close()

        for row in self.tree.get_children():
            self.tree.delete(row)

        total_cal, total_p, total_c, total_f = 0, 0, 0, 0
        for entry in entries:
            meal, food, cal, p, c_, f = entry
            total_cal += cal
            total_p += p
            total_c += c_
            total_f += f
            self.tree.insert("", "end", values=(meal, cal, p, c_, f))

        remaining = self.daily_goal - total_cal
        status = f"Calories: {total_cal}/{self.daily_goal} kcal | Remaining: {remaining} kcal"
        macros = f"Protein: {total_p:.1f}g | Carbs: {total_c:.1f}g | Fat: {total_f:.1f}g"
        self.stats_label.config(text=status + "\n" + macros)

    #  CLEAR 
    def clear_today(self):
        today = datetime.now().strftime("%Y-%m-%d")
        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("DELETE FROM food_entries WHERE date=?", (today,))
        conn.commit()
        conn.close()
        self.refresh_today()
        messagebox.showinfo("Cleared", "Today's entries cleared.")

    #  HISTORY 
    def show_history(self):
        self.clear_window()
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="📅 14-Day History", font=("Arial", 16, "bold")).pack(pady=10)

        today = datetime.now()
        start_date = (today - timedelta(days=13)).strftime("%Y-%m-%d")

        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("SELECT date, calories FROM food_entries WHERE date >= ?", (start_date,))
        rows = c.fetchall()
        conn.close()

        days = {}
        for date, cal in rows:
            days.setdefault(date, 0)
            days[date] += cal

        # Display 14-day summary
        for i in range(14):
            d = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            cal = days.get(d, 0)
            ttk.Label(frame, text=f"{d}: {cal} / {self.daily_goal} kcal").pack(anchor="w")

        # Search bar section 
        search_frame = ttk.Frame(frame, padding=10)
        search_frame.pack(pady=15)

        ttk.Label(search_frame, text="🔍 Search Date (YYYY-MM-DD):").pack(side="left", padx=5)
        self.search_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.search_var, width=15).pack(side="left", padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_date_entries).pack(side="left", padx=5)

        ttk.Button(frame, text="⬅ Back", command=self.create_main_interface).pack(pady=20)


    def search_date_entries(self):
        date = self.search_var.get().strip()
        try:
            # Validate date format
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid Date", "Please enter a valid date in YYYY-MM-DD format.")
            return

        conn = sqlite3.connect(self.db_name)
        c = conn.cursor()
        c.execute("SELECT meal, food_name, calories, protein, carbs, fat FROM food_entries WHERE date=?", (date,))
        rows = c.fetchall()
        conn.close()

        # Clear window and show results
        self.clear_window()
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text=f"📅 Entries for {date}", font=("Arial", 16, "bold")).pack(pady=10)

        if not rows:
            ttk.Label(frame, text="No entries found for this date.", font=("Arial", 12)).pack(pady=10)
        else:
            tree = ttk.Treeview(frame, columns=("meal", "food", "calories", "protein", "carbs", "fat"), show="headings")
            for col in tree["columns"]:
                tree.heading(col, text=col.title())
            tree.pack(fill="both", expand=True, padx=10, pady=10)

            total_cal, total_p, total_c, total_f = 0, 0, 0, 0
            for meal, food, cal, p, c_, f in rows:
                tree.insert("", "end", values=(meal, food, cal, p, c_, f))
                total_cal += cal
                total_p += p
                total_c += c_
                total_f += f

            ttk.Label(frame, text=f"Total: {total_cal} kcal | Protein: {total_p:.1f}g | Carbs: {total_c:.1f}g | Fat: {total_f:.1f}g",
                    font=("Arial", 12), padding=10).pack()

        ttk.Button(frame, text="⬅ Back to History", command=self.show_history).pack(pady=15)


    #  EDIT PROFILE 
    def show_edit_profile(self):
        self.clear_window()
        frame = ttk.Frame(self.root, padding=20)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="✏️ Edit Profile", font=("Arial", 16, "bold")).pack(pady=10)

        ttk.Label(frame, text="Name:").pack()
        name_entry = ttk.Entry(frame)
        name_entry.insert(0, self.user_name)
        name_entry.pack()

        ttk.Label(frame, text="Age:").pack()
        age_entry = ttk.Entry(frame)
        age_entry.insert(0, self.user_age)
        age_entry.pack()

        ttk.Label(frame, text="Weight (kg):").pack()
        weight_entry = ttk.Entry(frame)
        weight_entry.insert(0, self.user_weight)
        weight_entry.pack()

        ttk.Label(frame, text="Height (cm):").pack()
        height_entry = ttk.Entry(frame)
        height_entry.insert(0, self.user_height)
        height_entry.pack()

        def update_profile():
            try:
                name = name_entry.get()
                age = int(age_entry.get())
                weight = float(weight_entry.get())
                height = float(height_entry.get())
            except:
                messagebox.showerror("Error", "Invalid input values.")
                return

            conn = sqlite3.connect(self.db_name)
            c = conn.cursor()
            c.execute("UPDATE user_profile SET name=?, age=?, weight=?, height=? WHERE id=1",
                      (name, age, weight, height))
            conn.commit()
            conn.close()

            messagebox.showinfo("Updated", "Profile updated successfully!")
            self.load_user_profile()
            self.create_main_interface()

        ttk.Button(frame, text="Save", command=update_profile).pack(pady=10)
        ttk.Button(frame, text="⬅ Back", command=self.create_main_interface).pack()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = CalorieLogbookApp(root)
    root.mainloop()
