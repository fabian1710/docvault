"""
Cron wrapper for the Telegram bot. Starts bot.py as a subprocess on a schedule,
or simply calls run() directly for always-on operation.

For most use cases, running bot.py directly is sufficient.
See TELEGRAM_SPEC.md for cron-based scheduling details.
"""
import subprocess
import sys
from pathlib import Path

BOT_SCRIPT = Path(__file__).parent / "bot.py"


def start():
    proc = subprocess.Popen([sys.executable, str(BOT_SCRIPT)])
    proc.wait()


if __name__ == "__main__":
    start()
