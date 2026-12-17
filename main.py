import json
import os
import sys
import subprocess
import time
from models import Admin, Trainer, FrontDesk, Member, ClassSession
from ui import clear_screen, print_banner, get_password_input, Colors, print_success, print_error, print_warning

# Constants
USERS_FILE = "users.json"
MEMBERS_FILE = "members.json"
CLASSES_FILE = "classes.json"

def compile_c_utility():
    c_source = "calculate_change.c"
    exe_name = "calculate_change.exe" if os.name == 'nt' else "calculate_change"
    
    # If executable exists, skip
    if os.path.exists(exe_name): return
    
    # If source doesn't exist, skip silently (or warn if strict)
    if not os.path.exists(c_source):
        return

    print(f"{Colors.BLUE}>> System: Compiling Payment Module...{Colors.ENDC}", end='\r')
    try:
        subprocess.run(["gcc", c_source, "-o", exe_name], check=True)
        print_success("System: Payment Module Compiled.")
        time.sleep(1)
    except Exception as e:
        print_error(f"C Compilation failed. Using Python fallback.")
        time.sleep(1)

def load_data():
    users, members, classes = [], [], []
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            for u in json.load(f):
                if u['role'] == "Admin": users.append(Admin(u['username'], u['password']))
                elif u['role'] == "Trainer": users.append(Trainer(u['username'], u['password']))
                elif u['role'] == "FrontDesk": users.append(FrontDesk(u['username'], u['password']))
    else: users.append(Admin("admin", "admin123"))

    if os.path.exists(MEMBERS_FILE):
        with open(MEMBERS_FILE, 'r') as f:
            for m in json.load(f):
                obj = Member(m['member_id'], m['full_name'], m['plan'], m['expiry_date'])
                obj.status = m.get('status', 'Active')
                members.append(obj)

    if os.path.exists(CLASSES_FILE):
        with open(CLASSES_FILE, 'r') as f:
            for c in json.load(f):
                obj = ClassSession(c['class_id'], c['name'], c['trainer'], c['date_time'], c['capacity'])
                obj.booked_members = c.get('booked_members', [])
                classes.append(obj)
    return users, members, classes

def save_data(users, members, classes):
    with open(USERS_FILE, 'w') as f: json.dump([u.to_dict() for u in users], f, indent=4)
    with open(MEMBERS_FILE, 'w') as f: json.dump([m.to_dict() for m in members], f, indent=4)
    with open(CLASSES_FILE, 'w') as f: json.dump([c.to_dict() for c in classes], f, indent=4)

def main():
    os.system('color') # Enable colors on Windows
    compile_c_utility() # <--- Added back here
    
    users, members, classes = load_data()
    current_user = None

    while True:
        if not current_user:
            clear_screen(); print_banner()
            print(f"{Colors.BLUE} Stats: {len(users)} Users | {len(members)} Members | {len(classes)} Classes{Colors.ENDC}")
            print("-" * 60 + "\n")
            
            username = input(f"{Colors.BOLD}Username: {Colors.ENDC}").strip()
            password = get_password_input("Password: ").strip()
            
            user = next((u for u in users if u.username == username and u.verify_password(password)), None)
            if user:
                print_success("Login Successful.")
                current_user = user
            else:
                print_error("Login Failed.")
                time.sleep(1)
        else:
            choice = current_user.show_dashboard()
            
            # Check Logout
            if (isinstance(current_user, Admin) and choice == "5") or \
               (isinstance(current_user, Trainer) and choice == "4") or \
               (isinstance(current_user, FrontDesk) and choice == "6"):
                print(f"\n{Colors.WARNING}>> Logging out...{Colors.ENDC}")
                time.sleep(0.5)
                current_user = None
                save_data(users, members, classes)
                continue

            # Route Logic
            if isinstance(current_user, Admin):
                if choice == "1": current_user.create_staff_user(users)
                elif choice == "2": current_user.delete_staff_user(users)
                elif choice == "3": current_user.generate_report(members, classes)
                elif choice == "4": current_user.delete_member(members, classes)
            elif isinstance(current_user, Trainer):
                if choice == "1": current_user.add_class(classes)
                elif choice == "2": current_user.view_classes(classes)
                elif choice == "3": current_user.delete_class(classes)
            elif isinstance(current_user, FrontDesk):
                if choice == "1": current_user.register_member(members)
                elif choice == "2": current_user.renew_membership(members)
                elif choice == "3": current_user.book_class(classes, members)
                elif choice == "4": current_user.cancel_booking(classes, members)
                elif choice == "5": current_user.delete_member(members, classes)

            save_data(users, members, classes)

if __name__ == "__main__":
    main()