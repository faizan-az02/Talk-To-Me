import os
import time
from actions.get_contact_psql import get_phone_number
import pyautogui


def send_whatsapp_message(contact, message):
    phone = next(iter(get_phone_number(contact)), None)

    if not phone:
        print(f"Contact not found: {contact}")
        return False

    phone = str(phone).strip().strip("'\"")

    url = f"whatsapp://send?phone={phone}"

    os.startfile(url)

    time.sleep(2)

    pyautogui.write(message, interval=0.05)

    time.sleep(3)

    pyautogui.press("enter")

    print(f"Message sent to {phone}!")
    return True
