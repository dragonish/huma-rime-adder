#!/bin/bash

set -euo pipefail

pyinstaller -y --clean huma-rime-adder.spec

# 模板供用户按需复制为 config.ini，程序不会自动读取 .template 文件
cp config.ini.template dist/huma-rime-adder/
