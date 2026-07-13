@echo off
setlocal
echo Removing Abaqus-generated files from:
echo %CD%
for %%E in (abq com dat fil 023 lck log mdl msg odb pac prt res sel sim sta stt) do del /q "*.%%E" 2>nul
echo Cleanup complete.

