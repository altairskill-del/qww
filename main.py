import tkinter as tk
import os
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from analyzer import analyze_directory

class FileAnalyzerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Modern File Type Analyzer")
        self.geometry("800x600")

        self.create_widgets()

    def create_widgets(self):
        # Frame for inputs
        input_frame = ttk.Frame(self, padding="10")
        input_frame.pack(fill=tk.X)
        input_frame.columnconfigure(1, weight=1)

        # Directory selection
        ttk.Label(input_frame, text="Directory:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.dir_entry = ttk.Entry(input_frame)
        self.dir_entry.grid(row=0, column=1, sticky=(tk.W, tk.E))
        ttk.Button(input_frame, text="Browse...", command=self.browse_directory).grid(row=0, column=2, padx=5)

        # File name pattern
        ttk.Label(input_frame, text="File Name Starts With:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.name_entry = ttk.Entry(input_frame)
        self.name_entry.grid(row=1, column=1, sticky=(tk.W, tk.E))

        # File owner
        ttk.Label(input_frame, text="File Owner:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.owner_entry = ttk.Entry(input_frame)
        self.owner_entry.grid(row=2, column=1, sticky=(tk.W, tk.E))

        # Date range
        ttk.Label(input_frame, text="Modified After (YYYY-MM-DD):").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        self.after_date_entry = ttk.Entry(input_frame)
        self.after_date_entry.grid(row=3, column=1, sticky=(tk.W, tk.E))

        ttk.Label(input_frame, text="Modified Before (YYYY-MM-DD):").grid(row=4, column=0, sticky=tk.W, padx=5, pady=5)
        self.before_date_entry = ttk.Entry(input_frame)
        self.before_date_entry.grid(row=4, column=1, sticky=(tk.W, tk.E))

        # Analysis button
        analysis_button = ttk.Button(input_frame, text="Start Analysis", command=self.start_analysis)
        analysis_button.grid(row=5, column=1, pady=10, sticky=tk.W)

        # Frame for results
        results_frame = ttk.Frame(self, padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True)

        # Results treeview
        self.tree = ttk.Treeview(results_frame, columns=("Name", "Path", "Size", "Owner", "Modified", "Type"), show="headings")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Path", text="Path")
        self.tree.heading("Size", text="Size (KB)")
        self.tree.heading("Owner", text="Owner")
        self.tree.heading("Modified", text="Last Modified")
        self.tree.heading("Type", text="File Type")

        # Add scrollbars to the treeview
        vsb = ttk.Scrollbar(results_frame, orient="vertical", command=self.tree.yview)
        vsb.pack(side='right', fill='y')
        self.tree.configure(yscrollcommand=vsb.set)
        hsb = ttk.Scrollbar(results_frame, orient="horizontal", command=self.tree.xview)
        hsb.pack(side='bottom', fill='x')
        self.tree.configure(xscrollcommand=hsb.set)

        self.tree.pack(fill=tk.BOTH, expand=True)

    def browse_directory(self):
        directory = filedialog.askdirectory()
        if directory:
            self.dir_entry.delete(0, tk.END)
            self.dir_entry.insert(0, directory)

    def start_analysis(self):
        # Clear previous results
        for i in self.tree.get_children():
            self.tree.delete(i)

        # Get input values
        directory = self.dir_entry.get()
        name_starts_with = self.name_entry.get() or None
        owner = self.owner_entry.get() or None
        after_date_str = self.after_date_entry.get()
        before_date_str = self.before_date_entry.get()

        # Validate directory
        if not directory or not os.path.isdir(directory):
            messagebox.showerror("Error", "Please select a valid directory.")
            return

        # Parse dates
        modified_after = None
        if after_date_str:
            try:
                modified_after = datetime.strptime(after_date_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Invalid 'Modified After' date format. Please use YYYY-MM-DD.")
                return

        modified_before = None
        if before_date_str:
            try:
                modified_before = datetime.strptime(before_date_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Invalid 'Modified Before' date format. Please use YYYY-MM-DD.")
                return

        try:
            # Run analysis
            results = analyze_directory(
                directory,
                name_starts_with,
                owner,
                modified_after,
                modified_before
            )

            # Populate treeview
            for res in results:
                self.tree.insert("", tk.END, values=res)

            messagebox.showinfo("Success", f"Analysis complete. Found {len(results)} files.")

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during analysis: {e}")

if __name__ == "__main__":
    app = FileAnalyzerApp()
    app.mainloop()