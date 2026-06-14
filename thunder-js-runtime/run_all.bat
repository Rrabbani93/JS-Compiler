@echo off
setlocal
cd /d "%~dp0"

echo Installing dependencies...
python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies.
    exit /b 1
)

echo.
echo Running setup check...
python check_setup.py
if errorlevel 1 exit /b 1

echo.
echo Running official test cases...
python tests\test_cases.py
if errorlevel 1 exit /b 1

echo.
echo Running hidden-style tests...
python tests\hidden_tests.py
if errorlevel 1 exit /b 1

echo.
echo Running full verification log...
python do_verify.py
if errorlevel 1 exit /b 1

echo.
echo All tests passed!
exit /b 0
