import customtkinter as ctk
import speech_recognition as sr
import pyttsx3
import pywhatkit
import wikipedia
import os
import shutil
import webbrowser
import psutil
import threading
import datetime
import cv2
import pyperclip
import screen_brightness_control as sbc
import PyPDF2
import speedtest
import time
import pyautogui
import requests
import xml.etree.ElementTree as ET
import ctypes
import re
from PIL import Image
import smtplib
from email.message import EmailMessage
import pyjokes

# --- CONFIGURATION ---
ASSISTANT_NAME = "Loki"
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# --- CONTACTS CONFIGURATION ---
CONTACTS = {
    "mom": "+919876543210", 
    "dad": "+919876543211",
    "myself": "+919845859289",
    "sister": "+919141314821"
}

# --- EMAIL CONFIGURATION ---
MY_EMAIL = "vishwasvhiremath@gmail.com"      # <--- PUT YOUR EMAIL HERE
MY_PASSWORD = "lhdy xnlg idka jyqo"      # <--- PUT YOUR 16-CHAR APP PASSWORD HERE

EMAIL_CONTACTS = {
    "mom": "mom_email@gmail.com",
    "dad": "dad_email@gmail.com", 
    "sister": "svhiremath154@gmail.com",
    "myself": "vvhiremath07@gmail.com"
}

class VoiceAssistantGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"{ASSISTANT_NAME} - Final Year Project")
        self.geometry("850x650") 
        self.resizable(False, False)
        
        try:
            bg_image = ctk.CTkImage(Image.open("background.jpg"), size=(850, 650))
            bg_label = ctk.CTkLabel(self, image=bg_image, text="")
            bg_label.place(x=0, y=0) 
        except: pass

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        
        self.status_label = ctk.CTkLabel(self.header_frame, text="Initializing...", font=("Roboto Medium", 16), text_color="#00E5FF")
        self.status_label.pack(side="left")
        
        self.cpu_label = ctk.CTkLabel(self.header_frame, text="CPU: 0% | RAM: 0%", font=("Roboto", 12), text_color="white")
        self.cpu_label.pack(side="right")

        self.chat_history = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.chat_history.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")

        self.btn_mic = ctk.CTkButton(self, text="🎙️", font=("Arial", 40), width=80, height=80, corner_radius=40,
                                     fg_color="#333333", hover_color="#444444", command=self.toggle_listening,
                                     border_width=2, border_color="#00E5FF")
        self.btn_mic.grid(row=2, column=0, pady=20)

        self.is_active = True 
        self.update_system_stats()
        threading.Thread(target=self.startup_sequence).start()

    def startup_sequence(self):
        time.sleep(1)
        hour = int(datetime.datetime.now().hour)
        greeting = "Good Morning" if hour < 12 else "Good Afternoon" if hour < 18 else "Good Evening"
        self.speak(f"{greeting}. I am Loki.")
        threading.Thread(target=self.continuous_listen_loop, daemon=True).start()

    # --- HELPERS ---
    def clean_text_for_speech(self, text):
        text = re.sub(r'\[.*?\]', '', text)
        text = re.sub(r'[+=*_^#@{}<>|~]', '', text)
        return text

    def format_text_paragraph(self, text):
        sentences = text.split('. ')
        formatted_text = ""
        count = 0
        for s in sentences:
            formatted_text += s + ". "
            count += 1
            if count % 3 == 0: formatted_text += "\n\n"
        return formatted_text

    # --- INTERRUPTIBLE SPEAKING METHOD ---
    def speak_interruptible(self, long_text):
        sentences = long_text.split('.')
        recognizer = sr.Recognizer()
        
        for sentence in sentences:
            if not sentence.strip(): continue
            
            # 1. Loki speaks the sentence
            self.speak(sentence.strip()) 
            
            # 2. Update GUI so you know EXACTLY when to speak
            self.status_label.configure(text="Listening for Pause...", text_color="#FFA500")
            
            # 3. Open microphone to listen
            with sr.Microphone() as source:
                # Let Python figure out the background noise instead of forcing a high threshold
                recognizer.adjust_for_ambient_noise(source, duration=0.2)
                try:
                    # Give a 2.5 second window to say pause
                    audio = recognizer.listen(source, timeout=2.5, phrase_time_limit=3.0)
                    command = recognizer.recognize_google(audio).lower()
                    print(f"Heard during pause: {command}") # Helps you debug in the terminal!
                    
                    if "stop" in command or "pause" in command or "wait" in command:
                        self.speak("Paused reading.")
                        return  
                except sr.WaitTimeoutError:
                    pass # You didn't say anything, continue reading
                except sr.UnknownValueError:
                    pass # Heard a noise but couldn't understand the word
                except Exception as e:
                    print(f"Interrupt error: {e}")
                    
        self.status_label.configure(text="Listening...", text_color="#FF5252")

    def add_chat_bubble(self, message, is_user=False):
        color = "#007AFF" if is_user else "#2b2b2b"
        anchor = "e" if is_user else "w"
        bubble = ctk.CTkFrame(self.chat_history, fg_color=color, corner_radius=15)
        bubble.pack(anchor=anchor, pady=5, padx=10, fill="none")
        label = ctk.CTkLabel(bubble, text=message, font=("Roboto", 14), text_color="white", wraplength=400, justify="left")
        label.pack(padx=15, pady=10)
        self.after(10, self._scroll_to_bottom)

    def _scroll_to_bottom(self):
        try: self.chat_history._parent_canvas.yview_moveto(1.0)
        except: pass

    def toggle_listening(self):
        if self.is_active:
            self.is_active = False
            self.btn_mic.configure(fg_color="#333333", border_color="gray")
            self.status_label.configure(text="Paused.", text_color="gray")
        else:
            self.is_active = True
            self.btn_mic.configure(fg_color="#FF5252", border_color="#FF5252")
            self.status_label.configure(text="Listening...", text_color="#FF5252")

    def speak(self, text):
        self.add_chat_bubble(text, is_user=False)
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            engine.setProperty('voice', voices[0].id) 
            engine.setProperty('rate', 160)
            engine.say(text)
            engine.runAndWait()
        except: pass

    def update_system_stats(self):
        try:
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            self.cpu_label.configure(text=f"CPU: {cpu}% | RAM: {ram}%")
        except: pass
        self.after(2000, self.update_system_stats)

    def get_active_window_title(self):
        try:
            hwnd = ctypes.windll.user32.GetForegroundWindow()
            length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
            buff = ctypes.create_unicode_buffer(length + 1)
            ctypes.windll.user32.GetWindowTextW(hwnd, buff, length + 1)
            return buff.value.lower()
        except: return ""

    def continuous_listen_loop(self):
        recognizer = sr.Recognizer()
        while True:
            if "notepad" in self.get_active_window_title():
                self.write_in_notepad(manual_start=False)
                continue

            if not self.is_active:
                time.sleep(0.5); continue

            self.status_label.configure(text="Listening...", text_color="#FF5252")
            self.btn_mic.configure(fg_color="#FF5252", border_color="#FF5252") 
            
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                try:
                    audio = recognizer.listen(source, timeout=2, phrase_time_limit=5)
                    if "notepad" in self.get_active_window_title():
                        self.write_in_notepad(manual_start=False); continue
                    if not self.is_active: continue

                    self.status_label.configure(text="Processing...", text_color="#00E5FF")
                    self.btn_mic.configure(fg_color="#1F6AA5", border_color="#1F6AA5") 
                    
                    command = recognizer.recognize_google(audio).lower()
                    self.add_chat_bubble(command, is_user=True)
                    self.execute_command(command)
                except: pass
            time.sleep(0.5)

    # --- DICTATION MODE ---
    def write_in_notepad(self, manual_start=False):
        if not manual_start:
            self.speak("Notepad Detected. Dictation Mode ON.")
        
        self.btn_mic.configure(fg_color="#1F6AA5", border_color="#1F6AA5") 
        recognizer = sr.Recognizer()
        last_search_result = "" 
        
        while True:
            if "notepad" not in self.get_active_window_title():
                self.speak("Notepad inactive. Stopping dictation.")
                break

            self.status_label.configure(text="Dictating...", text_color="#00E5FF")

            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                try:
                    audio = recognizer.listen(source, timeout=2, phrase_time_limit=10)
                    text = recognizer.recognize_google(audio).lower()
                    
                    if "search about" in text or "search for" in text:
                        topic = text.replace("search about", "").replace("search for", "").strip()
                        self.speak(f"Searching for {topic}...")
                        try:
                            search_results = wikipedia.search(topic)
                            if len(search_results) > 0:
                                best_match = search_results[0]
                                summary = wikipedia.summary(best_match, sentences=6, auto_suggest=False)
                                
                                formatted = self.format_text_paragraph(summary)
                                last_search_result = formatted
                                pyautogui.press('enter'); pyautogui.press('enter')
                                pyperclip.copy(formatted)
                                pyautogui.hotkey('ctrl', 'v')
                                pyautogui.press('enter'); pyautogui.press('enter')

                                clean_read = self.clean_text_for_speech(summary)
                                self.speak("Reading now. Say Pause to stop.")
                                self.speak_interruptible(clean_read)
                            else: self.speak("No results.")
                        except: self.speak("Could not fetch info.")
                        continue

                    elif "paste again" in text:
                        if last_search_result:
                            pyautogui.press('enter'); pyperclip.copy(last_search_result); pyautogui.hotkey('ctrl', 'v'); pyautogui.press('enter')
                        continue
                    elif "stop writing" in text:
                        self.speak("Stopping dictation.")
                        break
                    else:
                        pyautogui.write(text + " ") 
                except: pass
        self.status_label.configure(text="Listening...", text_color="#FF5252")

    # --- COMMAND EXECUTION ---
    def execute_command(self, command):
        if "shutdown" in command or "restart" in command or "sleep" in command or "lock" in command:
            self.system_control(command)
        
        elif "time" in command or "date" in command or "day" in command:
            self.tell_time_date(command)
            
        elif "screenshot" in command:
            self.take_screenshot()
            
        elif "take a photo" in command or "secure the system" in command:
            self.speak("Activating camera. Taking a photo in 3, 2, 1.")
            try:
                cap = cv2.VideoCapture(0)
                time.sleep(1) 
                ret, frame = cap.read()
                
                if ret:
                    cv2.imwrite("webcam_photo.jpg", frame)
                    self.speak("Photo captured and saved successfully.")
                else:
                    self.speak("Failed to grab a frame from the camera.")
                
                cap.release()
            except Exception as e:
                print(e)
                self.speak("I could not access the webcam.")

        elif "battery" in command:
            self.battery_status()

        elif "joke" in command:
            self.tell_joke()

        elif "news" in command: self.get_news()
        
        elif "play" in command: 
            self.play_music_on_youtube(command)
        
        elif "whatsapp" in command or "send message" in command: 
            self.send_whatsapp(command)
        
        elif "send email" in command or "send mail" in command:
            self.send_email_function(command)

        elif "read pdf" in command or "read book" in command or "read" in command:
            self.read_pdf_function(command)
        
        elif "clean" in command and "download" in command: self.organize_downloads()
        
        elif "open" in command:
            if "notepad" in command:
                self.speak("Opening Notepad...")
                os.system("start notepad")
                time.sleep(1)
                self.write_in_notepad(manual_start=True)
            elif "whatsapp" in command:
                self.speak("Opening WhatsApp Web.")
                webbrowser.open("https://web.whatsapp.com")
            elif "download" in command: os.startfile(os.path.join(os.path.expanduser("~"), "Downloads"))
            elif "document" in command: os.startfile(os.path.join(os.path.expanduser("~"), "Documents"))
            elif "picture" in command or "photo" in command: os.startfile(os.path.join(os.path.expanduser("~"), "Pictures"))
            elif "video" in command: os.startfile(os.path.join(os.path.expanduser("~"), "Videos"))
            elif "music" in command: os.startfile(os.path.join(os.path.expanduser("~"), "Music"))
            elif "desktop" in command: os.startfile(os.path.join(os.path.expanduser("~"), "Desktop"))
            elif "recycle bin" in command: os.system("start shell:RecycleBinFolder")
            elif "google" in command: 
                q = command.replace("google", "").replace("search", "").replace("open", "").strip()
                self.speak(f"Searching {q}")
                webbrowser.open(f"https://www.google.com/search?q={q}")
            elif "youtube" in command: webbrowser.open("https://www.youtube.com")
            elif "chatgpt" in command: webbrowser.open("https://chatgpt.com/")
            elif "vs code" in command: os.system("code")
            elif "calculator" in command: os.system("calc")
            elif "camera" in command: os.system("start microsoft.windows.camera:")
            else: 
                # --- SMART FILENAME EXTRACTOR ---
                raw_name = command.replace("open", "").strip()
                
                filler_words = [
                    " file", " document", " word document", " ppt", 
                    " presentation", " excel sheet", " excel", " sheet", 
                    " photo", " image", " picture", " pdf"
                ]
                
                for word in filler_words:
                    raw_name = raw_name.replace(word, "")
                    
                final_search_name = raw_name.strip()
                self.open_specific_file(final_search_name)
            
        elif "exit" in command: self.speak("Goodbye!"); self.quit()
        else: self.speak("Searching Google."); webbrowser.open(f"https://www.google.com/search?q={command}")

    # --- UTILS & FEATURES ---

    def battery_status(self):
        try:
            battery = psutil.sensors_battery()
            percent = battery.percent
            charging = "charging" if battery.power_plugged else "not charging"
            self.speak(f"Battery is at {percent} percent and is {charging}.")
        except Exception:
            self.speak("I cannot determine the battery status.")

    def tell_joke(self):
        try:
            joke = pyjokes.get_joke()
            self.speak(joke)
        except:
            self.speak("I couldn't think of a joke right now.")

    def play_music_on_youtube(self, command):
        song = command.replace('play', '').strip()
        if song:
            self.speak(f"Playing {song} on YouTube")
            pywhatkit.playonyt(song)
        else:
            self.speak("What song should I play?")

    def tell_time_date(self, command):
        now = datetime.datetime.now()
        if "time" in command:
            current_time = now.strftime("%I:%M %p")
            self.speak(f"The time is {current_time}")
        elif "date" in command:
            current_date = now.strftime("%B %d, %Y")
            self.speak(f"Today's date is {current_date}")
        elif "day" in command:
            current_day = now.strftime("%A")
            self.speak(f"Today is {current_day}")

    def take_screenshot(self):
        self.speak("Taking screenshot in 3 seconds.")
        time.sleep(3)
        folder_path = os.path.join(os.path.expanduser("~"), "Pictures", "Loki_Screenshots")
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = os.path.join(folder_path, f"Screenshot_{timestamp}.png")
        pyautogui.screenshot().save(filename)
        self.speak("Screenshot saved.")
        os.startfile(filename)

    def system_control(self, command):
        if "shutdown" in command: os.system("shutdown /s /t 5")
        elif "lock" in command: os.system("rundll32.exe user32.dll,LockWorkStation")
    
    def get_news(self):
        try:
            root = ET.fromstring(requests.get("https://news.google.com/rss").content)
            for i, item in enumerate(root.findall('./channel/item')[:3]): self.speak(f"{i+1}: {item.find('title').text}")
        except: pass
    
    def send_whatsapp(self, command):
        found_contact = None
        for contact_name in CONTACTS:
            if contact_name in command:
                found_contact = contact_name
                break
        
        if found_contact:
            phone_number = CONTACTS[found_contact]
            self.speak(f"What should I say to {found_contact}?")
            recognizer = sr.Recognizer()
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source)
                try:
                    self.status_label.configure(text="Listening for message...", text_color="#FF5252")
                    audio = recognizer.listen(source, timeout=8)
                    message = recognizer.recognize_google(audio)
                    self.speak(f"Sending message: {message}")
                    pywhatkit.sendwhatmsg_instantly(phone_number, message, 25, False) # <--- UPDATED LINE
                    self.speak("Message scheduled.")
                except sr.UnknownValueError:
                    self.speak("I didn't hear a message. Please try again.")
                except Exception as e:
                    print(e)
                    self.speak("Something went wrong with WhatsApp.")
        else:
            self.speak("I couldn't find that contact.")

    def send_email_function(self, command):
        found_contact = None
        for contact_name in EMAIL_CONTACTS:
            if contact_name in command:
                found_contact = contact_name
                break

        if found_contact:
            receiver_email = EMAIL_CONTACTS[found_contact]
            self.speak(f"Found {found_contact}. What is the subject?")
            recognizer = sr.Recognizer()
            try:
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source)
                    self.status_label.configure(text="Listening for Subject...", text_color="#FF5252")
                    audio = recognizer.listen(source, timeout=5)
                    subject = recognizer.recognize_google(audio)
                
                self.speak(f"Subject is {subject}. What is the message?")
                with sr.Microphone() as source:
                    recognizer.adjust_for_ambient_noise(source)
                    self.status_label.configure(text="Listening for Message...", text_color="#FF5252")
                    audio = recognizer.listen(source, timeout=8)
                    message = recognizer.recognize_google(audio)

                self.speak(f"Sending email to {found_contact}...")
                msg = EmailMessage()
                msg['Subject'] = subject
                msg['From'] = MY_EMAIL
                msg['To'] = receiver_email
                msg.set_content(message)

                with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                    smtp.login(MY_EMAIL, MY_PASSWORD)
                    smtp.send_message(msg)
                self.speak("Email sent successfully.")
            except smtplib.SMTPAuthenticationError:
                self.speak("Authentication failed. Check your App Password.")
            except Exception as e:
                print(e)
                self.speak("I could not send the email.")
        else:
            self.speak("I couldn't find that email contact.")

    # --- DEEP SEARCH PDF METHOD ---
    def read_pdf_function(self, command):
        book_name = command.replace("read pdf", "").replace("read book", "").replace("read", "").strip()
        if not book_name:
            self.speak("Which book should I read?")
            return

        self.speak(f"Searching for {book_name} in your folders. Please wait a moment...")
        user_profile = os.path.expanduser("~")
        
        search_paths = [
            os.path.join(user_profile, "Desktop"),
            os.path.join(user_profile, "Documents"),
            os.path.join(user_profile, "Downloads"),
            os.path.join(user_profile, "OneDrive")
        ]
        
        found_file = None
        for base_folder in search_paths:
            if os.path.exists(base_folder):
                for root, dirs, files in os.walk(base_folder):
                    for file in files:
                        if file.lower().endswith(".pdf") and book_name in file.lower():
                            found_file = os.path.join(root, file)
                            break 
                    if found_file: break 
            if found_file: break 
        
        if found_file:
            self.speak(f"Found it. Opening {os.path.basename(found_file)}.")
            try:
                with open(found_file, 'rb') as book:
                    pdf_reader = PyPDF2.PdfReader(book)
                    pages = len(pdf_reader.pages)
                    self.speak(f"This book has {pages} pages. Reading page 1.")
                    page = pdf_reader.pages[0]
                    text = page.extract_text()
                    if text: self.speak_interruptible(text)
                    else: self.speak("This PDF seems to be an image. I cannot read text from it.")
            except Exception as e:
                self.speak("Error reading the file.")
                print(e)
        else:
            self.speak(f"I could not find a PDF named {book_name}.")

    def organize_downloads(self):
        self.speak("Cleaning Downloads...")
        dp = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.exists(dp): return
        fts = { "Images": [".jpg", ".png"], "Docs": [".pdf", ".docx"], "Music": [".mp3"] }
        for f in os.listdir(dp):
            fp = os.path.join(dp, f)
            if os.path.isfile(fp):
                ext = os.path.splitext(f)[1].lower()
                folder = "Others"
                for k,v in fts.items():
                    if ext in v: folder=k; break
                ndp = os.path.join(dp, folder)
                if not os.path.exists(ndp): os.makedirs(ndp)
                try: shutil.move(fp, os.path.join(ndp, f))
                except: pass
        self.speak("Done.")

    # --- DEEP SEARCH OPEN METHOD ---
    def open_specific_file(self, filename):
        self.speak(f"Searching for {filename} in your folders. Please wait...")
        user_profile = os.path.expanduser("~")
        
        search_paths = [
            os.path.join(user_profile, "Desktop"),
            os.path.join(user_profile, "Documents"),
            os.path.join(user_profile, "Downloads"),
            os.path.join(user_profile, "OneDrive")
        ]
        
        for base_folder in search_paths:
            if os.path.exists(base_folder):
                for root, dirs, files in os.walk(base_folder):
                    for file in files:
                        if filename.lower() in file.lower():
                            filepath = os.path.join(root, file)
                            os.startfile(filepath)
                            self.speak(f"Opening {file}")
                            return
        self.speak("File not found.")

if __name__ == "__main__":
    app = VoiceAssistantGUI()
    app.mainloop()