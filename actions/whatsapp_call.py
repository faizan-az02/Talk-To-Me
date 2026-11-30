import subprocess
import time
from pywinauto import Desktop
from actions.get_contact_psql import get_phone_number

def make_whatsapp_call(contact):

    phone = next(iter(get_phone_number(contact)), None)

    if not phone:
        print("Phone number not found.")
        return

    subprocess.Popen(
        f'start "" "whatsapp://send?phone={phone}"',
        shell=True
    )

    time.sleep(5)

    windows = [
        w for w in Desktop(backend="uia").windows()
        if "WhatsApp" in w.window_text()
    ]

    window = windows[0]

    buttons = window.descendants(
        control_type="Button",
        title="Voice call"
    )

    buttons[0].click_input()
    print("Voice Call button clicked.")

