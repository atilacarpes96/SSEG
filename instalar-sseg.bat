@echo off
rem Instalador do SSEG (Claude Code sem o SSEG.exe). Dois cliques e siga as perguntas.
rem Se este arquivo estiver dentro do clone, usa o instalar-sseg.ps1 ao lado; senao baixa do GitHub.
title SSEG - instalador
set "SSEG_BAT=%~dp0"
if exist "%~dp0instalar-sseg.ps1" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0instalar-sseg.ps1"
) else (
  powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/atilacarpes96/SSEG/main/instalar-sseg.ps1 | iex"
)
echo.
pause
