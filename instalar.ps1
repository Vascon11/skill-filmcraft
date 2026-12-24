# Instala a skill em ~\.claude\skills\filmcraft. Se já houver uma, guarda uma cópia antes.
# -FilmCraft: pasta da versão portátil do FilmCraft (a instalada é achada sozinha).
param([string]$FilmCraft)
$ErrorActionPreference = 'Stop'
$origem = Join-Path $PSScriptRoot 'filmcraft'
$base = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME '.claude' }
$skills = Join-Path $base 'skills'
$destino = Join-Path $skills 'filmcraft'

if ($FilmCraft) {
    if (-not (Test-Path -LiteralPath (Join-Path $FilmCraft 'filmcraft-cli.exe'))) {
        throw "Não achei o filmcraft-cli.exe em $FilmCraft"
    }
    $config = Join-Path $HOME '.config\skill-filmcraft'
    New-Item -ItemType Directory -Force $config | Out-Null
    $pasta = (Resolve-Path -LiteralPath $FilmCraft).ProviderPath
    Set-Content -LiteralPath (Join-Path $config 'programa.txt') -Value $pasta -Encoding UTF8
}
if (Test-Path -LiteralPath $destino) {
    $copia = Join-Path $base ('filmcraft-antiga-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
    Move-Item -LiteralPath $destino -Destination $copia
    Write-Host "A versão anterior foi guardada em $copia"
}
New-Item -ItemType Directory -Force $skills | Out-Null
Copy-Item -LiteralPath $origem -Destination $destino -Recurse
Write-Host "Skill instalada em $destino"

if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
    Write-Host 'Aviso: não achei o Python (comando py). Baixe em https://www.python.org/downloads/'
    return
}
# O fc.py avisa sozinho quando não acha o FilmCraft.
& py -3 (Join-Path $destino 'scripts\fc.py') solto --version
