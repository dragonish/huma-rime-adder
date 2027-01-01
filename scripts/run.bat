:: 运行猛击虎码加词器并自动重新部署小狼毫输入法程序

@echo off
setlocal

echo 运行猛击虎码加词器...

:: 程序退出阶段可能被 weasel.dll 带崩，导致真实退出码丢失
:: 由程序在退出前把真实退出码写入该文件，脚本优先读取它
set "HUMA_RC_FILE=%TEMP%\huma-rime-adder.rc"
del /q "%HUMA_RC_FILE%" >nul 2>nul

:: 检查是否有参数传递
if not "%~1"=="" (
    :: 如果有参数，将参数传递给 huma-rime-adder.exe
    huma-rime-adder.exe -i %~1
) else (
    :: 如果没有参数则直接调用
    huma-rime-adder.exe
)
set "rc=%errorlevel%"

if exist "%HUMA_RC_FILE%" (
  set /p rc=<"%HUMA_RC_FILE%"
  del /q "%HUMA_RC_FILE%" >nul 2>nul
)

:: ExitCode: 0=SUCCESS 1=ERROR 3=NOTHING 4=FORCE_EXIT
if "%rc%"=="1" (
  echo huma-rime-adder.exe 返回了错误代码 1（异常退出），暂停执行...
  pause
  exit /b 1
)
if "%rc%"=="4" (
  echo 程序被强制退出（退出代码 4），本次更改未写入，跳过重新部署。
  goto :end
)
if "%rc%"=="3" (
  echo 程序正常结束但无实际操作（退出代码 3），跳过重新部署。
  goto :end
)
if not "%rc%"=="0" (
  echo 警告: 程序异常终止（退出代码 %rc%），可能是在写入前崩溃；继续尝试重新部署...
)

echo 重新部署小狼毫输入法...
for /d %%i in ("C:\Program Files (x86)\Rime\weasel-*") do (
  if exist "%%i\WeaselDeployer.exe" (
    echo 发现小狼毫输入法程序在 "%%i\WeaselDeployer.exe"
    echo 开始重新部署小狼毫输入法...
    "%%i\WeaselDeployer.exe" /deploy
    echo 重新部署小狼毫输入法完成
    goto :end
  )
)
echo 无法找到小狼毫输入法程序
pause
:end
endlocal
