#!/usr/bin/env python3
import subprocess
import sys

def check_command(command, name):
    try:
        result = subprocess.run([command, '--version'], capture_output=True, text=True, check=True)
        print(f"✅ {name}: {result.stdout.strip()}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"❌ {name} not found or error checking version.")
        return False

def main():
    print("🔗 Phase 2: Link - Environment Verification")
    node_ok = check_command('node', 'Node.js')
    npm_ok = check_command('npm', 'NPM')
    python_ok = check_command('python3', 'Python')

    if node_ok and npm_ok and python_ok:
        print("\nAll systems operational.")
        sys.exit(0)
    else:
        print("\nMissing dependencies.")
        sys.exit(1)

if __name__ == "__main__":
    main()
