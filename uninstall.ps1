<#
.SYNOPSIS
  Remove o Claude+: a skill, os subagentes do Claude+, o bloco do CLAUDE.md
  e os ajustes do settings.json que ainda estiverem com o valor do Claude+.

.EXAMPLE
  irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/uninstall.ps1 | iex
#>
function Uninstall-ClaudePlus {
  $ErrorActionPreference = 'Stop'
  $Name = 'eficiencia-plus'
  $Agents = @('explorador', 'executor-testes', 'revisor')
  $Mark = '<!-- claude-plus -->'
  $End = '<!-- claude-plus:fim -->'
  $HomeDir = if ($env:CLAUDE_PLUS_HOME) { $env:CLAUDE_PLUS_HOME } else { $HOME }
  $ClaudeDir = Join-Path $HomeDir '.claude'
  $Utf8 = New-Object System.Text.UTF8Encoding($false)

  foreach ($s in @($Name, 'painel-plus')) {
    $target = Join-Path $ClaudeDir "skills/$s"
    $manifest = Join-Path $target 'SKILL.md'
    if ((Test-Path $manifest) -and ((Get-Content $manifest -Raw -Encoding UTF8) -match "(?m)^name:\s*`"?$s`"?\s*$")) {
      Remove-Item -Path $target -Recurse -Force
      Write-Host "  ok Removido $target" -ForegroundColor Green
    }
  }

  $pdir = Join-Path $ClaudeDir 'claude-plus'
  if (Test-Path (Join-Path $pdir '.claude-plus')) {
    # encerra o painel ao vivo, se estiver rodando
    try { Invoke-WebRequest -Uri 'http://127.0.0.1:47850/api/parar' -Method Post -Body '{}' -ContentType 'application/json' -Headers @{ Origin = 'http://127.0.0.1:47850' } -UseBasicParsing -TimeoutSec 2 | Out-Null } catch {}
    Remove-Item -Path $pdir -Recurse -Force
    Write-Host "  ok Removido o painel em $pdir" -ForegroundColor Green
  }

  foreach ($a in $Agents) {
    $f = Join-Path $ClaudeDir "agents/$a.md"
    if ((Test-Path $f) -and [IO.File]::ReadAllText($f, $Utf8).Contains($Mark)) {
      Remove-Item -Path $f -Force
      Write-Host "  ok Removido $f" -ForegroundColor Green
    }
  }

  $file = Join-Path $ClaudeDir 'CLAUDE.md'
  if (Test-Path $file) {
    $old = [IO.File]::ReadAllText($file, $Utf8)
    if ($old.Contains('<!-- claude-plus:inicio')) {
      $pattern = '(?s)\r?\n?' + [regex]::Escape('<!-- claude-plus:inicio') + '.*?' + [regex]::Escape($End) + '\r?\n?'
      $clean = [regex]::Replace($old, $pattern, "`n").Trim()
      if ($clean) { [IO.File]::WriteAllText($file, "$clean`n", $Utf8) } else { Remove-Item -Path $file -Force }
      Write-Host "  ok Regra padrao retirada de $file" -ForegroundColor Green
    }
  }

  $settings = Join-Path $ClaudeDir 'settings.json'
  if (Test-Path $settings) {
    $raw = [IO.File]::ReadAllText($settings, $Utf8)
    if ($raw.Trim()) {
      $cur = $raw | ConvertFrom-Json
      $changed = $false
      # chaves que o Claude+ grava ou ja gravou (v2: model opus; v1: model sonnet, advisorModel opus)
      foreach ($par in @(@('model', 'opus'), @('model', 'sonnet'), @('advisorModel', 'opus'))) {
        $k = $par[0]
        if ($cur.PSObject.Properties[$k] -and $cur.$k -eq $par[1]) { $cur.PSObject.Properties.Remove($k); $changed = $true }
      }
      if ($cur.PSObject.Properties['env'] -and $cur.env.PSObject.Properties['CLAUDE_CODE_SUBAGENT_MODEL'] -and $cur.env.CLAUDE_CODE_SUBAGENT_MODEL -eq 'haiku') {
        $cur.env.PSObject.Properties.Remove('CLAUDE_CODE_SUBAGENT_MODEL'); $changed = $true
        if (@($cur.env.PSObject.Properties).Count -eq 0) { $cur.PSObject.Properties.Remove('env') }
      }
      if ($changed -and @($cur.PSObject.Properties).Count -eq 0) {
        Remove-Item -Path $settings -Force
        Write-Host "  ok Ajustes do Claude+ retirados ($settings ficou vazio e foi apagado)" -ForegroundColor Green
      } elseif ($changed) {
        Remove-TypeData System.Array -ErrorAction SilentlyContinue
        [IO.File]::WriteAllText($settings, ($cur | ConvertTo-Json -Depth 64) + "`n", $Utf8)
        Write-Host "  ok Ajustes do Claude+ retirados de $settings" -ForegroundColor Green
      }
    }
  }

  Write-Host ''
  Write-Host '  Claude+ removido. Os backups *.antes-claude-plus.bak, se existirem, ficaram onde estavam.'
  Write-Host ''
}

Uninstall-ClaudePlus
