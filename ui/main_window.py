import customtkinter as ctk
from tkinter import messagebox
import json
import time
import requests
import os,sys


class api(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Window setup ---
        self.title("API Tester - RK")
        self.geometry("900x700")
        self.iconbitmap("assets/download.ico")  # ✅ Make sure you have an .ico file
        ctk.set_appearance_mode("system")  # or "dark", "light"
        ctk.set_default_color_theme("blue")

        # --- Variables ---
        self.url_var = ctk.StringVar()
        self.method_var = ctk.StringVar(value="GET")

        # --- Top Frame (URL + Buttons) ---
        top_frame = ctk.CTkFrame(self)
        top_frame.pack(fill="x", padx=15, pady=15)

        self.url_entry = ctk.CTkEntry(top_frame,placeholder_text="Enter API URL (e.g., https://jsonplaceholder.typicode.com/posts)",width=600)
        self.url_entry.pack(side="left", padx=10)

        self.method_menu = ctk.CTkOptionMenu(top_frame,values=["GET", "POST", "PUT", "DELETE"],variable=self.method_var).pack(side="left", padx=5)

        ctk.CTkButton(top_frame, text="Send", command=self.send_request).pack(side="left", padx=8)
        ctk.CTkButton(top_frame, text="Clear", fg_color="gray", command=self.clear_fields).pack(side="left", padx=5)
        ctk.CTkButton(top_frame, text="🔄 Refresh", fg_color="#ff5e5e", command=self.refresh_app).pack(side="right", padx=5)

        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=5, pady=5)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=3)  # Left side bigger
        main_frame.grid_columnconfigure(1, weight=1)  # Right side smaller
        left_frame = ctk.CTkFrame(main_frame)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0,5))
        # Middle frame inside left frame for headers/body/output
        middle_frame = ctk.CTkFrame(left_frame)
        middle_frame.pack(fill="both", expand=True)
        # Header
        ctk.CTkLabel(middle_frame, text="Headers (JSON):",font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, sticky="w", padx=5)
        self.headers_text = ctk.CTkTextbox(middle_frame,corner_radius=15,border_width=2,border_color="#888888", height=150, width=400)
        self.headers_text.grid(row=1, column=0, padx=5, pady=5)
        # Body
        ctk.CTkLabel(middle_frame, text="Body (JSON/Text):",font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=1, sticky="w", padx=5)
        self.body_text = ctk.CTkTextbox(middle_frame,corner_radius=15,border_width=2,border_color="#888888" ,height=150, width=400)
        self.body_text.grid(row=1, column=1, padx=5, pady=5)
        # Output
        ctk.CTkLabel(middle_frame, text="Output:",font=ctk.CTkFont(size=16, weight="bold")).grid(row=2, column=0, columnspan=1, sticky="w", padx=5)
        self.output_text = ctk.CTkTextbox(middle_frame,corner_radius=15,border_width=2,border_color="#888888", height=250, width=820)
        self.output_text.grid(row=3, column=0, columnspan=2, padx=5, pady=5)
        self.output_text.configure(state="disabled")
        save=ctk.CTkButton(middle_frame, text="💾 Save History", fg_color="#28a745", command=self.save_history)
        save.grid(row=4,column=0,padx=(15,5), pady=10, sticky="w")
        ctk.CTkButton(middle_frame, text="📜 View History", fg_color="#ffc107", text_color="black", command=self.view_history).grid(row=4,column=1)
        ctk.CTkButton(middle_frame, text="⬇ Export Response", fg_color="#17a2b8", command=self.export_output).grid(row=5,column=0, columnspan=2, padx=50, pady=50)
        #History
        right_frame = ctk.CTkFrame(main_frame,corner_radius=15,border_width=2,border_color="#888888")
        right_frame.grid(row=0, column=1, sticky="nsew",padx=(5,0))
        ctk.CTkLabel(right_frame, text="History:",font=ctk.CTkFont(size=16, weight="bold") ).pack(anchor="w", padx=5, pady=(0,5))
        self.history_box = ctk.CTkTextbox(right_frame,width=300,height=400,corner_radius=10,fg_color="#ffffff",border_width=1,border_color="#888888",text_color="#000000",font=ctk.CTkFont(size=12))
        self.history_box.pack(fill="both", expand=True, padx=10, pady=10)
        self.history_box.configure(state="disabled")
        ctk.CTkButton(right_frame, text="🗑 Clear History", fg_color="#dc3545", command=self.clear_history).pack(side="left", padx=5)

    # --- Refresh App ---
    def refresh_app(self):
        self.destroy()
        os.execl(sys.executable, sys.executable, *sys.argv)
    
 
    # --- Send Request ---
    def send_request(self):
        url = self.url_entry.get().strip()
        method = self.method_var.get()
        headers = self.parse_json_input(self.headers_text.get("1.0", "end"))
        body = self.body_text.get("1.0", "end").strip()

        if not url:
            messagebox.showwarning("Enter Url","enter")
            return

        start_time = time.time()
        try:
            if method == "GET":
                output = requests.get(url, headers=headers)
            elif method == "POST":
                output = requests.post(url, headers=headers, data=body)
            elif method == "PUT":
                output = requests.put(url, headers=headers, data=body)
            elif method == "DELETE":
                output = requests.delete(url, headers=headers)
            else:
                messagebox.showerror("Invalid Method", "Unsupported HTTP method.")
                return

            elapsed_time = round((time.time() - start_time) * 1000, 2)
            formatted_output = (
                f"Status: {output.status_code}\n"
                f"Time: {elapsed_time} ms\n"
                f"Headers:\n{json.dumps(dict(output.headers), indent=2)}\n\n"
                f"Body:\n{self.pretty_json(output.text)}"
            )

            self.output_text.configure(state="normal")   # Enable writing
            self.output_text.delete("1.0", "end")
            self.output_text.insert("end", formatted_output)
            self.output_text.configure(state="disabled") # Lock again

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --- Helpers ---
    def parse_json_input(self, text):
        if not text.strip():
            return {}
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            messagebox.showwarning("Invalid JSON", "Headers must be valid JSON.")
            return {}

    def pretty_json(self, text):
        try:
            parsed = json.loads(text)
            return json.dumps(parsed, indent=2)
        except:
            return text

    # --- Save Request History ---
    def save_history(self):
        os.makedirs("data", exist_ok=True)
        file_path = "data/history.json"

        record = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "url": self.url_entry.get(),
            "method": self.method_var.get(),
            "headers": self.headers_text.get("1.0", "end").strip(),
            "body": self.body_text.get("1.0", "end").strip(),
            "output": self.output_text.get("1.0", "end").strip()
        }

        try:
            if os.path.exists(file_path):
                with open(file_path, "r") as f:
                    history = json.load(f)
            else:
                history = []

            history.append(record)
            with open(file_path, "w") as f:
                json.dump(history, f, indent=2)

            messagebox.showinfo("Success", "History saved successfully!")

        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    # --- View History ---
    def view_history(self):
        file_path = "data/history.json"
        if not os.path.exists(file_path):
            messagebox.showinfo("No History", "No request history found.")
            return

        with open(file_path, "r") as f:
            history = json.load(f)

        self.history_box.configure(state="normal")
        self.history_box.delete("1.0", "end")  # Clear previous entries
        for entry in history:
            self.history_box.insert(
                "end", f"[{entry['time']}] {entry['method']} → {entry['url']}\n"
            )
        self.history_box.configure(state="disabled")  # Make read-only
    # --- Clear History ---
    def clear_history(self):
        file_path = "data/history.json"
        if os.path.exists(file_path):
            os.remove(file_path)  # delete the history file
            messagebox.showinfo("History Cleared", "All request history has been cleared!")
        else:
            messagebox.showinfo("No History", "No history file found.")


    
    # --- Export Response ---
    def export_output(self):
        output_text = self.output_text.get("1.0", "end").strip()
        if not output_text:
            messagebox.showwarning( "No output to export.")
            return
        with open("output.txt", "w", encoding="utf-8") as f:
            f.write(output_text)
        messagebox.showinfo("Exported", "Response exported to output.txt")

    # --- Clear ---
    def clear_fields(self):
        self.url_var.set("")
        self.headers_text.delete("1.0", "end")
        self.body_text.delete("1.0", "end")
        self.output_text.configure(state="normal")
        self.output_text.delete("1.0", "end")
        self.output_text.configure(state="disabled")