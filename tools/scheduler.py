import time
import datetime
try:
    import schedule
except Exception:
    schedule = None
import subprocess
import sys
import os


def _ts():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def refresh_job():
    print(f"[{_ts()}] 🔄 Refreshing Cookies...")
    root = os.path.dirname(os.path.abspath(__file__))
    script = os.path.join(root, "refresh_cookies.py")
    try:
        subprocess.run([sys.executable, script], check=False)
    except Exception:
        pass


def main():
    print(f"[{_ts()}] ⏰ Scheduler started...")
    if schedule:
        schedule.every(60).minutes.do(refresh_job)
        while True:
            schedule.run_pending()
            time.sleep(1)
    else:
        print(f"[{_ts()}] ⚠️ schedule not installed, fallback timer active")
        last = 0
        while True:
            now = time.time()
            if now - last >= 3600 or last == 0:
                refresh_job()
                last = now
            time.sleep(1)


if __name__ == "__main__":
    main()
