import sys
sys.path.insert(0, '.')

try:
    from backend.app.main import app
    print("SUCCESS: App imported successfully")
    print(f"App type: {type(app)}")
    print(f"App routes: {[route.path for route in app.routes]}")
except Exception as e:
    print(f"ERROR importing app: {e}")
    import traceback
    traceback.print_exc()
