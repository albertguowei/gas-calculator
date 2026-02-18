@echo off
chcp 65001 >nul
echo ============================================================
echo GitHub Deployment Script
echo ============================================================
echo.
echo Step 1: GitHub Authentication
echo.
echo A browser window will open for you to authenticate.
echo Please:
echo   1. Copy the one-time code shown below
echo   2. Paste it in the browser
echo   3. Authorize the application
echo.
echo Press any key to start authentication...
pause >nul
echo.
"C:\Program Files\GitHub CLI\gh.exe" auth login --web --git-protocol https
echo.
echo Checking authentication...
"C:\Program Files\GitHub CLI\gh.exe" auth status
echo.
echo ============================================================
echo Step 2: Creating repository and pushing code
echo ============================================================
echo.
cd /d C:\Users\alber\Desktop\hydrogen-calculator
"C:\Program Files\GitHub CLI\gh.exe" repo create gas-calculator --public --description "Gas mass calculator with CoolProp" --source=. --push
echo.
echo ============================================================
echo Done!
echo ============================================================
echo.
echo Repository: https://github.com/albertguowei/gas-calculator
echo.
echo Deploy to Streamlit Cloud:
echo   1. Go to https://share.streamlit.io/
echo   2. Click 'New app'
echo   3. Select 'albertguowei/gas-calculator'
echo   4. Click 'Deploy!'
echo.
pause
