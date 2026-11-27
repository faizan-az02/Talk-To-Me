from powershell import run_command
from whatsapp_call import make_whatsapp_call
from whatsapp_msg import send_whatsapp_message

def execute_request(answer):

    if answer["parameters"]["application"] == "powershell":
        run_command(answer["parameters"]["command"])

    elif answer["parameters"]["application"] == "whatsapp":
        if answer["parameters"]["command"]["request"] == "call":
            make_whatsapp_call(answer["parameters"]["command"]["contact"])

        elif answer["parameters"]["command"]["request"] == "message":
            send_whatsapp_message(answer["parameters"]["command"]["contact"], answer["parameters"]["command"]["message"])
