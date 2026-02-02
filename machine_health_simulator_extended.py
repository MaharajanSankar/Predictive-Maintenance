
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import random, csv, os
from datetime import datetime
import pandas as pd

# For plotting
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# For notifications
try:
    from plyer import notification
except ImportError:
    notification = None

# For ML analytics (stub)
try:
    import numpy as np
    from sklearn.linear_model import LinearRegression
except ImportError:
    np = LinearRegression = None

# For PDF export (stub)
try:
    from fpdf import FPDF
except ImportError:
    FPDF = None

CSV_FILE = "maintenance_log.csv"

class Machine:
    def __init__(self, name, temp_thresh=70, vib_thresh=40):
        self.name = name
        self.temp_thresh = temp_thresh
        self.vib_thresh = vib_thresh
        self.readings = []

    def simulate_reading(self):
        temperature = round(random.uniform(50, 90), 2)
        vibration = round(random.uniform(20, 60), 2)
        status = self.check_fault(temperature, vibration)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.readings.append((timestamp, temperature, vibration, status))
        return timestamp, temperature, vibration, status

    def check_fault(self, temperature, vibration):
        if temperature > self.temp_thresh and vibration > self.vib_thresh:
            return "ALERT: Temp & Vib High"
        elif temperature > self.temp_thresh:
            return "ALERT: High Temp"
        elif vibration > self.vib_thresh:
            return "ALERT: High Vib"
        return "OK"

class MachineHealthSimulatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Extended Machine Health Simulator")
        self.machines = [Machine("Machine 1")]
        self.active_machine = self.machines[0]
        self.init_csv()
        self.setup_gui()
        self.update_plot()

    def init_csv(self):
        if not os.path.exists(CSV_FILE):
            with open(CSV_FILE, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(["Timestamp", "Machine", "Temperature(C)", "Vibration(Hz)", "Status"])

    def setup_gui(self):
        self.notebook = ttk.Notebook(self.root)
        self.frames = []
        for machine in self.machines:
            frame = ttk.Frame(self.notebook)
            self.frames.append(frame)
            self.notebook.add(frame, text=machine.name)
        self.notebook.pack(expand=True, fill="both")

        frame = self.frames[0]
        self.temp_label = tk.Label(frame, text="Temperature: -- °C", font=("Arial", 13))
        self.temp_label.pack()
        self.vib_label = tk.Label(frame, text="Vibration: -- Hz", font=("Arial", 13))
        self.vib_label.pack()
        self.status_label = tk.Label(frame, text="Status: --", font=("Arial", 13, "bold"))
        self.status_label.pack()
        self.sim_btn = tk.Button(frame, text="Simulate New Reading", command=self.simulate_and_update)
        self.sim_btn.pack()

        self.fig = Figure(figsize=(5,2), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=frame)
        self.canvas.get_tk_widget().pack()

        toolbar = tk.Frame(frame)
        toolbar.pack(pady=5)
        tk.Button(toolbar, text="View History", command=self.open_history).pack(side="left")
        tk.Button(toolbar, text="Set Thresholds", command=self.open_thresholds).pack(side="left")
        tk.Button(toolbar, text="Export Data", command=self.export_data).pack(side="left")
        tk.Button(toolbar, text="ML Analytics", command=self.run_ml_analytics).pack(side="left")

    def simulate_and_update(self):
        timestamp, temperature, vibration, status = self.active_machine.simulate_reading()
        self.temp_label.config(text=f"Temperature: {temperature} °C")
        self.vib_label.config(text=f"Vibration: {vibration} Hz")
        self.status_label.config(text=f"Status: {status}")
        self.log_data(timestamp, self.active_machine.name, temperature, vibration, status)
        if "ALERT" in status:
            self.send_desktop_notification(status)
        self.update_plot()

    def log_data(self, timestamp, machine, temperature, vibration, status):
        with open(CSV_FILE, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([timestamp, machine, temperature, vibration, status])

    def update_plot(self):
        temps = [r[1] for r in self.active_machine.readings[-20:]]
        vibs = [r[2] for r in self.active_machine.readings[-20:]]
        self.ax.clear()
        self.ax.plot(temps, label="Temp (C)")
        self.ax.plot(vibs, label="Vib (Hz)")
        self.ax.legend()
        self.ax.set_title("Live Sensor Data (Last 20)")
        self.canvas.draw()

    def open_history(self):
        window = tk.Toplevel(self.root)
        window.title("Historical Data")
        tree = ttk.Treeview(window, columns=("timestamp", "machine", "temp", "vib", "status"), show="headings")
        for col in tree["columns"]:
            tree.heading(col, text=col.title())
        tree.pack(expand=True, fill="both")
        with open(CSV_FILE, newline="") as file:
            reader = csv.reader(file)
            next(reader)
            for row in reader:
                tree.insert("", "end", values=row)

    def open_thresholds(self):
        def save_thresholds():
            try:
                t = float(temp_var.get())
                v = float(vib_var.get())
                self.active_machine.temp_thresh = t
                self.active_machine.vib_thresh = v
                win.destroy()
            except ValueError:
                messagebox.showerror("Input Error", "Thresholds must be numbers.")
        win = tk.Toplevel(self.root)
        win.title("Set Thresholds")
        tk.Label(win, text="Temperature Threshold (°C):").pack()
        temp_var = tk.StringVar(value=str(self.active_machine.temp_thresh))
        tk.Entry(win, textvariable=temp_var).pack()
        tk.Label(win, text="Vibration Threshold (Hz):").pack()
        vib_var = tk.StringVar(value=str(self.active_machine.vib_thresh))
        tk.Entry(win, textvariable=vib_var).pack()
        tk.Button(win, text="Save", command=save_thresholds).pack()

    def export_data(self):
        df = pd.read_csv(CSV_FILE)
        file = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files","*.xlsx")])
        if file:
            df.to_excel(file, index=False)
            messagebox.showinfo("Export", f"Data exported to {file}")

    def run_ml_analytics(self):
        if not np or not LinearRegression:
            messagebox.showerror("ML Error", "scikit-learn/numpy not installed.")
            return
        if len(self.active_machine.readings) < 5:
            messagebox.showinfo("ML Analytics", "Not enough data for ML.")
            return
        X = np.array([r[1] for r in self.active_machine.readings]).reshape(-1,1)
        y = np.array([r[2] for r in self.active_machine.readings])
        model = LinearRegression().fit(X, y)
        coef = model.coef_[0]
        intercept = model.intercept_
        messagebox.showinfo("ML Analytics", f"Vibration = {coef:.2f} * Temp + {intercept:.2f}")

    def send_desktop_notification(self, status):
        if notification:
            notification.notify(
                title="Machine Health Alert",
                message=status,
                timeout=5
            )

if __name__ == "__main__":
    root = tk.Tk()
    app = MachineHealthSimulatorApp(root)
    root.mainloop()

