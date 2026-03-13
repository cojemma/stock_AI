@echo off
echo ==========================================
echo   Capital API Server Deployment Script
echo ==========================================

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH.
    pause
    exit /b 1
)

echo [1/3] Installing dependencies...
pip install -r requirements.txt

echo [2/3] Registering Capital API DLL (SKCOM.dll)...
echo Note: This step might require Administrator privileges.
if exist "SKCOM.dll" (
    regsvr32 /s SKCOM.dll
    if %errorlevel% neq 0 (
        echo Warning: Failed to register SKCOM.dll automatically. 
        echo Please try: regsvr32 SKCOM.dll manually as Administrator.
    ) else (
        echo DLL registered successfully.
    )
) else (
    echo Warning: SKCOM.dll not found in current directory. 
    echo Please ensure the Capital API components are in this folder.
)

echo [3/3] Starting the FastAPI server...
echo Access the API at http://localhost:8000
echo Documentation available at http://localhost:8000/docs
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pause
