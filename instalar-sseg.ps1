# instalar-sseg.ps1 - instalador do SSEG para o analista que usa o Claude Code sem o SSEG.exe (02/12/2026).
# Instala Git e Python (se faltarem), clona ou atualiza o repositorio e chama sseg/scripts/configurar_pc.py,
# que faz o resto (programas, pasta, login do Claude, Chrome, skills, servidor, atalho).
# Pode rodar de novo: o que ja esta feito fica como esta.
# Texto so em ASCII de proposito: o PowerShell 5.1 le .ps1 sem BOM como ANSI e o "irm | iex" nao gosta de BOM.
#
# Uso: dois cliques no instalar-sseg.bat, ou no PowerShell:
#   irm https://raw.githubusercontent.com/atilacarpes96/SSEG/main/instalar-sseg.ps1 | iex

$ErrorActionPreference = 'Continue'
try { [Console]::OutputEncoding = [Text.Encoding]::UTF8 } catch {}
$env:PYTHONUTF8 = '1'
$REPO = 'https://github.com/atilacarpes96/SSEG.git'

function Atualizar-Path {
    $env:Path = [Environment]::GetEnvironmentVariable('Path', 'User') + ';' + [Environment]::GetEnvironmentVariable('Path', 'Machine')
}

function Achar([string[]]$padroes) {
    foreach ($p in $padroes) {
        $r = Get-Item $p -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
        if ($r) { return $r.FullName }
    }
    return $null
}

function Instalar([string]$id) {
    Write-Host "-> Instalando $id (pode demorar alguns minutos)..."
    $base = @('install', '-e', '--id', $id, '--silent', '--accept-source-agreements', '--accept-package-agreements', '--disable-interactivity')
    & winget @base --scope user
    if ($LASTEXITCODE -ne 0) {
        Write-Host '   modo do usuario nao aceito; tentando o modo padrao (o Windows pode pedir confirmacao)'
        & winget @base
    }
    Atualizar-Path
}

function Achar-Python {
    $py = Achar @("$env:LOCALAPPDATA\Programs\Python\Python3*\python.exe", "$env:ProgramFiles\Python3*\python.exe")
    if (-not $py) {
        $c = Get-Command python -All -ErrorAction SilentlyContinue | Where-Object { $_.Source -notlike '*WindowsApps*' } | Select-Object -First 1
        if ($c) { $py = $c.Source }
    }
    return $py
}

Write-Host ''
Write-Host '=============== SSEG - instalador ==============='
Write-Host 'Nenhuma senha passa por aqui. A senha do SOL e sempre voce que digita, no Chrome.'
Write-Host ''

if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host 'X Este PC nao tem o winget (Instalador de Aplicativos da Microsoft Store). Instale-o pela Store e rode de novo.'
    return
}

# 1. Git
$git = (Get-Command git -ErrorAction SilentlyContinue).Source
if (-not $git) {
    Instalar 'Git.Git'
    $git = Achar @("$env:LOCALAPPDATA\Programs\Git\cmd\git.exe", "$env:ProgramFiles\Git\cmd\git.exe")
}
if (-not $git) { Write-Host 'X O Git nao instalou. Baixe em https://git-scm.com/download/win e rode de novo.'; return }
Write-Host "v Git: $git"

# 2. Python
$py = Achar-Python
if (-not $py) { Instalar 'Python.Python.3.12'; $py = Achar-Python }
if (-not $py) { Write-Host 'X O Python nao instalou. Baixe em https://www.python.org/downloads/windows/ e rode de novo.'; return }
Write-Host "v Python: $py"

# 3. Clone: a pasta do .bat, se ele estiver dentro do clone; senao %USERPROFILE%\SSEG
$aqui = $env:SSEG_BAT
if ($aqui -and (Test-Path (Join-Path $aqui 'sseg\scripts\configurar_pc.py'))) {
    $clone = $aqui.TrimEnd('\')
} else {
    $clone = Join-Path $env:USERPROFILE 'SSEG'
}
if (Test-Path (Join-Path $clone '.git')) {
    Write-Host "-> Atualizando o SSEG em $clone (git pull)..."
    & $git -C $clone pull --ff-only
} elseif (Test-Path $clone) {
    Write-Host "X A pasta $clone ja existe e nao e um clone do SSEG. Renomeie ou apague essa pasta e rode de novo."
    return
} else {
    Write-Host "-> Baixando o SSEG para $clone ..."
    & $git clone $REPO $clone
    if ($LASTEXITCODE -ne 0) { Write-Host 'X O git clone falhou (internet?). Rode de novo.'; return }
}
Write-Host "v SSEG em $clone"

# 4. O resto e com o Python
$desk = [Environment]::GetFolderPath('Desktop')
& $py (Join-Path $clone 'sseg\scripts\configurar_pc.py') --desktop $desk
