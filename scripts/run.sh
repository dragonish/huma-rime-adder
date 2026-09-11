#!/bin/bash

# macOS 运行猛击虎码加词器并自动重新部署鼠须管输入法程序
echo 运行猛击虎码加词器...

squirrel="/Library/Input Methods/Squirrel.app/Contents/MacOS/Squirrel"

if [ $# -gt 0 ]; then
  echo 带参数运行...
  ./huma-rime-adder -i "$1"
else
  ./huma-rime-adder
fi

code=$?
if [ "$code" -eq 0 ]; then
  echo 重新部署鼠须管输入法...
  "$squirrel" --reload
  echo 重新部署鼠须管输入法完成
elif [ "$code" -eq 1 ]; then
  echo huma-rime-adder 执行失败，退出码为 $code，停止执行...
  exit 1
fi
