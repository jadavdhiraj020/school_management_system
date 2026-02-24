import sys
import subprocess

try:
    subprocess.check_output(
        [sys.executable, "manage.py", "check"], stderr=subprocess.STDOUT
    )
except subprocess.CalledProcessError as e:
    with open("err.txt", "w", encoding="utf-8") as f:
        f.write(e.output.decode("utf-8", errors="replace"))
