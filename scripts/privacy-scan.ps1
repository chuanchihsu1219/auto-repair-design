# Fails if a publishable file mentions anything from the private projects.
# Terms live in privacy-terms.local.txt (gitignored), one per line.
$root = Split-Path $PSScriptRoot -Parent
$termsFile = Join-Path $PSScriptRoot 'privacy-terms.local.txt'
if (-not (Test-Path $termsFile)) { Write-Error "missing $termsFile"; exit 2 }
$terms = Get-Content $termsFile -Encoding utf8 | Where-Object { $_.Trim() -and -not $_.StartsWith('#') -and ($_.Trim().Length -ge 4 -or $_ -notmatch '^[\x20-\x7E]+$') }  # short ASCII ids give false hits
if (Test-Path (Join-Path $root '.git')) {
    $files = git -C $root ls-files --cached --others --exclude-standard
} else {
    # Before git init: walk the tree, skipping what .gitignore keeps local
    $skip = 'skills[\\/]auto-repair-design[\\/]local[\\/](?!preferences\.example\.md)|results[\\/]\.drafts|sources\.local\.toml|privacy-terms\.local\.txt|__pycache__'
    $files = Get-ChildItem $root -Recurse -File | ForEach-Object { $_.FullName.Substring($root.Length + 1) } | Where-Object { $_ -notmatch $skip }
}
$hits = @()
foreach ($f in $files) {
    $path = Join-Path $root $f
    if (-not (Test-Path $path -PathType Leaf)) { continue }
    $text = Get-Content $path -Raw -Encoding utf8
    foreach ($t in $terms) {
        $pattern = if ($t -match '^[\x20-\x7E]+$') { '(?<![A-Za-z0-9])' + [regex]::Escape($t) + '(?![A-Za-z0-9])' } else { [regex]::Escape($t) }
        if ($text -and [regex]::IsMatch($text, $pattern, 'IgnoreCase')) { $hits += "${f}: $t" }
    }
}
if ($hits) { $hits | ForEach-Object { Write-Output "HIT $_" }; exit 1 }
Write-Output "privacy scan clean ($($files.Count) files, $($terms.Count) terms)"
