@echo off
cd /d "%~dp0"
echo LAB2 UR3e - Inicia primero URSim en Mac y comprueba Remote.
wsl.exe -- bash -c "mkdir -p ~/ABRE_FACIL_UR3e"
if errorlevel 1 goto end
wsl.exe -- bash -c "cp ./03_UBUNTU_ABRE_FACIL.sh ./04_DIAGNOSTICO.sh ~/ABRE_FACIL_UR3e/ && chmod +x ~/ABRE_FACIL_UR3e/*.sh && bash ~/ABRE_FACIL_UR3e/03_UBUNTU_ABRE_FACIL.sh"
:end
pause
