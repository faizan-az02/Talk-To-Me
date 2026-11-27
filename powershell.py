import subprocess

def run_command(command):
    subprocess.Popen(
        ["powershell.exe", "-NoExit", "-Command", command],
        creationflags=subprocess.CREATE_NEW_CONSOLE
    )