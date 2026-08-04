param(
    [string]$file1,
    [string]$sheet1,
    [string]$file2,
    [string]$sheet2,
    [string]$out_file
)

#set pybin=%~dp0venv\Scripts\python

$pybin = Join-Path -Path $PSScriptRoot -ChildPath "venv\Scripts\python.exe"
$py_script= Join-Path -Path $PSScriptRoot -ChildPath ".\xlsx_diff.py"




function start_simple() {
    & $pybin $py_script --file1 $file1 --sheet1 $sheet1 --file2 $file2 --sheet2 $sheet2 --output-xlsx $out_file
}

Write-Host "file1=$file1, sheet1=$sheet1, file2=$file2, sheet2=$sheet2, out_file=$out_file"

start_simple