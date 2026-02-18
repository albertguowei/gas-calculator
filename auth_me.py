import subprocess
import re
import sys

GH = r'C:\Program Files\GitHub CLI\gh.exe'

print("Starting GitHub authentication...")
print()

proc = subprocess.Popen(
    [GH, 'auth', 'login', '--web', '--git-protocol', 'https'],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    stdin=subprocess.PIPE,
    text=True,
    encoding='utf-8',
    errors='ignore',
    bufsize=1
)

device_code = None
url = None

print("Waiting for device code...")
print()

while True:
    line = proc.stdout.readline()
    if not line:
        break
    print(line, end='')
    
    code_match = re.search(r'(\d{4}-\d{4})', line)
    if code_match:
        device_code = code_match.group(1)
    
    url_match = re.search(r'(https://github\.com/login/device)', line)
    if url_match:
        url = url_match.group(1)

if device_code:
    print()
    print("=" * 60)
    print(f"DEVICE CODE: {device_code}")
    print("=" * 60)
    print()
    print("1. A browser page should be open at https://github.com/login/device")
    print("2. Enter the code above in the browser")
    print("3. Authorize the application")
    print()
    print("Press Enter after you have completed the authorization in the browser...")
    input()
    
    proc.stdin.write('\n')
    proc.stdin.flush()
    
proc.wait()

print()
print("Checking authentication...")
result = subprocess.run([GH, 'auth', 'status'], capture_output=True, text=True, encoding='utf-8', errors='ignore')
print(result.stdout)
print(result.stderr)
