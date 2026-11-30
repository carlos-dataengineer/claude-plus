<#
.SYNOPSIS
  Instala o Claude+ (uso eficiente do Claude) no Claude Code.

.DESCRIPTION
  1. Baixa o Claude+ do GitHub (ou usa a pasta local, se rodar de um clone).
  2. Copia a skill "eficiencia-plus" para ~/.claude/skills/eficiencia-plus.
  3. Copia os subagentes explorador, executor-testes (haiku) e revisor (sonnet)
     para ~/.claude/agents (nao sobrescreve arquivos que nao sejam do Claude+).
  4. Deixa a regra padrao SEMPRE ATIVA com um bloco marcado no ~/.claude/CLAUDE.md
     (faz backup antes; o desinstalador tira so esse bloco).
  5. Opcional (-Settings): grava model=sonnet, advisorModel=opus e
     CLAUDE_CODE_SUBAGENT_MODEL=haiku no ~/.claude/settings.json (com backup).

.EXAMPLE
  irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.ps1 | iex

.EXAMPLE
  .\install.ps1 -Settings

.NOTES
  Via "irm | iex", use variaveis de ambiente no lugar dos parametros:
    $env:CLAUDE_PLUS_SETTINGS = '1'; $env:CLAUDE_PLUS_NO_AGENTS = '1'
    $env:CLAUDE_PLUS_NO_ALWAYS_ON = '1'; $env:CLAUDE_PLUS_REF = 'v1.0.0'
  CLAUDE_PLUS_HOME troca a pasta inicial (usado nos testes).
#>
[CmdletBinding()]
param(
  [switch]$Settings,
  [switch]$NoAgents,
  [switch]$NoAlwaysOn,
  [string]$Ref = ''
)

function Install-ClaudePlus {
  param([bool]$Settings, [bool]$NoAgents, [bool]$NoAlwaysOn, [string]$Ref, [string]$LocalRoot)

  $ErrorActionPreference = 'Stop'
  $Repo = 'carlos-dataengineer/claude-plus'
  $Name = 'eficiencia-plus'
  $Agents = @('explorador', 'executor-testes', 'revisor')
  $Mark = '<!-- claude-plus -->'
  $Begin = '<!-- claude-plus:inicio (gerenciado pelo instalador do Claude+; nao edite dentro deste bloco) -->'
  $End = '<!-- claude-plus:fim -->'

  if ($env:CLAUDE_PLUS_SETTINGS -eq '1') { $Settings = $true }
  if ($env:CLAUDE_PLUS_NO_AGENTS -eq '1') { $NoAgents = $true }
  if ($env:CLAUDE_PLUS_NO_ALWAYS_ON -eq '1') { $NoAlwaysOn = $true }
  if (-not $Ref) { $Ref = if ($env:CLAUDE_PLUS_REF) { $env:CLAUDE_PLUS_REF } else { 'main' } }
  $HomeDir = if ($env:CLAUDE_PLUS_HOME) { $env:CLAUDE_PLUS_HOME } else { $HOME }
  $ClaudeDir = Join-Path $HomeDir '.claude'

  $Utf8 = New-Object System.Text.UTF8Encoding($false)

  Write-Host ''
  Write-Host '  Claude+ - Sonnet executa, Opus aconselha, Haiku nos subagentes' -ForegroundColor White
  Write-Host ''

  # 1. Origem dos arquivos ----------------------------------------------------
  $temp = $null
  try {
    if ($LocalRoot -and (Test-Path (Join-Path $LocalRoot "skills/$Name/SKILL.md"))) {
      $root = $LocalRoot
      Write-Host "  > Usando os arquivos locais em $root" -ForegroundColor Cyan
    } else {
      try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch {}
      $temp = Join-Path ([IO.Path]::GetTempPath()) ('claude-plus-' + [guid]::NewGuid().ToString('N'))
      New-Item -ItemType Directory -Path $temp | Out-Null
      $zip = Join-Path $temp 'claude-plus.zip'
      $kind = if ($Ref -match '^v\d') { 'tags' } else { 'heads' }
      Write-Host "  > Baixando $Repo ($Ref)" -ForegroundColor Cyan
      Invoke-WebRequest -Uri "https://codeload.github.com/$Repo/zip/refs/$kind/$Ref" -OutFile $zip -UseBasicParsing
      Expand-Archive -Path $zip -DestinationPath $temp -Force
      $root = Get-ChildItem -Path $temp -Directory | Where-Object { Test-Path (Join-Path $_.FullName "skills/$Name/SKILL.md") } | Select-Object -First 1 -ExpandProperty FullName
      if (-not $root) { throw "O pacote baixado nao tem skills/$Name/SKILL.md." }
    }

    # 2. Skill -----------------------------------------------------------------
    $target = Join-Path $ClaudeDir "skills/$Name"
    $skip = $false
    if (Test-Path $target) {
      $manifest = Join-Path $target 'SKILL.md'
      $isOurs = (Test-Path $manifest) -and ((Get-Content $manifest -Raw -Encoding UTF8) -match "(?m)^name:\s*`"?$Name`"?\s*$")
      if ($isOurs) { Remove-Item -Path $target -Recurse -Force }
      else { Write-Warning "$target ja existe e nao parece ser o Claude+. Pulei a skill para nao apagar nada."; $skip = $true }
    }
    if (-not $skip) {
      New-Item -ItemType Directory -Path (Split-Path $target -Parent) -Force | Out-Null
      Copy-Item -Path (Join-Path $root "skills/$Name") -Destination $target -Recurse -Force
      Write-Host "  ok Skill $Name instalada em $target" -ForegroundColor Green
    }

    # 3. Subagentes -----------------------------------------------------------
    if (-not $NoAgents) {
      $agentsDir = Join-Path $ClaudeDir 'agents'
      New-Item -ItemType Directory -Path $agentsDir -Force | Out-Null
      foreach ($a in $Agents) {
        $dest = Join-Path $agentsDir "$a.md"
        if ((Test-Path $dest) -and -not ([IO.File]::ReadAllText($dest, $Utf8).Contains($Mark))) {
          Write-Warning "$dest ja existe e nao e do Claude+. Pulei o subagente $a."
          continue
        }
        Copy-Item -Path (Join-Path $root "agents/$a.md") -Destination $dest -Force
        Write-Host "  ok Subagente $a em $dest" -ForegroundColor Green
      }
    }

    # 4. Regra padrao sempre ativa -------------------------------------------
    if (-not $NoAlwaysOn) {
      $file = Join-Path $ClaudeDir 'CLAUDE.md'
      $body = [IO.File]::ReadAllText((Join-Path $root 'ativacao/sempre-ativo.md'), $Utf8).Trim()
      $block = "$Begin`n$body`n$End"
      New-Item -ItemType Directory -Path $ClaudeDir -Force | Out-Null
      $old = ''
      if (Test-Path $file) {
        $old = [IO.File]::ReadAllText($file, $Utf8)
        $backup = "$file.antes-claude-plus.bak"
        if (-not (Test-Path $backup) -and -not $old.Contains('<!-- claude-plus:inicio')) { [IO.File]::WriteAllText($backup, $old, $Utf8) }
      }
      $pattern = '(?s)\r?\n?' + [regex]::Escape('<!-- claude-plus:inicio') + '.*?' + [regex]::Escape($End) + '\r?\n?'
      $clean = [regex]::Replace($old, $pattern, "`n").TrimEnd()
      $new = if ($clean) { "$clean`n`n$block`n" } else { "$block`n" }
      [IO.File]::WriteAllText($file, $new, $Utf8)
      Write-Host "  ok Regra padrao ativa em $file" -ForegroundColor Green
    }

    # 5. settings.json (opcional) ---------------------------------------------
    if ($Settings) {
      $file = Join-Path $ClaudeDir 'settings.json'
      $ours = [IO.File]::ReadAllText((Join-Path $root 'config/settings.json'), $Utf8) | ConvertFrom-Json
      $cur = $null
      if (Test-Path $file) {
        $raw = [IO.File]::ReadAllText($file, $Utf8)
        if ($raw.Trim()) { $cur = $raw | ConvertFrom-Json }
        $backup = "$file.antes-claude-plus.bak"
        if (-not (Test-Path $backup)) { [IO.File]::WriteAllText($backup, $raw, $Utf8) }
      }
      if ($null -eq $cur) { $cur = New-Object PSObject }
      foreach ($p in $ours.PSObject.Properties) {
        if ($p.Name -eq 'env') {
          if (-not $cur.PSObject.Properties['env']) { $cur | Add-Member -NotePropertyName 'env' -NotePropertyValue (New-Object PSObject) }
          foreach ($e in $p.Value.PSObject.Properties) {
            if ($cur.env.PSObject.Properties[$e.Name]) { $cur.env.($e.Name) = $e.Value }
            else { $cur.env | Add-Member -NotePropertyName $e.Name -NotePropertyValue $e.Value }
          }
        } elseif ($cur.PSObject.Properties[$p.Name]) {
          $cur.($p.Name) = $p.Value
        } else {
          $cur | Add-Member -NotePropertyName $p.Name -NotePropertyValue $p.Value
        }
      }
      # Evita o defeito do PowerShell 5.1 que serializa listas como {"value":[...],"Count":n}
      Remove-TypeData System.Array -ErrorAction SilentlyContinue
      [IO.File]::WriteAllText($file, ($cur | ConvertTo-Json -Depth 64) + "`n", $Utf8)
      Write-Host "  ok Settings ajustado em $file (model sonnet, advisorModel opus, subagentes haiku)" -ForegroundColor Green
    }
  } finally {
    if ($temp -and (Test-Path $temp)) { Remove-Item -Path $temp -Recurse -Force -ErrorAction SilentlyContinue }
  }

  Write-Host ''
  Write-Host '  Pronto! Abra uma sessao nova do Claude Code.' -ForegroundColor White
  if (-not $Settings) {
    Write-Host '  Para usar Sonnet como principal, Opus como advisor e Haiku nos subagentes,'
    Write-Host '  rode de novo com -Settings (ou $env:CLAUDE_PLUS_SETTINGS=1) ou digite /advisor opus numa sessao.'
  }
  Write-Host '  Confira o efeito com /usage antes e depois.'
  Write-Host ''
}

$localRoot = if ($PSScriptRoot) { $PSScriptRoot } else { $null }
Install-ClaudePlus -Settings ([bool]$Settings) -NoAgents ([bool]$NoAgents) -NoAlwaysOn ([bool]$NoAlwaysOn) -Ref $Ref -LocalRoot $localRoot
