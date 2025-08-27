import tkinter as tk
from tkinter import messagebox, ttk
import os
from PIL import Image, ImageTk
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from register import StudentRegistrationGUI as Script1
from compare import FaceRecognitionApp as Script2
from crop import FaceCropperGUI as Script3
from viewAttendance import StudentAttendanceView as Script4

class FolderHandler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
        
    def on_created(self, event):
        if not event.is_directory:
            self.callback()
            
    def on_deleted(self, event):
        if not event.is_directory:
            self.callback()
            
    def on_modified(self, event):
        if not event.is_directory:
            self.callback()

class MainApplication:
    def __init__(self, master):
        self.master = master
        master.title("Ирц бүртгэлийн систем")
        master.geometry("800x700")
        
        # Set theme and colors
        self.bg_color = "#f0f0f0"
        self.accent_color = "#2196F3"
        self.button_hover_color = "#1976D2"
        self.master.configure(bg=self.bg_color)
        
        # Create main container
        self.main_container = tk.Frame(master, bg=self.bg_color)
        self.main_container.pack(padx=20, pady=20, fill="both", expand=True)
        
        # Header
        self.header_frame = tk.Frame(self.main_container, bg=self.bg_color)
        self.header_frame.pack(fill="x", pady=(0, 20))
        
        self.title_label = tk.Label(
            self.header_frame,
            text="Оюутан Ирц Бүртгэлийн Систем",
            font=("Arial", 24, "bold"),
            bg=self.bg_color,
            fg="#333333"
        )
        self.title_label.pack()
        
        # Create buttons frame
        self.buttons_frame = tk.Frame(self.main_container, bg=self.bg_color)
        self.buttons_frame.pack(fill="x", pady=20)
        
        # Create buttons with fixed widths and pack instead of grid
        self.create_button(
            self.buttons_frame, 
            "👤 Оюутан бүртгэх",
            self.run_script1
        ).pack(side=tk.LEFT, expand=True, padx=5)
        
        self.create_button(
            self.buttons_frame,
            "🔄 Харьцуулалт эхлүүлэх",
            self.run_script2
        ).pack(side=tk.LEFT, expand=True, padx=5)
        
        self.create_button(
            self.buttons_frame,
            "📷 Зураг оруулах",
            self.run_script3
        ).pack(side=tk.LEFT, expand=True, padx=5)
        
        self.create_button(
            self.buttons_frame,
            "📋 Ирцийн жагсаалт",
            self.run_script4
        ).pack(side=tk.LEFT, expand=True, padx=5)
        
        # Refresh section
        self.refresh_frame = tk.Frame(self.main_container, bg=self.bg_color)
        self.refresh_frame.pack(fill="x", pady=10)
        
        self.refresh_button = self.create_button(
            self.refresh_frame,
            "🔄 Зургийг шинэчлэх",
            self.load_cropped_faces,
            is_small=True
        )
        self.refresh_button.pack(side="right")
        
        # Cropped Faces Section
        self.faces_section = tk.LabelFrame(
            self.main_container,
            text="Боловсруулсан зургууд",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg="#333333"
        )
        self.faces_section.pack(fill="both", expand=True, pady=10)
        
        # Create canvas with custom scrollbar
        self.canvas = tk.Canvas(
            self.faces_section,
            bg="white",
            highlightthickness=0,
            height=300
        )
        self.scrollbar = ttk.Scrollbar(
            self.faces_section,
            orient="horizontal",
            command=self.canvas.xview
        )
        
        self.canvas.configure(xscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        
        # Container for face images
        self.faces_container = tk.Frame(self.canvas, bg="white")
        self.canvas.create_window((0, 0), window=self.faces_container, anchor="nw")
        
        # Set up folder monitoring
        self.setup_folder_monitoring()
        
        # Initial load of images
        self.load_cropped_faces()
        
        # Configure canvas scrolling
        self.faces_container.bind("<Configure>", self.on_frame_configure)
        
        # Bind window closing event
        self.master.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_button(self, parent, text, command, is_small=False):
        """Create a custom styled button"""
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Arial", 10 if is_small else 12),
            bg=self.accent_color,
            fg="white",
            relief="flat",
            padx=15,
            pady=8 if is_small else 12,
            cursor="hand2",
            width=20 if not is_small else 15
        )
        
        # Hover effects
        btn.bind("<Enter>", lambda e: btn.configure(bg=self.button_hover_color))
        btn.bind("<Leave>", lambda e: btn.configure(bg=self.accent_color))
        
        return btn

    def on_frame_configure(self, event=None):
        """Reset the scroll region to encompass the inner frame"""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def setup_folder_monitoring(self):
        self.observer = Observer()
        event_handler = FolderHandler(self.load_cropped_faces)
        
        cropped_dir = "cropped_faces"
        if not os.path.exists(cropped_dir):
            os.makedirs(cropped_dir)
            
        self.observer.schedule(event_handler, cropped_dir, recursive=False)
        self.observer.start()

    def load_cropped_faces(self):
        # Add a small delay to prevent multiple refreshes
        self.master.after(100, self._load_cropped_faces)

    def _load_cropped_faces(self):
        cropped_dir = "cropped_faces"
        
        # Clear previous images
        for widget in self.faces_container.winfo_children():
            widget.destroy()

        if not os.path.exists(cropped_dir):
            self.show_no_images_message()
            return

        image_files = [f for f in os.listdir(cropped_dir) 
                      if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]
        
        if not image_files:
            self.show_no_images_message()
            return

        # Display images
        for filename in image_files:
            self.add_image_card(cropped_dir, filename)
                
        # Update canvas scroll region
        self.faces_container.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def show_no_images_message(self):
        """Display a message when no images are found"""
        msg = tk.Label(
            self.faces_container,
            text="Одоогоор зураг байхгүй байна",
            font=("Arial", 11),
            fg="#666666",
            bg="white",
            pady=20
        )
        msg.pack()

    def add_image_card(self, cropped_dir, filename):
        """Create a card-style container for each image"""
        # Card container
        card = tk.Frame(
            self.faces_container,
            bg="white",
            relief="solid",
            borderwidth=1
        )
        card.pack(side=tk.LEFT, padx=10, pady=10)
        
        try:
            # Load and display image
            image_path = os.path.join(cropped_dir, filename)
            img = Image.open(image_path)
            img.thumbnail((120, 120))
            photo = ImageTk.PhotoImage(img)
            
            img_label = tk.Label(
                card,
                image=photo,
                bg="white",
                borderwidth=0
            )
            img_label.image = photo
            img_label.pack(padx=5, pady=5)
            
            # Add filename label
            name_label = tk.Label(
                card,
                text=filename[:20] + "..." if len(filename) > 20 else filename,
                font=("Arial", 9),
                bg="white",
                fg="#666666"
            )
            name_label.pack(padx=5, pady=(0, 5))
            
        except Exception as e:
            print(f"Error loading {filename}: {e}")

    def on_closing(self):
        self.observer.stop()
        self.observer.join()
        self.master.destroy()

    def run_script1(self):
        try:
            script1_window = tk.Toplevel(self.master)
            Script1(script1_window)
        except Exception as e:
            messagebox.showerror("Error", f"Оюутан бүртгэх үед алдаа гарлаа: {str(e)}")

    def run_script2(self):
        try:
            script2_window = tk.Toplevel(self.master)
            Script2(script2_window)
        except Exception as e:
            messagebox.showerror("Error", f"Харьцуулалт эхлүүлэх үед алдаа гарлаа: {str(e)}")
            
    def run_script3(self):
        try:
            script3_window = tk.Toplevel(self.master)
            Script3(script3_window)
        except Exception as e:
            messagebox.showerror("Error", f"Зураг оруулах үед алдаа гарлаа: {str(e)}")
            
    def run_script4(self):
        try:
            script4_window = tk.Toplevel(self.master)
            Script4(script4_window)
        except Exception as e:
            messagebox.showerror("Error", f"Ирцийн жагсаалт үзэх үед алдаа гарлаа: {str(e)}")

def main():
    root = tk.Tk()
    app = MainApplication(root)
    root.mainloop()

if __name__ == "__main__":
    main()
