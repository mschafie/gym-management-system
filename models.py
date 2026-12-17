import subprocess
import os
import time
from datetime import datetime, timedelta
# IMPORT UI FUNCTIONS
from ui import (
    print_header, print_success, print_error, print_warning, 
    get_valid_input, get_password_input, Colors
)

# ==========================================
# HELPER: C MODULE INTERFACE
# ==========================================
def run_c_change_calculator(cost, paid):
    """
    Attempts to run the C executable to calculate change.
    Falls back to Python math if C file is missing.
    """
    exe_name = "calculate_change.exe" if os.name == 'nt' else "./calculate_change"
    
    # 1. Check if C executable exists
    if os.path.exists(exe_name):
        print(f"\n{Colors.CYAN}--- C MODULE OUTPUT ---{Colors.ENDC}")
        try:
            # Passes arguments as strings: calculate_change.exe [cost] [paid]
            subprocess.run([exe_name, str(cost), str(paid)], check=True)
        except Exception as e:
            print_error(f"Failed to run C module: {e}")
            # Fallback
            print(f">> Change: ${paid - cost:.2f}")
        print(f"{Colors.CYAN}-----------------------{Colors.ENDC}\n")
    else:
        # 2. Python Fallback (if C file missing)
        change = paid - cost
        print_success(f"Change: ${change:.2f}")

# ==========================================
# USER ROLES
# ==========================================
class User:
    def __init__(self, username, password, role):
        self.username = username
        self.__password = password
        self.role = role

    def verify_password(self, password):
        return self.__password == password

    def to_dict(self):
        return {"username": self.username, "password": self.__password, "role": self.role}

    def show_dashboard(self):
        raise NotImplementedError

class Admin(User):
    def __init__(self, username, password):
        super().__init__(username, password, "Admin")

    def show_dashboard(self):
        print_header(f"ADMIN DASHBOARD | {self.username.upper()}")
        opts = ["Create Staff", "Delete Staff", "Generate Report", "Delete Member", "Logout"]
        for i, opt in enumerate(opts, 1):
            print(f"{Colors.BLUE} [{i}] {Colors.ENDC} {opt}")
        print("-" * 60)
        return get_valid_input("Select Option: ", [str(i) for i in range(1, len(opts)+1)])

    def create_staff_user(self, users_list):
        print_header("CREATE STAFF USER")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")
        
        while True:
            new_user = get_valid_input("Enter New Username: ", allow_back=True)
            if new_user is None: return 
            if any(u.username == new_user for u in users_list): print_error("Taken.")
            else: break
        
        pwd = get_password_input("New Password: ")
        role = get_valid_input("Role (Admin/Trainer/FrontDesk): ", ["Admin", "Trainer", "FrontDesk"])
        
        if role == "Admin": users_list.append(Admin(new_user, pwd))
        elif role == "Trainer": users_list.append(Trainer(new_user, pwd))
        elif role == "FrontDesk": users_list.append(FrontDesk(new_user, pwd))
        print_success(f"Created {role} '{new_user}'.")
        time.sleep(1)

    def delete_staff_user(self, users_list):
        print_header("DELETE STAFF")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        print(f"{'USERNAME':<20} | {'ROLE':<15}")
        print("-" * 40)
        for u in users_list: print(f"{u.username:<20} | {u.role:<15}")
        print("-" * 40 + "\n")

        target = get_valid_input("Username to delete: ", allow_back=True)
        if target is None: return 
        if target == self.username: print_error("Cannot delete self."); time.sleep(1); return
        
        for u in users_list:
            if u.username == target:
                users_list.remove(u)
                print_success("Deleted."); time.sleep(1); return
        print_error("Not found."); time.sleep(1)

    def generate_report(self, members, classes):
        print_header("SYSTEM REPORT")
        active = sum(1 for m in members if m.status == "Active")
        print(f"Total Members: {len(members)}")
        print(f"Active:        {Colors.GREEN}{active}{Colors.ENDC}")
        print(f"Expired:       {Colors.FAIL}{len(members)-active}{Colors.ENDC}")
        print(f"Total Classes: {len(classes)}")
        input(f"\n{Colors.CYAN}Enter to return...{Colors.ENDC}")

    def delete_member(self, members_list, classes_list):
        print_header("DELETE MEMBER")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        m_id = get_valid_input("Member ID: ", allow_back=True)
        if m_id is None: return

        member = next((m for m in members_list if m.member_id == m_id), None)
        if not member: print_error("Not found."); time.sleep(1); return

        if get_valid_input(f"Delete {member.full_name}? (y/n): ", ['y', 'n']) == 'y':
            for c in classes_list:
                if m_id in c.booked_members: c.booked_members.remove(m_id)
            members_list.remove(member)
            print_success("Deleted.")
            time.sleep(1)

class Trainer(User):
    def __init__(self, username, password):
        super().__init__(username, password, "Trainer")

    def show_dashboard(self):
        print_header(f"TRAINER | {self.username.upper()}")
        opts = ["Add Class", "View My Classes", "Delete Class", "Logout"]
        for i, opt in enumerate(opts, 1):
            print(f"{Colors.BLUE} [{i}] {Colors.ENDC} {opt}")
        print("-" * 60)
        return get_valid_input("Select Option: ", ['1', '2', '3', '4'])

    def add_class(self, classes_list):
        print_header("ADD CLASS")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        c_id = get_valid_input("Class ID: ", allow_back=True)
        if c_id is None: return
        if any(c.class_id == c_id for c in classes_list): print_error("Exists."); time.sleep(1); return
        
        name = get_valid_input("Name: ")
        time_slot = get_valid_input("Time: ")
        cap = get_valid_input("Capacity: ", is_number=True)
        
        classes_list.append(ClassSession(c_id, name, self.username, time_slot, cap))
        print_success("Added."); time.sleep(1)

    def view_classes(self, classes_list):
        print_header("MY CLASSES")
        my_classes = [c for c in classes_list if c.trainer == self.username]
        if not my_classes: print_warning("No classes.")
        else:
            print(f"{'ID':<6} {'Name':<15} {'Time':<15} {'Booked'}")
            print("-" * 60)
            for c in my_classes:
                print(f"{c.class_id:<6} {c.name:<15} {c.date_time:<15} {len(c.booked_members)}/{c.capacity}")
        input(f"\n{Colors.CYAN}Enter to return...{Colors.ENDC}")

    def delete_class(self, classes_list):
        print_header("DELETE CLASS")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        c_id = get_valid_input("Class ID: ", allow_back=True)
        if c_id is None: return 
        
        found = next((c for c in classes_list if c.class_id == c_id), None)
        if not found: print_error("Not found."); time.sleep(1); return
        if found.trainer != self.username: print_error("Not your class."); time.sleep(1); return
        if found.booked_members: print_error("Has bookings."); time.sleep(2); return
        
        classes_list.remove(found)
        print_success("Deleted."); time.sleep(1)

class FrontDesk(User):
    def __init__(self, username, password):
        super().__init__(username, password, "FrontDesk")

    def show_dashboard(self):
        print_header(f"FRONT DESK | {self.username.upper()}")
        opts = ["Register Member", "Renew Member", "Book Class", "Cancel Booking", "Delete Member", "Logout"]
        for i, opt in enumerate(opts, 1):
            print(f"{Colors.BLUE} [{i}] {Colors.ENDC} {opt}")
        print("-" * 60)
        return get_valid_input("Select Option: ", [str(i) for i in range(1, len(opts)+1)])

    def register_member(self, members_list):
        print_header("REGISTER MEMBER")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        m_id = get_valid_input("New ID: ", allow_back=True)
        if m_id is None: return 
        if any(m.member_id == m_id for m in members_list): print_error("Exists."); time.sleep(1); return
        
        name = get_valid_input("Name: ")
        plan = "Monthly" if get_valid_input("Plan (A:Monthly/B:Yearly): ", ['A','B']) == 'A' else "Yearly"
        fee, days = (50, 30) if plan == "Monthly" else (500, 365)
        
        print(f"{Colors.WARNING}Due: ${fee}{Colors.ENDC}")
        amount_paid = 0.0
        while True:
            amount_paid = get_valid_input("Paid: ", is_number=True)
            if amount_paid >= fee: break
            print_error(f"Need ${fee-amount_paid:.2f} more.")

        # --- RUN C MODULE FOR CHANGE ---
        run_c_change_calculator(fee, amount_paid)
            
        exp = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
        members_list.append(Member(m_id, name, plan, exp))
        print_success(f"Registered. Expires {exp}")
        
        # Paused so user can see the change output
        input(f"\n{Colors.CYAN}Press Enter to return...{Colors.ENDC}")

    def renew_membership(self, members_list):
        print_header("RENEW")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        m_id = get_valid_input("Member ID: ", allow_back=True)
        if m_id is None: return 
        
        m = next((x for x in members_list if x.member_id == m_id), None)
        if not m: print_error("Not found."); time.sleep(1); return
        
        fee = 50 if m.plan == "Monthly" else 500
        print(f"Fee: ${fee}")
        
        amount_paid = get_valid_input("Amount Paid: ", is_number=True)
        if amount_paid < fee: print_error("Insufficient."); time.sleep(1); return
        
        # --- RUN C MODULE FOR CHANGE ---
        run_c_change_calculator(fee, amount_paid)
        
        m.expiry_date = (datetime.now() + timedelta(days=30 if m.plan=="Monthly" else 365)).strftime("%Y-%m-%d")
        m.status = "Active"
        print_success("Renewed successfully.")
        
        # Paused so user can see the change output
        input(f"\n{Colors.CYAN}Press Enter to return...{Colors.ENDC}")

    def book_class(self, classes_list, members_list):
        print_header("BOOK CLASS")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        m_id = get_valid_input("Member ID: ", allow_back=True)
        if m_id is None: return
        c_id = get_valid_input("Class ID: ")
        
        m = next((x for x in members_list if x.member_id == m_id), None)
        c = next((x for x in classes_list if x.class_id == c_id), None)
        
        if not m or not c: print_error("Invalid ID."); time.sleep(1); return
        if m.status != "Active": print_error("Member expired."); time.sleep(1); return
        if c.add_booking(m_id): print_success("Booked."); time.sleep(1)
        else: print_error("Class full."); time.sleep(1)

    def cancel_booking(self, classes_list, members_list):
        print_header("CANCEL BOOKING")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        c_id = get_valid_input("Class ID: ", allow_back=True)
        if c_id is None: return
        
        c = next((x for x in classes_list if x.class_id == c_id), None)
        if not c: print_error("Not found."); time.sleep(1); return
        
        print(f"Booked: {c.booked_members}")
        m_id = get_valid_input("Member ID to remove: ")
        if m_id in c.booked_members:
            c.booked_members.remove(m_id)
            print_success("Cancelled.")
        else: print_error("Not in class.")
        time.sleep(1.5)
        
    def delete_member(self, members_list, classes_list):
        print_header("DELETE MEMBER")
        print(f"{Colors.CYAN} Press [0] to Dashboard{Colors.ENDC}\n")

        m_id = get_valid_input("Member ID: ", allow_back=True)
        if m_id is None: return
        m = next((x for x in members_list if x.member_id == m_id), None)
        if not m: print_error("Not found."); time.sleep(1); return
        
        if get_valid_input(f"Delete {m.full_name}? (y/n): ", ['y','n']) == 'y':
            for c in classes_list: 
                if m_id in c.booked_members: c.booked_members.remove(m_id)
            members_list.remove(m)
            print_success("Deleted."); time.sleep(1)

# ==========================================
# DATA MODELS
# ==========================================
class Member:
    def __init__(self, member_id, full_name, plan, expiry_date):
        self.member_id = member_id
        self.full_name = full_name
        self.plan = plan
        self.expiry_date = expiry_date
        self.status = "Active"
    def to_dict(self): return vars(self)

class ClassSession:
    def __init__(self, class_id, name, trainer, date_time, capacity):
        self.class_id = class_id
        self.name = name
        self.trainer = trainer
        self.date_time = date_time
        self.capacity = int(capacity)
        self.booked_members = [] 
    def add_booking(self, member_id):
        if len(self.booked_members) < self.capacity:
            self.booked_members.append(member_id)
            return True
        return False
    def to_dict(self): return vars(self)