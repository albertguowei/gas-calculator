import subprocess
import webbrowser
import re
import time
import sys

GH = r'C:\Program Files\GitHub CLI\gh.exe'

print("=" * 60)
print("GitHub Authentication")
print("=" * 60)
print()
print("Step 1: Getting device code...")
print()

# Run gh auth login and capture output
proc = subprocess.Popen(
    f'"{GH}" auth login --web --git-protocol https',
    shell=True,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    stdin=subprocess.PIPE,
    text=True,
    encoding='utf-8',
    errors='ignore'
)

# Read output to find the device code
output_lines = []
device_code = None
url = None

for line in iter(proc.stdout.readline, ''):
    print(line, end='')
    output_lines.append(line)
    
    # Look for device code pattern
    code_match = re.search(r'(\d{4}-\d{4})', line)
    if code_match:
        device_code = code_match.group(1)
    
    # Look for URL
    url_match = re.search(r'(https://github\.com/login/device)', line)
    if url_match:
        url = url_match.group(1)

if device_code:
    print()
    print("=" * 60)
    print(f"Your device code: {device_code}")
    print("=" * 60)
    print()
    print("Opening browser...")
    webbrowser.open("https://github.com/login/device")
    print()
    print(f"Please enter this code in the browser: {device_code}")
    print()
    print("Waiting for authentication...")
    proc.wait()
else:
    proc.wait()

print()
print("Checking authentication status...")
result = subprocess.run(f'"{GH}" auth status', shell=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
print(result.stdout)
print(result.stderr)

if "logged in" in result.stderr.lower() or "logged in" in result.stdout.lower():
    print()
    print("=" * 60)
    print("SUCCESS! You are now authenticated.")
    print("=" * 60)
else:
    print()
    print("Authentication may not have completed. Please try again.")
