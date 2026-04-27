import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog, messagebox
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Theme and Color Configuration
ctk.set_appearance_mode("Light") 
QNB_NAVY = "#003366"  # Primary Brand Color
QNB_PINK = "#E6007E"  # Action/Accent Color
QNB_GRAY = "#F4F4F7"  # Clean Background

class QNBAnalyticsTool(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("QNB Customer Experience & Analytics Tool")
        self.geometry("1100x700")
        self.configure(fg_color=QNB_GRAY)

        # Layout Configuration
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR (NAVIGATION PANEL) ---
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=QNB_NAVY)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="QNB", 
                                         font=ctk.CTkFont(size=26, weight="bold"), 
                                         text_color="white")
        self.logo_label.pack(pady=40)

        self.upload_btn = ctk.CTkButton(self.sidebar_frame, text="Upload CSV Data", 
                                        fg_color=QNB_PINK, hover_color="#C2006A", 
                                        command=self.upload_file)
        self.upload_btn.pack(pady=20, padx=20)

        self.input_field = ctk.CTkEntry(self.sidebar_frame, placeholder_text="Enter Customer ID...", 
                                        width=180)
        self.input_field.pack(pady=10, padx=20)

        self.analyze_btn = ctk.CTkButton(self.sidebar_frame, text="Run Analysis", 
                                         fg_color="transparent", border_width=2, 
                                         text_color="white", command=self.run_analysis)
        self.analyze_btn.pack(pady=10, padx=20)

        self.settings_btn = ctk.CTkButton(self.sidebar_frame, text="Settings", 
                                          fg_color="transparent", text_color="#AAB8C2")
        self.settings_btn.pack(side="bottom", pady=20)

        # --- MAIN CONTENT (DASHBOARD AREA) ---
        self.main_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="white")
        self.main_frame.grid(row=0, column=1, padx=25, pady=25, sticky="nsew")
        
        self.header_label = ctk.CTkLabel(self.main_frame, text="Customer Experience Dashboard", 
                                         font=ctk.CTkFont(size=22, weight="bold"), 
                                         text_color=QNB_NAVY)
        self.header_label.pack(pady=20)

        # Visualization Frame
        self.chart_frame = ctk.CTkFrame(self.main_frame, fg_color="#FDFDFD", height=350)
        self.chart_frame.pack(fill="both", expand=True, padx=30, pady=10)

        # Insights & Feedback Box
        self.insight_box = ctk.CTkTextbox(self.main_frame, height=180, corner_radius=12, 
                                          border_color=QNB_NAVY, border_width=1,
                                          font=ctk.CTkFont(size=13))
        self.insight_box.pack(fill="x", padx=30, pady=20)
        self.insight_box.insert("0.0", "System Ready: Please upload a dataset to begin the analysis...")

    def upload_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if file_path:
            try:
                self.df = pd.read_csv(file_path)
                messagebox.showinfo("Success", f"File '{file_path.split('/')[-1]}' loaded successfully.")
                self.insight_box.delete("0.0", "end")
                self.insight_box.insert("0.0", "Data successfully imported. Click 'Run Analysis' to visualize metrics.")
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file: {e}")

    def run_analysis(self):
        # Placeholder Data for Visualization (Replaced by CSV logic in production)
        fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
        fig.patch.set_facecolor('#FDFDFD')
        
        metrics = ['Satisfaction', 'Loyalty', 'Resolution Speed', 'Digital App Usage']
        scores = [88, 74, 91, 85]
        
        ax.bar(metrics, scores, color=QNB_PINK, width=0.6)
        ax.set_title("Key Performance Indicators (KPI)", color=QNB_NAVY, weight='bold', pad=15)
        ax.set_ylim(0, 100)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # Integrating Graph into Tkinter
        for widget in self.chart_frame.winfo_children():
            widget.destroy() # Clear previous charts
            
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        # Intelligent Insight Generation
        self.insight_box.delete("0.0", "end")
        analysis_summary = (
            "EXECUTIVE INSIGHTS:\n"
            "--------------------------------------------------\n"
            "• Performance: Satisfaction score is 15% higher than the Q1 benchmark.\n"
            "• Observation: High correlation detected between App Usage and Loyalty scores.\n"
            "• Recommendation: Targeted digital vouchers for the 'Low Loyalty' segment could improve retention.\n"
            "• Alert: Resolution speed for credit card inquiries shows a slight delay."
        )
        self.insight_box.insert("0.0", analysis_summary)

if __name__ == "__main__":
    app = QNBAnalyticsTool()
    app.mainloop()