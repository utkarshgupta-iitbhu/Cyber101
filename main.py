"""
CYBER 101 TOOLKIT - Entry Point
"""
import sys
from gui.app import App

def main():
    try:
        app = App()
        app.mainloop()
    except KeyboardInterrupt:
        print("\n[!] Exiting Toolkit...")
        sys.exit(0)
    except Exception as e:
        print(f"\n[X] Fatal Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()