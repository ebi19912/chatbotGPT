import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import scrolledtext
import threading
import speech_recognition as sr
import google.generativeai as genai

# جایگزین کنید با API Key خود
genai.configure(api_key='API Key')

class ChatBotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("چت بات صوتی با Gemini")
        self.root.geometry("600x500")

        self.default_font = ("Tahoma", 12)
        self.error_font = ("Tahoma", 10)

        self.create_widgets()
        self.setup_layout()

    def create_widgets(self):
        self.status_label = tk.Label(self.root, text="آماده", font=self.default_font)
        
        self.record_button = tk.Button(
            self.root,
            text="ضبط صدا",
            font=self.default_font,
            command=self.start_voice_thread
        )
        
        self.recognized_frame = ttk.LabelFrame(self.root, text="متن تشخیص داده شده:")
        self.recognized_text_area = scrolledtext.ScrolledText(
            self.recognized_frame,
            height=5,
            font=self.error_font,
            wrap=tk.WORD,
            state='normal'
        )
        
        self.response_frame = ttk.LabelFrame(self.root, text="پاسخ Gemini:")
        self.response_text_area = scrolledtext.ScrolledText(
            self.response_frame,
            height=10,
            font=self.error_font,
            wrap=tk.WORD,
            state='normal'
        )

    def setup_layout(self):
        self.status_label.pack(pady=10)
        self.record_button.pack(pady=10)
        
        self.recognized_frame.pack(padx=10, pady=5, fill=tk.X)
        self.recognized_text_area.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)
        
        self.response_frame.pack(padx=10, pady=5, fill=tk.X)
        self.response_text_area.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)

    def start_voice_thread(self):
        threading.Thread(target=self.process_voice_command, daemon=True).start()

    def process_voice_command(self):
        self.update_status("در حال ضبط صدا...", "blue")
        self.toggle_record_button(False)

        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=15)
        except Exception as e:
            self.show_error(f"خطا در دسترسی به میکروفون:\n{str(e)}")
            self.toggle_record_button(True)
            return

        try:
            self.update_status("در حال تبدیل صدا به متن...", "blue")
            recognized_text = recognizer.recognize_google(audio, language="fa-IR")
            self.update_text_area(self.recognized_text_area, recognized_text)
        except Exception as e:
            self.show_error(f"خطا در تشخیص گفتار:\n{str(e)}")
            self.toggle_record_button(True)
            return

        try:
            self.update_status("در حال دریافت پاسخ از Gemini...", "blue")
            response = self.get_gemini_response(recognized_text)
            self.update_text_area(self.response_text_area, response)
            self.update_status("پاسخ دریافت شد", "green", 3000)
        except Exception as e:
            self.show_error(f"خطا در ارتباط با Gemini:\n{str(e)}")
        finally:
            self.toggle_record_button(True)

    def get_gemini_response(self, prompt):
        try:
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(prompt)
            return response.text
        except ValueError as e:
            if 'API key' in str(e):
                raise Exception("کلید API نامعتبر است یا تنظیم نشده است")
            raise Exception(f"خطای Gemini: {str(e)}")
        except Exception as e:
            raise Exception(f"خطای سیستمی: {str(e)}")

    def show_error(self, message):
        error_window = tk.Toplevel(self.root)
        error_window.title("خطا")
        error_window.geometry("450x250")
        
        tk.Label(
            error_window,
            text=message,
            font=self.error_font,
            wraplength=400,
            justify="right"
        ).pack(pady=20, padx=10)
        
        btn_frame = tk.Frame(error_window)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame,
            text="کپی خطا",
            command=lambda: self.copy_to_clipboard(message)
        ).pack(side=tk.LEFT, padx=15)
        
        ttk.Button(
            btn_frame,
            text="بستن",
            command=error_window.destroy
        ).pack(side=tk.RIGHT, padx=15)

    def copy_to_clipboard(self, text):
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.update_status("متن خطا کپی شد", "green", 2000)

    def update_text_area(self, text_area, content):
        text_area.config(state='normal')
        text_area.delete('1.0', tk.END)
        text_area.insert(tk.END, content)
        text_area.config(state='disabled')
        text_area.see(tk.END)

    def toggle_record_button(self, state):
        self.record_button.config(state=tk.NORMAL if state else tk.DISABLED)

    def update_status(self, message, color="black", timeout=None):
        self.status_label.config(text=message, fg=color)
        if timeout:
            self.root.after(timeout, lambda: self.status_label.config(text="آماده", fg="black"))

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatBotApp(root)
    root.mainloop()