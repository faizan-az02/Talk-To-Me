import subprocess
import time
from pywinauto import Desktop

def make_whatsapp_call(phone):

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

