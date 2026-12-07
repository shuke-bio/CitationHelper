# 打包后瘦身：删除运行时不使用的模型、开发头文件与无关库。
$ErrorActionPreference = "SilentlyContinue"
$root = Join-Path $PSScriptRoot "..\dist\文献引用助手\_internal"
if (-not (Test-Path $root)) { Write-Output "SKIP: $root 不存在"; exit 0 }

$targets = @(
    "pymupdf\layout",          # ONNX 版面分析模型，仅用文本抽取时不需要
    "pymupdf\mupdf-devel",     # 开发头文件
    "PIL",                     # 未使用 Pillow
    "numpy", "numpy.libs",     # 未使用 numpy
    "PySide6\Qt6Quick.dll",
    "PySide6\Qt6Qml.dll",
    "PySide6\Qt6QmlModels.dll",
    "PySide6\Qt6QuickControls2.dll",
    "PySide6\Qt6QuickWidgets.dll"
)

foreach ($t in $targets) {
    $p = Join-Path $root $t
    if (Test-Path $p) {
        Remove-Item $p -Recurse -Force
        Write-Output "removed $t"
    }
}

$s = (Get-ChildItem (Join-Path $PSScriptRoot "..\dist") -Recurse -File | Measure-Object Length -Sum).Sum
Write-Output ("now {0:N1} MB" -f ($s / 1MB))
