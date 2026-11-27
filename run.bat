@echo off
setlocal
pushd "%~dp0"
python src\assemble_ir.py --source examples\specification.json --output build\specification.bin --test
set "result=%ERRORLEVEL%"
popd
exit /b %result%