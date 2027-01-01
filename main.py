#!/usr/bin/env python

import os
import sys

from loguru import logger

from app.application import Application
from common.file import getProgramPath
from config.args import parseArgsWithConfig
from controller.controller import AdderController
from data.version import APP_VERSION
from log.manager import LogManager
from model.calc import CalcModel
from type.status import ExitCode
from window.window import AdderWindow

if __name__ == "__main__":
    # 使用支持配置文件的解析函数
    config = parseArgsWithConfig()

    # TIP: 去除 Qt 的字体回退警告日志
    os.environ["QT_LOGGING_RULES"] = "qt.qpa.fonts=false"
    LogManager.setupLogging(level=config["log"])

    logger.info(f"猛击虎码加词器(v{APP_VERSION})开始运行...")

    # 设定工作目录
    workDir = getProgramPath()  # 使用程序原始目录作为默认工作目录
    if config["work"]:
        if os.path.exists(config["work"]) and os.path.isdir(config["work"]):
            workDir = config["work"]
        else:
            logger.warning("指定的工作目录不存在: {}", config["work"])

    os.chdir(workDir)
    logger.info("工作目录: {}", workDir)

    model = CalcModel(workDir, config["tigress"])

    errFile = model.fileChecker()
    if len(errFile) > 0:
        logger.error("没有找到码表文件: {}", errFile)
        logger.error("缺失码表文件，程序结束运行，退出代码: {}", ExitCode.ERROR.value)
        sys.exit(ExitCode.ERROR.value)  # IMP: 退出程序

    if config["encode"] or config["tinyPinyinTable"] or config["tinyPinyinTip"]:
        exitCode = ExitCode.NOTHING
        if config["encode"] and model.encodeFile(config["encode"]):
            exitCode = model.writer()
        if config["tinyPinyinTable"] and model.tinyPinyinTable():
            exitCode = ExitCode.SUCCESS
        if config["tinyPinyinTip"] and model.tinyOpenCCPinyin():
            exitCode = ExitCode.SUCCESS

        logger.info("程序结束运行，退出代码: {}", exitCode.value)
        sys.exit(exitCode.value)

    adderApp = Application.initialize(sys.argv)
    adderWindow = AdderWindow()
    controller = AdderController(model=model, view=adderWindow)
    adderWindow.show()

    if config["input"]:
        controller.encodeWord(config["input"])

    exitCode = adderApp.exec()

    # 将真实退出码落盘到脚本指定的文件，避免进程退出阶段异常覆盖退出码
    rcFile = os.environ.get("HUMA_RC_FILE")
    if rcFile:
        try:
            with open(rcFile, "w", encoding="utf-8") as f:
                f.write(str(exitCode))
        except OSError:
            pass

    sys.exit(exitCode)
