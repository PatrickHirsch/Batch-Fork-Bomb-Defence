REM Attack script authored by Jonathan Jones
:loop
start /max "sillycat" cmd /c "curl.exe sillycat.cc & pause"
timeout /t 5
goto loop
