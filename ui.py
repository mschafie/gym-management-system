import os
import sys
import time
import getpass

# Try importing msvcrt for Windows asterisk masking
try:
    import msvcrt
except ImportError:
    msvcrt = None

# ==========================================
# VISUAL CONSTANTS & UTILS
# ==========================================
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    print(f"{Colors.CYAN}{Colors.BOLD}")
    print(r""" GYM MANAGEMENT SYSTEM """)
    print(f"{Colors.ENDC}")

def print_header(title):
    clear_screen()
    print_banner()
    print(f"{Colors.HEADER}" + "=" * 60)
    print(f"{title:^60}")
    print("=" * 60 + f"{Colors.ENDC}\n")

def print_success(msg):
    print(f"{Colors.GREEN}>> ✓ {msg}{Colors.ENDC}")

def print_error(msg):
    print(f"{Colors.FAIL}>> ✗ {msg}{Colors.ENDC}")

def print_warning(msg):
    print(f"{Colors.WARNING}>> ! {msg}{Colors.ENDC}")

# ==========================================
# INPUT HANDLING
# ==========================================
def get_password_input(prompt="Password: "):
    if os.name == 'nt' and msvcrt:
        print(f"{Colors.BOLD}{prompt}{Colors.ENDC}", end='', flush=True)
        password = ""
        while True:
            ch = msvcrt.getch()
            if ch in {b'\r', b'\n'}:
                print(); return password
            elif ch == b'\x08':
                if len(password) > 0:
                    password = password[:-1]
                    print('\b \b', end='', flush=True)
            elif ch == b'\x03': raise KeyboardInterrupt
            else:
                try:
                    char = ch.decode("utf-8")
                    password += char
                    print("*", end='', flush=True)
                except: pass
    else:
        return getpass.getpass(f"{Colors.BOLD}{prompt}{Colors.ENDC}")

def get_valid_input(prompt, valid_options=None, is_number=False, allow_back=False):
    while True:
        user_input = input(f"{Colors.BOLD}{prompt}{Colors.ENDC}").strip()
        if allow_back and user_input == '0': return None
        if not user_input:
            print_error("Input cannot be empty.")
            continue
        if valid_options and user_input not in valid_options:
            print_error(f"Invalid choice. Options: {valid_options}")
            continue
        if is_number:
            try:
                val = float(user_input)
                if val < 0:
                    print_error("Value cannot be negative.")
                    continue
                return val
            except ValueError:
                print_error("Please enter a valid number.")
                continue
        return user_input