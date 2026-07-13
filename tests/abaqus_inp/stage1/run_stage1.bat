@echo off
setlocal
cd /d "%~dp0"
echo [1/3] Running Abaqus built-in elastic reference...
call abaqus job=single_elastic_builtin input=single_elastic_builtin.inp interactive
if errorlevel 1 goto :failed
echo [2/3] Running Stage 1 elastic UMAT...
call abaqus job=single_elastic_umat input=single_elastic_umat.inp user=../../../src/stage1_elastic/umat_elastic_v1.for interactive
if errorlevel 1 goto :failed
echo [3/3] Comparing final ODB results...
call abaqus python compare_stage1.py
if errorlevel 1 goto :failed
echo Stage 1 verification PASSED.
exit /b 0
:failed
echo Stage 1 verification FAILED. Review the Abaqus log, msg, dat, and sta files.
exit /b 1

