import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import webbrowser
import json
import os
from datetime import datetime
import urllib.parse

try:
    import requests
except ImportError:
    print("Installing required packages...")
    os.system("pip install requests")
    import requests

class EmergencySOSApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🚨 Emergency SOS Alert System")
        self.root.geometry("500x700")
        self.root.configure(bg="#fee2e2")
        
        # Make window always on top initially
        self.root.attributes('-topmost', True)
        
        # Emergency state
        self.countdown_active = False
        self.countdown_value = 3
        self.location = None
        
        # Load or initialize contacts
        self.contacts_file = "emergency_contacts.json"
        self.load_contacts()
        
        # Get location
        self.get_location()
        
        # Setup UI
        self.setup_ui()
        
        # Bind keyboard shortcuts
        self.root.bind('<Escape>', lambda e: self.cancel_emergency())
        self.root.bind('<F1>', lambda e: self.start_emergency())
        
    def load_contacts(self):
        """Load emergency contacts from file"""
        try:
            if os.path.exists(self.contacts_file):
                with open(self.contacts_file, 'r') as f:
                    self.contacts = json.load(f)
            else:
                self.contacts = [
                    {"name": "Police", "number": "100", "email": ""},
                    {"name": "Ambulance", "number": "102", "email": ""},
                    {"name": "Fire", "number": "101", "email": ""},
                    {"name": "Emergency Contact", "number": "", "email": "your@email.com"}
                ]
                self.save_contacts()
        except Exception as e:
            print(f"Error loading contacts: {e}")
            self.contacts = []
    
    def save_contacts(self):
        """Save contacts to file"""
        try:
            with open(self.contacts_file, 'w') as f:
                json.dump(self.contacts, f, indent=2)
        except Exception as e:
            print(f"Error saving contacts: {e}")
    
    def get_location(self):
        """Get user's location using IP geolocation"""
        try:
            response = requests.get('http://ip-api.com/json/', timeout=3)
            if response.status_code == 200:
                data = response.json()
                self.location = {
                    'lat': data.get('lat'),
                    'lon': data.get('lon'),
                    'city': data.get('city'),
                    'country': data.get('country')
                }
        except Exception as e:
            print(f"Could not get location: {e}")
            self.location = None
    
    def setup_ui(self):
        """Setup the user interface"""
        # Header
        header_frame = tk.Frame(self.root, bg="#dc2626", height=80)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        header_frame.pack_propagate(False)
        
        title = tk.Label(
            header_frame,
            text="🚨 EMERGENCY SOS",
            font=("Arial", 24, "bold"),
            bg="#dc2626",
            fg="white"
        )
        title.pack(pady=20)
        
        # Location status
        self.location_label = tk.Label(
            self.root,
            text=self.get_location_text(),
            font=("Arial", 9),
            bg="#d1fae5",
            fg="#065f46",
            pady=10,
            wraplength=450
        )
        self.location_label.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # Emergency button frame
        button_frame = tk.Frame(self.root, bg="#fee2e2")
        button_frame.pack(pady=20)
        
        # Countdown label
        self.countdown_label = tk.Label(
            button_frame,
            text="",
            font=("Arial", 48, "bold"),
            bg="#fee2e2",
            fg="#dc2626"
        )
        
        # Emergency button
        self.emergency_button = tk.Button(
            button_frame,
            text="🚨\nSOS\nEMERGENCY",
            font=("Arial", 20, "bold"),
            bg="#dc2626",
            fg="white",
            width=15,
            height=8,
            command=self.start_emergency,
              cursor="hand2",
            relief=tk.RAISED,
            bd=5
        )
        self.emergency_button.pack()
        
        # Cancel button
        self.cancel_button = tk.Button(
            button_frame,
            text="CANCEL (ESC)",
            font=("Arial", 14, "bold"),
            bg="#6b7280",
            fg="white",
            width=20,
            command=self.cancel_emergency,
            cursor="hand2"
        )
        
        # Instructions
        instruction_text = "Press SOS button or F1 to activate\nPress ESC to cancel"
        tk.Label(
            self.root,
            text=instruction_text,
            font=("Arial", 10),
            bg="#fee2e2",
            fg="#374151"
        ).pack(pady=10)
        
        # Quick actions frame
        actions_frame = tk.LabelFrame(
          self.root,
          text="Quick Actions",
          font=("Arial", 12, "bold"),
          bg="#fee2e2",
          fg="#1f2937",
          padx=10,
          pady=10
        )
        actions_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Quick action buttons
        actions = [
            ("📞 Call Police", lambda: print("Calling Police..."), "#3b82f6"),
            ("💬 Send SMS", lambda: print("Sending SMS..."), "#10b981"),
            ("📧 Send Email", lambda: print("Sending Email..."), "#8b5cf6"),
            ("📤 Share Social", lambda: print("Sharing..."), "#f59e0b")
        ]
        
        btn_frame = tk.Frame(actions_frame, bg="#fee2e2")
        btn_frame.pack()
        
        for i, (text, command, color) in enumerate(actions):
            btn = tk.Button(
                btn_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",  font=("Arial", 10, "bold"),
                width=12,
                height=2,
                cursor="hand2"
            )
            row = i // 2
            col = i % 2
            btn.grid(row=row, column=col, padx=5, pady=5)
        
        # Contacts section
        contacts_frame = tk.LabelFrame(
            self.root,
            text="Emergency Contacts",
            font=("Arial", 12, "bold"),
            bg="#fee2e2",
            fg="#1f2937",
            padx=10,
            pady=10
        )
        contacts_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Add scrollable contacts
        self.contacts_text = scrolledtext.ScrolledText(
            contacts_frame,
            height=6,
            font=("Arial", 9),
            wrap=tk.WORD
        )
        self.contacts_text.pack(fill=tk.BOTH, expand=True)
        self.update_contacts_display()
        
        # Edit contacts button
        tk.Button(
            contacts_frame,
            text="Edit Contacts",
            command=self.edit_contacts,
            bg="#6b7280",
            fg="white",
            font=("Arial", 10, "bold"),
            cursor="hand2"
        ).pack(pady=5)
    
    def get_location_text(self):
        """Get formatted location text"""
        if self.location:
            return f"📍 Location: {self.location.get('city', 'Unknown')}, {self.location.get('country', 'Unknown')}\n" \
                   f"Coordinates: {self.location.get('lat')}, {self.location.get('lon')}"
        return "📍 Location: Unable to determine"
    
    def update_contacts_display(self):
        """Update contacts display"""
        self.contacts_text.delete(1.0, tk.END)
        for i, contact in enumerate(self.contacts, 1):
            self.contacts_text.insert(
                tk.END,
                f"{i}. {contact['name']}: {contact['number']} | {contact['email']}\n"
            )
    
    def start_emergency(self):
        """Start emergency countdown"""
        if self.countdown_active:
            return
        self.countdown_active = True
        self.countdown_value = 3
        
        # Hide emergency button, show countdown and cancel
        self.emergency_button.pack_forget()
        self.countdown_label.pack()
        self.cancel_button.pack(pady=10)
        
        # Start countdown
        self.countdown_timer()
    
    def countdown_timer(self):
        """Countdown timer"""
        if not self.countdown_active:
            return
        
        if self.countdown_value > 0:
            self.countdown_label.config(text=str(self.countdown_value))
            self.countdown_value -= 1
            self.root.after(1000, self.countdown_timer)
        else:
            self.trigger_emergency()
    
    def cancel_emergency(self):
        """Cancel emergency countdown"""
        self.countdown_active = False
        
        # Reset UI
        self.countdown_label.pack_forget()
        self.cancel_button.pack_forget() 
        self.emergency_button.pack()
    
    def trigger_emergency(self):
        """Trigger all emergency alerts"""
        self.countdown_active = False
        
        # Show alert
        messagebox.showwarning(
            "🚨 EMERGENCY ALERT ACTIVATED",
            "Emergency alerts are being sent to all contacts!"
        )
        
        # Reset UI
        self.cancel_emergency()
        
        # Create emergency message
        location_text = ""
        if self.location:
            location_text = f"\nLocation: https://www.google.com/maps?q={self.location['lat']},{self.location['lon']}"
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        emergency_message = f"🚨 EMERGENCY ALERT! 🚨\nI NEED IMMEDIATE HELP!\n{location_text}\nTime: {timestamp}"
        self.log_emergency(emergency_message)
        
        # Trigger all alert methods in separate threads
        threading.Thread(target=self.call_police, daemon=True).start()
        threading.Thread(target=lambda: self.send_sms(emergency_message), daemon=True).start()
        threading.Thread(target=lambda: self.send_email(emergency_message), daemon=True).start()
        threading.Thread(target=lambda: self.share_social(emergency_message), daemon=True).start()
    
        def log_emergency(self, message):
          """Log emergency to file"""
        try:
            with open("emergency_log.txt", "a") as f:
                f.write(f"\n{'='*50}\n")
                f.write(f"{message}\n")
                f.write(f"{'='*50}\n")
        except Exception as e:
            print(f"Error logging emergency: {e}")
    
        def call_police(self):
          """Make emergency call"""
        try:
            police_contact = next((c for c in self.contacts if "police" in c['name'].lower()), None)
            if police_contact and police_contact['number']:
                # Open phone dialer (works on systems with tel: protocol handler)
                webbrowser.open(f"tel:{police_contact['number']}")
            else:
                messagebox.showinfo("Call", "No police contact configured")
        except Exception as e:
            print(f"Error making call: {e}")
    
    def send_sms(self, message=None):
        """Send SMS to all contacts"""
        try:
            msg = message or "Emergency! Need help immediately!"
            
            # Get all phone numbers
            numbers = [c['number'] for c in self.contacts if c['number']]
            
            if numbers:
                # Open SMS app (works on systems with sms: protocol)
                numbers_str = ','.join(numbers)
                webbrowser.open(f"sms:{numbers_str}?body={urllib.parse.quote(msg)}")
            else:
                messagebox.showinfo("SMS", "No phone numbers configured")
        except Exception as e:
            print(f"Error sending SMS: {e}")
    
    def send_email(self, message=None):
        """Send email to all contacts"""
        try:
            msg = message or "Emergency! Need help immediately!"
            
            # Get all emails
            emails = [c['email'] for c in self.contacts if c['email']]
            if emails:
                # Open email client
                subject = "🚨 EMERGENCY ALERT"
                body = urllib.parse.quote(msg)
                mailto = f"mailto:?to={','.join(emails)}&subject={subject}&body={body}"
                webbrowser.open(mailto)
            else:
                messagebox.showinfo("Email", "No email addresses configured")
        except Exception as e:
            print(f"Error sending email: {e}")
    
    def share_social(self, message=None):
        """Share to social media"""
        try:
            msg = message or "🚨 Emergency! I need help!"
            
            # Create sharing options window
            share_window = tk.Toplevel(self.root)
            share_window.title("Share to Social Media")
            share_window.geometry("300x250")
            share_window.configure(bg="#fee2e2")
            
            tk.Label(
                share_window,
                text="Share Emergency Alert",
                font=("Arial", 14, "bold"),
                bg="#fee2e2"
            ).pack(pady=10)
            
            # Social media buttons
            social_platforms = [
                ("Twitter/X", f"https://twitter.com/intent/tweet?text={urllib.parse.quote(msg)}"),
                ("Facebook", f"https://www.facebook.com/sharer/sharer.php?u=&quote={urllib.parse.quote(msg)}"),
                ("WhatsApp", f"https://wa.me/?text={urllib.parse.quote(msg)}"),
                ("Telegram", f"https://t.me/share/url?url=&text={urllib.parse.quote(msg)}")
            ]
            
            for platform, url in social_platforms:
                tk.Button(
                    share_window,
                    text=f"Share on {platform}",
                    command=lambda u=url: webbrowser.open(u),
                    bg="#3b82f6",
                    fg="white",
                    font=("Arial", 10, "bold"),
                    width=20,
                    cursor="hand2"
                ).pack(pady=5)
            
        except Exception as e:
            print(f"Error sharing to social media: {e}")
    
    def edit_contacts(self):
        """Open contacts editor"""
        editor = tk.Toplevel(self.root)
        editor.title("Edit Emergency Contacts")
        editor.geometry("500x400")
        editor.configure(bg="#fee2e2")
        
        tk.Label(
            editor,
            text="Edit Emergency Contacts",
            font=("Arial", 14, "bold"),
            bg="#fee2e2"
        ).pack(pady=10)
        # Create entry fields for each contact
        entries = []
        for i, contact in enumerate(self.contacts):
            frame = tk.Frame(editor, bg="#fee2e2")
            frame.pack(pady=5, padx=20, fill=tk.X)
            
            tk.Label(frame, text=f"Contact {i+1}:", bg="#fee2e2", width=10).pack(side=tk.LEFT)
            
            name_entry = tk.Entry(frame, width=15)
            name_entry.insert(0, contact['name'])
            name_entry.pack(side=tk.LEFT, padx=2)
            
            number_entry = tk.Entry(frame, width=15)
            number_entry.insert(0, contact['number'])
            number_entry.pack(side=tk.LEFT, padx=2)
            
            email_entry = tk.Entry(frame, width=20)
            email_entry.insert(0, contact['email'])
            email_entry.pack(side=tk.LEFT, padx=2)
            
            entries.append((name_entry, number_entry, email_entry))
        
        def save_changes():
            self.contacts = []
            for name_entry, number_entry, email_entry in entries:
                self.contacts.append({
                    'name': name_entry.get(),
                    'number': number_entry.get(),
                    'number': number_entry.get(),
                    'email': email_entry.get()
                })
            self.save_contacts()
            self.update_contacts_display()
            editor.destroy()
            messagebox.showinfo("Success", "Contacts saved successfully!")
        
        tk.Button(
            editor,
            text="Save Changes",
            command=save_changes,
            bg="#10b981",
            fg="white",
            font=("Arial", 12, "bold"),
            cursor="hand2"
        ).pack(pady=20)


def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = EmergencySOSApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()