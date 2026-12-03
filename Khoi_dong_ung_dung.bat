@echo off
chcp 65001 >nul
title PromptCraft VN - Tro ly Chuan hoa Yeu cau Phan mem
cd /d "%~dp0"

echo ==============================================================
echo   PROMPTCRAFT VN - TRO LY TAO PROMPT LAP TRINH TIENG VIET
echo ==============================================================

:: 1. Tu dong bat ngam dich vu AI Ollama neu da cai tren may
set "OLLAMA_EXE=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
if not exist "%OLLAMA_EXE%" (
    for /f "delims=" %%i in ('where ollama 2^>nul') do set "OLLAMA_EXE=%%i"
)

if exist "%OLLAMA_EXE%" (
    set "OLLAMA_VULKAN=0"
    powershell -NoProfile -Command "try { $null = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 1 } catch { $env:OLLAMA_VULKAN='0'; Start-Process -FilePath '%OLLAMA_EXE%' -ArgumentList 'serve' -WindowStyle Hidden; Start-Sleep -Seconds 2 }"
    echo [OK] Dich vu AI Ollama cuc bo da san sang.
)

:: 2. Kiem tra moi truong Python doc lap
if not exist "%~dp0.venv\Scripts\python.exe" (
    echo [1/2] Dang khoi tao moi truong lan dau cho may tinh cua ban...
    python -m venv "%~dp0.venv"
    if errorlevel 1 (
        echo [LOI] Vui long cai dat Python 3.10+ truoc khi chay ung dung.
        pause
        exit /b 1
    )
    echo [2/2] Dang cai dat cac thu vien can thiet...
    "%~dp0.venv\Scripts\pip.exe" install --quiet -r "%~dp0requirements.txt"
)

echo Dang mo giao dien ung dung tren trinh duyet...
echo (Hay giu cua so nay mo trong khi su dung. Nhan Ctrl+C de tat)
echo.
"%~dp0.venv\Scripts\python.exe" -m streamlit run "%~dp0app.py"
pause
