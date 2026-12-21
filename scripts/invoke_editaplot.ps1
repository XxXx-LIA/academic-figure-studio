# Forward CLI arguments to a trusted, installed EditaPlot launcher.
# Example: & ./scripts/invoke_editaplot.ps1 doctor
$ErrorActionPreference = 'Stop'
$root = $env:EDITAPLOT_SKILL_DIR
if (-not $root) {
    $homeDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
    $root = Join-Path $homeDir 'skills/editaplot'
}
$launcher = Join-Path $root 'editaplot.cmd'
if (-not (Test-Path -LiteralPath $launcher -PathType Leaf)) {
    throw 'Set EDITAPLOT_SKILL_DIR to the trusted installed EditaPlot skill directory.'
}
$previous = $env:EDITAPLOT_PYTHON
try {
    $config = Join-Path $root '.editaplot-local.json'
    if (-not $previous -and (Test-Path -LiteralPath $config -PathType Leaf)) {
        $engine = (Get-Content -LiteralPath $config -Raw -Encoding utf8 | ConvertFrom-Json).engine_home
        if ($engine -and [IO.Path]::IsPathRooted($engine)) {
            $managed = Join-Path $engine '.editaplot-venv/Scripts/python.exe'
            if (Test-Path -LiteralPath $managed -PathType Leaf) {
                $env:EDITAPLOT_PYTHON = $managed
            }
        }
    }
    & $launcher @args
    $status = $LASTEXITCODE
} finally {
    $env:EDITAPLOT_PYTHON = $previous
}
exit $status
