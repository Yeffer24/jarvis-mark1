@echo off
echo ============================================
echo   Instalando dependencias de CHARVIS...
echo ============================================

pip install anthropic
pip install SpeechRecognition
pip install pyttsx3
pip install pyautogui
pip install numpy
pip install pipwin
pipwin install pyaudio

echo.
echo ============================================
echo   Instalacion completada.
echo   Edita config.py y pon tu API key.
echo   Luego ejecuta: python charvis.py
echo ============================================
pause
