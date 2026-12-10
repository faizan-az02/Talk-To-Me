import json
import subprocess
from rapidfuzz import process, fuzz, utils


def get_launchers():
    result = subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
            "Get-StartApps | ConvertTo-Json -Compress"
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True
    )

    launchers = json.loads(result.stdout or "[]")

    return launchers if isinstance(launchers, list) else [launchers]


def find_launcher(app_name, launchers):
    names = [app["Name"] for app in launchers]

    matches = process.extract(
        app_name,
        names,
        scorer=fuzz.WRatio,
        processor=utils.default_process,
        score_cutoff=80,
        limit=2
    )

    if not matches:
        return None

    if len(matches) > 1:
        if matches[0][1] - matches[1][1] < 10:
            return None

    return launchers[matches[0][2]]


def launch_application(app_name):
    try:
        launchers = get_launchers()
        app = find_launcher(app_name, launchers)

        if not app:
            return f"Could not find a unique launcher for {app_name}."

        app_id = app["AppID"]

        if app_id == "Microsoft.Windows.Computer":
            target = "shell:MyComputerFolder"
        else:
            target = f"shell:AppsFolder\\{app_id}"

        subprocess.Popen(["explorer.exe", target])

        return f"Requested launch of {app['Name']}."

    except (OSError, subprocess.SubprocessError, ValueError) as error:
        return f"Application launch failed: {error}"


def run_command(command, request="command"):

    if request == "launch":
        return launch_application(command)

    if request == "command":
        subprocess.Popen(
            ["powershell.exe", "-NoExit", "-Command", command],
            creationflags=subprocess.CREATE_NEW_CONSOLE
        )
        return

    return "Invalid PowerShell request."