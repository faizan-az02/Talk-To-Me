import subprocess
import time
import pyautogui
import pyperclip

def send_whatsapp_message(phone, message):

    subprocess.Popen(
        f'start "" "whatsapp://send?phone={phone}"',
        shell=True
    )

    time.sleep(5)

    pyperclip.copy(message)
    pyautogui.hotkey("ctrl", "v")

    time.sleep(0.5)
    pyautogui.press("enter")

    print(f"Message sent to {phone}!")
