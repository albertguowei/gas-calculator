import subprocess
import os

GIT = r'C:\Program Files\Git\bin\git.exe'
GH = r'C:\Program Files\GitHub CLI\gh.exe'

os.chdir(r'C:\Users\alber\Desktop\hydrogen-calculator')

print("Checking GitHub authentication...")
result = subprocess.run([GH, 'auth', 'status'], capture_output=True, text=True)
print(result.stderr)

if 'not logged in' in result.stderr.lower():
    print("\n" + "=" * 60)
    print("GITHUB AUTHENTICATION REQUIRED")
    print("=" * 60)
    print("\nPlease complete the authentication in the other window,")
    print("or run this command manually:")
    print('\n    "C:\\Program Files\\GitHub CLI\\gh.exe" auth login\n')
    print("After authentication, run this script again to continue.")
    print("=" * 60)
else:
    print("\n[OK] Already authenticated!")
    print("\nCreating repository and pushing code...")
    
    # Create repo and push
    result = subprocess.run(
        [GH, 'repo', 'create', 'gas-calculator', '--public', 
         '--description', 'Gas mass calculator with CoolProp',
         '--source=.', '--push'],
        capture_output=True, text=True
    )
    print(result.stdout)
    print(result.stderr)
    
    print("\n" + "=" * 60)
    print("DEPLOYMENT COMPLETE!")
    print("=" * 60)
    print("\nRepository: https://github.com/albertguowei/gas-calculator")
    print("\nNext: Deploy to Streamlit Cloud")
    print("1. Go to https://share.streamlit.io/")
    print("2. Click 'New app'")
    print("3. Select 'albertguowei/gas-calculator'")
    print("4. Click 'Deploy!'")
