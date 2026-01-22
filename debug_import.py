import traceback
import sys

try:
    import backend.app.main
    print("Import successful")
except Exception:
    with open("error_log.txt", "w") as f:
        f.write(traceback.format_exc())
    print("Import failed, see error_log.txt")
    sys.exit(1)
