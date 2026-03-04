import time
import win32file
import tkinter as tk
from tkinter import messagebox
from face_auth import authenticate

print("USB Monitor started. Waiting for USB insertion...")

detected_drive = None
permission_handled = False

def ask_permission():
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    result = messagebox.askyesno("Permission", "Run secure file access?")
    root.destroy()
    return result

while True:
    time.sleep(1)

    current_drives = []
    bitmask = win32file.GetLogicalDrives()

    for letter in range(65, 91):
        if bitmask & 1:
            drive = chr(letter) + ":\\"
            if win32file.GetDriveType(drive) == 2:  # Removable drive
                current_drives.append(drive)
        bitmask >>= 1

    # USB inserted
    if current_drives and detected_drive is None:
        detected_drive = current_drives[0]
        print("USB detected:", detected_drive)

        if not permission_handled:  # only ask once per insertion
            if ask_permission():
                try:
                    authenticate()
                except Exception as e:
                    print("Error during authentication:", e)
            else:
                print("Permission denied.")
            permission_handled = True  # prevent multiple popups

    # USB removed
    if detected_drive and detected_drive not in current_drives:
        print("USB removed.")
        detected_drive = None
        permission_handled = False  # reset so next insertion asks again
