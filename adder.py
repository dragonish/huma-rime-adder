#!/usr/bin/env python
# coding: utf-8

import sys
import os
import io
import re
import copy
import base64
import tempfile
import shutil
import argparse
import configparser
from typing import cast, Iterable, TypedDict
from loguru import logger
from pypinyin import lazy_pinyin, Style
from PyQt6.QtCore import (
    pyqtSignal,
    QAbstractTableModel,
    QByteArray,
    QMimeData,
    QModelIndex,
    QObject,
    Qt,
)
from PyQt6.QtGui import QCloseEvent, QIcon, QPixmap, QShowEvent
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QGridLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QPushButton,
    QSizePolicy,
    QSpinBox,
    QStatusBar,
    QTableView,
    QTabWidget,
    QWidget,
)

APP_VERSION = "2.5.0"

WINDOW_WIDTH = 520
WINDOW_HEIGHT = 400

BUTTON_BLUE = """
    QPushButton { background-color: #1668dc; color: #ffffff; }
    QPushButton:hover { background-color: #3c89e8; }
    """

BUTTON_RED = """
    QPushButton { background-color: #dc4446; color: #ffffff; }
    QPushButton:hover { background-color: #e86e6b; }
    """

ICON = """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"""

# ? 去除 Qt 的字体回退警告日志
os.environ["QT_LOGGING_RULES"] = "qt.qpa.fonts=false"
adderApp = QApplication([])


class Columns(TypedDict):
    text: int
    code: int
    weight: int


class CodeUnit(TypedDict):
    word: str
    weight: int
    source: str


class CodeTableUnit(CodeUnit):
    range: bool


class EncodeResult(TypedDict):
    cleanWord: str
    isEnglish: bool
    code: str
    weight: int
    range: bool


class CacheUnit(TypedDict):
    word: str
    code: str
    weight: int | str


class EnglishUnit(TypedDict):
    word: str
    code: str


class SymbolsUnit(TypedDict):
    comment: str
    symbols: list[str]


class TigressFiles(TypedDict):
    tigressMain: str
    tigressSimple: str
    tigressPhrases: str
    tigressCharacters: str
    charset: str
    pinyin: str
    openccPinyin: str
    english: str
    name: str
    emoji: str
    symbols: str


class ColumnsModel:
    """码表列解析模型"""

    def __init__(self) -> None:
        self.dict: Columns = {"text": -1, "code": -1, "weight": -1}
        self.str = ""
        self.isCompleted = False
        self._columnsScope = False

    def _parseColumns(self, line: str) -> None:
        """解析列配置

        Args:
            line (str): 行内容
        """
        if line.startswith("- text"):
            self.dict["text"] = max(cast(Iterable[int], self.dict.values())) + 1
        elif line.startswith("- code"):
            self.dict["code"] = max(cast(Iterable[int], self.dict.values())) + 1
        elif line.startswith("- weight"):
            self.dict["weight"] = max(cast(Iterable[int], self.dict.values())) + 1

        self._columnsScope = not (max(cast(Iterable[int], self.dict.values())) == 2)

    def _setFormatStr(self) -> None:
        """获取格式化字符串"""
        inputList: list[str] = []
        for i in range(3):
            if self.dict["text"] == i:
                inputList.append("{text}")
            elif self.dict["code"] == i:
                inputList.append("{code}")
            elif self.dict["weight"] == i:
                inputList.append("{weight}")
        self.str = "\t".join(inputList)

    def lineHandler(self, line: str) -> None:
        """行处理器

        Args:
            line (str): 行内容
        """
        if line == "...":
            self.isCompleted = True
            self._setFormatStr()
            return

        if line == "columns:":
            self._columnsScope = True
            return

        if self._columnsScope:
            self._parseColumns(line)


class WordTableModel(QAbstractTableModel):
    """重码词条的表格模型"""

    def __init__(self) -> None:
        super().__init__()
        self._data: list[CodeTableUnit] = []

    def _getColKey(self, index: QModelIndex):
        colKey = "word"
        match index.column():
            case 0:
                colKey = "word"
            case 1:
                colKey = "weight"
            case 2:
                colKey = "source"
            case 3:
                colKey = "range"
        return colKey

    def rowCount(self, parent=None) -> int:
        return len(self._data)

    def columnCount(self, parent=None) -> int:
        return 4

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None
        value = self._data[index.row()][self._getColKey(index)]
        if isinstance(value, bool):
            return "是" if value else "否"
        return str(value)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None
        if orientation == Qt.Orientation.Horizontal:
            # 设置列标题
            match section:
                case 0:
                    return "词条"
                case 1:
                    return "权重"
                case 2:
                    return "来源"
                case 3:
                    return "常用"
        elif orientation == Qt.Orientation.Vertical:
            return str(section + 1)
        return None

    def setData(self, index, value, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.EditRole:
            self._data[index.row()][self._getColKey(index)] = value
            self.dataChanged.emit(index, index, [role])
            return True
        return False

    def flags(self, index):
        return Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsEnabled

    def updateData(self, newData: list[CodeTableUnit]) -> None:
        """更新数据

        Args:
            new_data (list[CodeTableUnit]): 新数据
        """
        self.beginResetModel()
        self._data = newData
        self.endResetModel()

    def clearData(self) -> None:
        """清空数据"""
        self.beginResetModel()
        self._data = []
        self.endResetModel()


class OpenCCTableModel(QAbstractTableModel):
    """OpenCC 配置的表格模式"""

    def __init__(self, colName: str, replaceSpace=False) -> None:
        super().__init__()
        self._data: list[str] = []
        self._colName = colName
        self._replaceSpace = replaceSpace

    def rowCount(self, parent=None) -> int:
        return len(self._data)

    def columnCount(self, parent=None) -> int:
        return 1

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None
        value = self._data[index.row()]
        if self._replaceSpace:
            return re.sub(r"&nbsp;", " ", value)
        return value

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role != Qt.ItemDataRole.DisplayRole:
            return None
        if orientation == Qt.Orientation.Horizontal:
            # 设置列标题
            match section:
                case 0:
                    return self._colName
        elif orientation == Qt.Orientation.Vertical:
            return str(section + 1)
        return None

    def setData(self, index, value, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.EditRole:
            self._data[index.row()] = value
            self.dataChanged.emit(index, index, [role])
            return True
        return False

    def insertRows(self, row, count, parent=QModelIndex()):
        if row < 0 or row > self.rowCount() or count < 1:
            return False
        self.beginInsertRows(parent, row, row + count - 1)
        for i in range(count):
            self._data.insert(row, "")
        self.endInsertRows()
        return True

    def flags(self, index):
        defaultFlags = super().flags(index)
        if index.isValid():
            return (
                defaultFlags
                | Qt.ItemFlag.ItemIsDragEnabled
                | Qt.ItemFlag.ItemIsDropEnabled
                | Qt.ItemFlag.ItemIsSelectable
                | Qt.ItemFlag.ItemIsEnabled
            )
        return defaultFlags | Qt.ItemFlag.ItemIsDropEnabled

    def supportedDropActions(self):
        return Qt.DropAction.MoveAction

    def canDropMimeData(self, data, action, row, column, parent):
        return True

    def mimeTypes(self):
        return ["application/x-myapp-row"]

    def mimeData(self, indexes):
        mimeData = QMimeData()
        encodedData = QByteArray()
        rows = sorted(set(index.row() for index in indexes))
        # 传输被拖动行的行号
        encodedData.append(",".join(str(r) for r in rows).encode())
        mimeData.setData("application/x-myapp-row", encodedData)
        return mimeData

    def dropMimeData(self, mimeData, action, row, column, parent):
        if action == Qt.DropAction.IgnoreAction:
            return False
        if not mimeData.hasFormat("application/x-myapp-row"):
            return False

        if row == -1:
            if parent.isValid():
                row = parent.row()  # 拖动至行条目内部时，视为移动至其上方
            else:
                return False

        encodedData = mimeData.data("application/x-myapp-row")
        rowsStr = bytes(encodedData).decode()
        rows = list(map(int, rowsStr.split(",")))

        # 取所有源行的数据
        movingRws = [self._data[r] for r in rows]

        # 删除旧行，从后往前
        for r in sorted(rows, reverse=True):
            self.beginRemoveRows(QModelIndex(), r, r)
            del self._data[r]
            self.endRemoveRows()

        # 计算插入位置，如果移除行在目标行前，需相应调整目标行索引
        offset = sum(1 for r in rows if r < row)
        insertRow = row - offset
        if insertRow < 0:
            insertRow = 0

        # 插入新行
        for i, row_data in enumerate(movingRws):
            self.beginInsertRows(QModelIndex(), insertRow + i, insertRow + i)
            self._data.insert(insertRow + i, row_data)
            self.endInsertRows()
        return True

    def updateData(self, newData: list[str]) -> None:
        """更新数据

        Args:
            new_data (list[str]): 新数据
        """
        self.beginResetModel()
        self._data = newData
        self.endResetModel()

    def clearData(self) -> None:
        """清空数据"""
        self.beginResetModel()
        self._data = []
        self.endResetModel()

    def appendRow(self, strData: str):
        """在末尾插入数据"""
        row = self.rowCount()
        if not self.insertRows(row, 1):
            return False
        self._data[row] = strData
        index = self.index(row, 0)
        self.dataChanged.emit(index, index, [Qt.ItemDataRole.DisplayRole])
        return True

    def removeRow(self, row, parent=QModelIndex()):
        """删除行数据"""
        self.beginRemoveRows(parent, row, row)
        del self._data[row]
        self.endRemoveRows()
        return True

    def getData(self):
        """获取数据"""
        return copy.deepcopy(self._data)


class NoFoucsButton(QPushButton):
    """无焦点按钮"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)


class CustomWidthInput(QLineEdit):
    """自定义宽度输入框"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)


class OpenCCTableView(QTableView):
    """OpenCC 配置的表格视图"""

    def __init__(self, model: OpenCCTableModel) -> None:
        super().__init__()
        self._model = model

        self.setModel(model)
        self._custom()

    def _custom(self) -> None:
        """自定义视图显示和实现元素拖动"""
        self.setColumnWidth(0, 400)

        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setDragDropOverwriteMode(False)
        self.setDragDropMode(
            QAbstractItemView.DragDropMode.InternalMove
        )  # 允许内部移动
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        # 设置视图支持右键菜单
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._openMenu)

    def _openMenu(self, pos):
        """右键菜单"""
        index = self.indexAt(pos)
        if not index.isValid():
            return

        viewport = self.viewport()
        if viewport:
            menu = QMenu()
            deleteAction = menu.addAction("删除行")

            row = index.row()
            action = menu.exec(viewport.mapToGlobal(pos))

            match action:
                case deleteAction:
                    self._model.removeRow(row)


class AdderWindow(QMainWindow):
    """加词器主窗口"""

    closeSignal = pyqtSignal(bool)  # 关闭信号，参数表示是否强制退出

    def __init__(self) -> None:
        super().__init__()

        self._forceExitState = False

        self.setWindowTitle(f"猛击虎码加词器 v{APP_VERSION}")
        iconData = base64.b64decode(ICON)
        pixmap = QPixmap()
        pixmap.loadFromData(iconData)
        self.setWindowIcon(QIcon(pixmap))
        self.setFixedSize(WINDOW_WIDTH, WINDOW_HEIGHT)
        self._tabWidget = QTabWidget(self)
        self.setCentralWidget(self._tabWidget)
        self._createWordTab()
        self._createNameTab()
        self._createEmojiTab()
        self._createSymbolsTab()
        self._createOtherTab()
        self._createStatusBar()

    def _createWordTab(self):
        """创建词条标签页"""
        wordWindow = QWidget(self)
        wordLayout = QGridLayout()

        wordLayout.addWidget(QLabel("新词:"), 0, 0)
        self._wordInput = CustomWidthInput()
        wordLayout.addWidget(self._wordInput, 0, 1)
        self._rangeLabel = QLabel("")
        wordLayout.addWidget(self._rangeLabel, 0, 2)
        self.encodeButton = NoFoucsButton("编码")
        self._wordInput.returnPressed.connect(self.encodeButton.click)
        wordLayout.addWidget(self.encodeButton, 0, 3)
        self.addButton = NoFoucsButton("添加")
        self.addButton.setStyleSheet(BUTTON_BLUE)
        wordLayout.addWidget(self.addButton, 0, 4)
        clearButton = NoFoucsButton("清空")
        clearButton.setStyleSheet(BUTTON_RED)
        clearButton.clicked.connect(self.clear)
        wordLayout.addWidget(clearButton, 0, 5)

        wordLayout.addWidget(QLabel("编码:"), 1, 0)
        self._codeInput = CustomWidthInput()
        wordLayout.addWidget(self._codeInput, 1, 1)
        self.queryButton = NoFoucsButton("查询")
        self._codeInput.returnPressed.connect(self.queryButton.click)
        wordLayout.addWidget(self.queryButton, 1, 2)
        self.simpleButton = NoFoucsButton("简码")
        wordLayout.addWidget(self.simpleButton, 1, 3)
        self.indentButton = NoFoucsButton("缩进")
        wordLayout.addWidget(self.indentButton, 1, 4)

        wordLayout.addWidget(QLabel("权重:"), 2, 0)
        self._weightInput = QSpinBox()
        self._weightInput.setMaximum(268435455)
        wordLayout.addWidget(self._weightInput, 2, 1)
        self.topButton = NoFoucsButton("置顶")
        wordLayout.addWidget(self.topButton, 2, 2)
        zeroButton = NoFoucsButton("清零")
        zeroButton.clicked.connect(self._clearWeight)
        wordLayout.addWidget(zeroButton, 2, 3)
        self.maxButton = NoFoucsButton("最大")
        wordLayout.addWidget(self.maxButton, 2, 4)
        self.minButton = NoFoucsButton("最小")
        wordLayout.addWidget(self.minButton, 2, 5)

        wordLayout.addWidget(QLabel("重码:"), 3, 0)
        wordTableView = QTableView()
        self._wordTableModel = WordTableModel()
        wordTableView.setModel(self._wordTableModel)
        wordTableView.setColumnWidth(0, 145)
        wordTableView.setColumnWidth(2, 120)
        wordTableView.setColumnWidth(3, 40)
        wordLayout.addWidget(wordTableView, 3, 1, 1, 6)

        wordWindow.setLayout(wordLayout)
        self._tabWidget.addTab(wordWindow, "词条")

    def _createNameTab(self):
        """创建原名标签页"""
        nameWindow = QWidget(self)
        nameLayout = QGridLayout()

        nameLayout.addWidget(QLabel("译名:"), 0, 0)
        self._transNameInput = CustomWidthInput()
        nameLayout.addWidget(self._transNameInput, 0, 1)
        self.nameQueryButton = NoFoucsButton("查询")
        self._transNameInput.returnPressed.connect(self.nameQueryButton.click)
        nameLayout.addWidget(self.nameQueryButton, 0, 2)
        clearTransNameButton = NoFoucsButton("清除")
        clearTransNameButton.clicked.connect(self._clearTransName)
        nameLayout.addWidget(clearTransNameButton, 0, 3)
        self.nameDoneButton = NoFoucsButton("完成")
        self.nameDoneButton.setStyleSheet(BUTTON_BLUE)
        nameLayout.addWidget(self.nameDoneButton, 0, 4)
        nameClearButton = NoFoucsButton("清空")
        nameClearButton.setStyleSheet(BUTTON_RED)
        nameClearButton.clicked.connect(self.clearName)
        nameLayout.addWidget(nameClearButton, 0, 5)

        nameLayout.addWidget(QLabel("名称:"), 1, 0)
        self._oriNameInput = CustomWidthInput()
        nameLayout.addWidget(self._oriNameInput, 1, 1)
        insertNameButton = NoFoucsButton("插入")
        self._oriNameInput.returnPressed.connect(insertNameButton.click)
        insertNameButton.clicked.connect(self._insertName)
        nameLayout.addWidget(insertNameButton, 1, 2)
        clearOriNameButton = NoFoucsButton("清除")
        clearOriNameButton.clicked.connect(self._clearOriName)
        nameLayout.addWidget(clearOriNameButton, 1, 3)

        nameLayout.addWidget(QLabel("原名:"), 2, 0)
        self._nameTableModel = OpenCCTableModel("原名", True)
        nameTableView = OpenCCTableView(self._nameTableModel)
        nameLayout.addWidget(nameTableView, 2, 1, 1, 6)

        nameWindow.setLayout(nameLayout)
        self._tabWidget.addTab(nameWindow, "原名")

    def _createEmojiTab(self):
        """创建表情标签页"""
        emojiWindow = QWidget(self)
        emojiLayout = QGridLayout()

        emojiLayout.addWidget(QLabel("文本:"), 0, 0)
        self._emojiTextInput = CustomWidthInput()
        emojiLayout.addWidget(self._emojiTextInput, 0, 1)
        self.emojiQueryButton = NoFoucsButton("查询")
        self._emojiTextInput.returnPressed.connect(self.emojiQueryButton.click)
        emojiLayout.addWidget(self.emojiQueryButton, 0, 2)
        clearEmojiTextButton = NoFoucsButton("清除")
        clearEmojiTextButton.clicked.connect(self._clearEmojiText)
        emojiLayout.addWidget(clearEmojiTextButton, 0, 3)
        self.emojiDoneButton = NoFoucsButton("完成")
        self.emojiDoneButton.setStyleSheet(BUTTON_BLUE)
        emojiLayout.addWidget(self.emojiDoneButton, 0, 4)
        emojiClearButton = NoFoucsButton("清空")
        emojiClearButton.setStyleSheet(BUTTON_RED)
        emojiClearButton.clicked.connect(self.clearEmoji)
        emojiLayout.addWidget(emojiClearButton, 0, 5)

        emojiLayout.addWidget(QLabel("表情:"), 1, 0)
        self._emojiInput = CustomWidthInput()
        emojiLayout.addWidget(self._emojiInput, 1, 1)
        insertEmojiButton = NoFoucsButton("插入")
        self._emojiInput.returnPressed.connect(insertEmojiButton.click)
        insertEmojiButton.clicked.connect(self._insertEmoji)
        emojiLayout.addWidget(insertEmojiButton, 1, 2)
        clearEmojiButton = NoFoucsButton("清除")
        clearEmojiButton.clicked.connect(self._clearEmoji)
        emojiLayout.addWidget(clearEmojiButton, 1, 3)

        emojiLayout.addWidget(QLabel("列表:"), 2, 0)
        self._emojiTableModel = OpenCCTableModel("表情")
        emojiTableView = OpenCCTableView(self._emojiTableModel)
        emojiLayout.addWidget(emojiTableView, 2, 1, 1, 6)

        emojiWindow.setLayout(emojiLayout)
        self._tabWidget.addTab(emojiWindow, "表情")

    def _createSymbolsTab(self):
        """创建符号标签页"""
        symbolsWindow = QWidget(self)
        symbolsLayout = QGridLayout()

        symbolsLayout.addWidget(QLabel("编码:"), 0, 0)
        self._symbolsCodeInput = CustomWidthInput()
        symbolsLayout.addWidget(self._symbolsCodeInput, 0, 1)
        self.symbolsQueryButton = NoFoucsButton("查询")
        self._symbolsCodeInput.returnPressed.connect(self.symbolsQueryButton.click)
        symbolsLayout.addWidget(self.symbolsQueryButton, 0, 2)
        clearSymbolsCodeButton = NoFoucsButton("清除")
        clearSymbolsCodeButton.clicked.connect(self._clearSymbolsCode)
        symbolsLayout.addWidget(clearSymbolsCodeButton, 0, 3)
        self.symbolsDoneButton = NoFoucsButton("完成")
        self.symbolsDoneButton.setStyleSheet(BUTTON_BLUE)
        symbolsLayout.addWidget(self.symbolsDoneButton, 0, 4)
        symbolsClearButton = NoFoucsButton("清空")
        symbolsClearButton.setStyleSheet(BUTTON_RED)
        symbolsClearButton.clicked.connect(self.clearSymbols)
        symbolsLayout.addWidget(symbolsClearButton, 0, 5)

        symbolsLayout.addWidget(QLabel("符号:"), 1, 0)
        self._symbolsUnitInput = CustomWidthInput()
        symbolsLayout.addWidget(self._symbolsUnitInput, 1, 1)
        insertSymbolsButton = NoFoucsButton("插入")
        self._symbolsUnitInput.returnPressed.connect(insertSymbolsButton.click)
        insertSymbolsButton.clicked.connect(self._insertSymbols)
        symbolsLayout.addWidget(insertSymbolsButton, 1, 2)
        clearSymbolsUnitButton = NoFoucsButton("清除")
        clearSymbolsUnitButton.clicked.connect(self._clearSymbolsUnit)
        symbolsLayout.addWidget(clearSymbolsUnitButton, 1, 3)

        symbolsLayout.addWidget(QLabel("注释:"), 2, 0)
        self._symbolsCommentInput = CustomWidthInput()
        symbolsLayout.addWidget(self._symbolsCommentInput, 2, 1)
        clearSymbolsCommentButton = NoFoucsButton("清除")
        clearSymbolsCommentButton.clicked.connect(self._clearSymbolsComment)
        symbolsLayout.addWidget(clearSymbolsCommentButton, 2, 2)

        symbolsLayout.addWidget(QLabel("列表:"), 3, 0)
        self._symbolsTableModel = OpenCCTableModel("符号")
        symbolsTableView = OpenCCTableView(self._symbolsTableModel)
        symbolsLayout.addWidget(symbolsTableView, 3, 1, 1, 6)

        symbolsWindow.setLayout(symbolsLayout)
        self._tabWidget.addTab(symbolsWindow, "符号")

    def _createOtherTab(self):
        """创建其他标签页"""
        otherWindow = QWidget(self)
        otherLayout = QGridLayout()

        forceExitButton = NoFoucsButton("强制退出")
        forceExitButton.setStyleSheet(BUTTON_RED)
        forceExitButton.clicked.connect(self._forceExit)
        otherLayout.addWidget(forceExitButton, 0, 0)

        otherWindow.setLayout(otherLayout)
        self._tabWidget.addTab(otherWindow, "其他")

    def _createStatusBar(self):
        self._status = QStatusBar()
        self._status.setSizeGripEnabled(False)
        self._status.showMessage("等待操作中...")
        self.setStatusBar(self._status)

    def showEvent(self, event: QShowEvent):
        """重写窗口显示事件"""
        super().showEvent(event)
        # 使输入框在窗口显示后获得焦点
        self._wordInput.setFocus()

    def closeEvent(self, event: QCloseEvent):
        """重写窗口关闭事件，以处理文件写入和退出状态码

        Args:
            event (QCloseEvent): 事件
        """
        super().closeEvent(event)
        self.closeSignal.emit(self._forceExitState)  # 触发关闭信号

    def _forceExit(self) -> None:
        """强制退出"""
        self._forceExitState = True
        logger.debug("强制退出程序")
        self.close()

    def _clearWeight(self) -> None:
        """清零权重值"""
        self._weightInput.setValue(0)

    def _clearTransName(self) -> None:
        """清除译名"""
        self._transNameInput.clear()

    def _insertName(self) -> None:
        """插入原名"""
        name = self._oriNameInput.text().strip()
        if name:
            self._nameTableModel.appendRow(name)
            self._oriNameInput.clear()
            self.showMsg("已插入原名")
        else:
            self.showMsg("原名为空，请检查输入")

    def _insertEmoji(self) -> None:
        """插入表情"""
        emoji = self._emojiInput.text().strip()
        if emoji:
            self._emojiTableModel.appendRow(emoji)
            self._emojiInput.clear()
            self.showMsg("已插入表情")
        else:
            self.showMsg("表情为空，请检查输入")

    def _insertSymbols(self) -> None:
        """插入符号"""
        symbol = self._symbolsUnitInput.text().strip()
        if symbol:
            self._symbolsTableModel.appendRow(symbol)
            self._symbolsUnitInput.clear()
            self.showMsg("已插入符号")
        else:
            self.showMsg("符号为空，请检查输入")

    def _clearEmoji(self) -> None:
        """清除表情输入框"""
        self._emojiInput.clear()

    def _clearOriName(self) -> None:
        """清除原名输入框"""
        self._oriNameInput.clear()

    def _clearEmojiText(self) -> None:
        """清除表情文本框内容"""
        self._emojiTextInput.clear()

    def _clearSymbolsCode(self) -> None:
        """清除符号编码输入框"""
        self._symbolsCodeInput.clear()

    def _clearSymbolsUnit(self) -> None:
        """清除符号单元输入框"""
        self._symbolsUnitInput.clear()

    def _clearSymbolsComment(self) -> None:
        """清除符号注释输入框"""
        self._symbolsCommentInput.clear()

    def showMsg(self, msg: str) -> None:
        """设置状态栏内容"""
        self._status.showMessage(msg)

    def clear(self) -> None:
        """清空所有输入"""
        self._wordInput.clear()
        self._codeInput.clear()
        self._weightInput.setValue(0)
        self._wordTableModel.clearData()
        self._rangeLabel.setText("")

    def clearName(self) -> None:
        """清空所有名称输入"""
        self._transNameInput.clear()
        self._oriNameInput.clear()
        self._nameTableModel.clearData()

    def clearEmoji(self) -> None:
        """清空所有表情输入"""
        self._emojiTextInput.clear()
        self._emojiInput.clear()
        self._emojiTableModel.clearData()

    def clearSymbols(self) -> None:
        """清空所有符号输入"""
        self._symbolsCodeInput.clear()
        self._symbolsUnitInput.clear()
        self._symbolsCommentInput.clear()
        self._symbolsTableModel.clearData()

    def getWord(self) -> str:
        """获取词条"""
        return self._wordInput.text().strip()

    def setWord(self, word: str) -> None:
        """设置词条"""
        self._wordInput.setText(word)

    def getCode(self) -> str:
        """获取编码"""
        return self._codeInput.text().strip()

    def setCode(self, code: str) -> None:
        """设置编码"""
        self._codeInput.setText(code)

    def getWeight(self) -> int:
        """获取权重"""
        return self._weightInput.value()

    def setWeight(self, weight: int) -> None:
        """设置权重值"""
        return self._weightInput.setValue(weight)

    def setEncodeInfo(self, info: EncodeResult) -> None:
        """设置编码信息"""
        self._codeInput.setText(info["code"])
        self._weightInput.setValue(info["weight"])
        if info["isEnglish"]:
            self._rangeLabel.setText("英文")
        else:
            if info["range"]:
                self._rangeLabel.setText("常用")
            else:
                self._rangeLabel.setText("全集")

    def setTableData(self, data: list[CodeTableUnit]) -> None:
        """设置重码列表数据"""
        self._wordTableModel.updateData(data)

    def getTransName(self) -> str:
        """获取译名"""
        return self._transNameInput.text().strip()

    def setNameTableData(self, data: list[str]) -> None:
        """设置原名列表数据"""
        self._nameTableModel.updateData(data)

    def getNameTableData(self) -> list[str]:
        """获取原名列表数据"""
        return self._nameTableModel.getData()

    def getEmojiText(self) -> str:
        """获取表情文本"""
        return self._emojiTextInput.text().strip()

    def setEmojiTableData(self, data: list[str]) -> None:
        """设置表情列表数据"""
        self._emojiTableModel.updateData(data)

    def getEmojiTableData(self) -> list[str]:
        """获取表情列表数据"""
        return self._emojiTableModel.getData()

    def getSymbolsCode(self) -> str:
        """获取符号编码"""
        return self._symbolsCodeInput.text().strip()

    def setSymbolsTableData(self, data: list[str]):
        """设置符号列表数据"""
        self._symbolsTableModel.updateData(data)

    def setSymbolsComment(self, comment: str):
        """设置符号的注释"""
        self._symbolsCommentInput.setText(comment)

    def getSymbolsTableData(self) -> list[str]:
        """获取符号列表数据"""
        return self._symbolsTableModel.getData()

    def getSymbolsComment(self) -> str:
        """获取符号的注释"""
        return self._symbolsCommentInput.text().strip()

    def switchToTab(self, index: int) -> None:
        """切换至指定标签页"""
        self._tabWidget.setCurrentIndex(index)


class CalcModel:
    """计算模型"""

    def __init__(
        self,
        workDir: str,
        tigressFiles: TigressFiles,
    ) -> None:
        """构造器

        Args:
            workDir (str): 工作目录
            tigressFiles(TigressFiles): 码表文件路径对象
        """
        self._workDir = workDir

        self._mainSourceName = getTableSource(
            tigressFiles["tigressMain"]
        )  # 主码表源名称
        self._simpleSourceName = getTableSource(
            tigressFiles["tigressSimple"]
        )  # 简词表源名称
        self._phrasesSourceName = getTableSource(
            tigressFiles["tigressPhrases"]
        )  # 词组表源名称
        self._charactersSourceName = getTableSource(
            tigressFiles["tigressCharacters"]
        )  # 单字表源名称

        self._tigressFiles = cast(
            TigressFiles,
            {
                key: os.path.join(self._workDir, str(value))
                for key, value in tigressFiles.items()
            },
        )

        self._characterDict: dict[str, str] = {}  # 单字字典
        self._codeDict: dict[str, list[CodeUnit]] = {}  # 编码字典
        self._englishDict: dict[str, list[str]] = {}  # 英文字典
        self._charset: set[str] = set()  # 字集集合
        self._nameDict: dict[str, list[str]] = {}  # 原名字典
        self._emojiDict: dict[str, list[str]] = {}  # 表情字典
        self._symbolsDict: dict[str, SymbolsUnit] = {}  # 符号字典

        self._isParseTigress = False  # 是否已解析虎码码表
        self._isParseEnglish = False  # 是否已解析英文码表
        self._isParseName = False  # 是否已解析原名码表
        self._isParseEmoji = False  # 是否已解析表情码表
        self._isParseSymbols = False  # 是否已解析符号码表

        self._tigressCached: list[CacheUnit] = []  # 虎码词条缓存
        self._simpleCached: list[CacheUnit] = []  # 简码缓存
        self._phrasesCached: list[CacheUnit] = []  # 词组缓存
        self._charactersCached: list[CacheUnit] = []  # 单字缓存
        self._englishCached: list[EnglishUnit] = []  # 英文缓存
        self._charsetCached: set[str] = set()  # 字集缓存
        self._nameCached: dict[str, list[str]] = {}  # 原名缓存
        self._emojiCached: dict[str, list[str]] = {}  # 表情缓存
        self._symbolsCached: dict[str, SymbolsUnit] = {}  # 符号缓存

        self._deleteCharsTable = str.maketrans(
            "",
            "",
            "!@#$%^&*()-=_+,.！？￥、，。“”‘’\"':;<>《》—…：；（）『』「」〖〗~|· ",
        )

    def _parseMain(self) -> None:
        """解析虎码主码表内容"""
        if self._isParseTigress:
            return
        self._isParseTigress = True

        mainTableFile = self._tigressFiles["tigressMain"]
        logger.info("开始读取主码表: {}", mainTableFile)

        # 读取所导入的其他码表名称
        readLines = readFile(mainTableFile)
        importTables: list[str] = []
        inScope = False
        for line in readLines:
            item = line.strip()
            if inScope:
                if item.startswith("- "):
                    names = item.split(" ")
                    importTables.append(names[1])
                else:
                    inScope = False
                    break
            elif item.startswith("import_tables:"):
                inScope = True

        logger.info(
            "读取到 {size} 个其他码表名称，分别为: {name}",
            size=len(importTables),
            name=" ".join(importTables),
        )

        # 解析所导入的其他码表文件
        for tableName in importTables:
            tableFile = os.path.join(self._workDir, tableName + ".dict.yaml")
            if os.path.exists(tableFile):
                logger.info("解析码表文件： {}", tableFile)
                self._parseTigress(readFile(tableFile), tableName)
            else:
                logger.warning("没有找到码表文件: {}", tableFile)

        # 解析主码表文件
        self._parseTigress(readLines, self._mainSourceName)
        logger.info("解析主码表文件: {}", mainTableFile)

        logger.info(
            "解析完毕，读取到 {character} 个单字，读取到 {code} 组编码",
            character=len(self._characterDict),
            code=len(self._codeDict),
        )

        # ? 补充字母表，以支持编码包含字母的词条
        letters = "abcdefghijklmnopqrstuvwxyz"
        for ch in letters:
            self._characterDict[ch] = ch
            self._characterDict[ch.upper()] = ch

        # 解析字集码表
        self._parseCharset()

    def _parseTigress(
        self,
        lines: list[str],
        tableName: str,
    ) -> None:
        """解析行内容列表为码表字典

        Args:
            lines (list[str]): 行内容列表
            tableName (str): 码表名称
        """
        columns = ColumnsModel()
        for line in lines:
            item = line.strip()
            if not columns.isCompleted:
                columns.lineHandler(item)
                continue

            fields = item.split("\t")
            if len(fields) < 3:
                continue
            word = fields[columns.dict["text"]]
            code = fields[columns.dict["code"]]
            weight = strToInt(fields[columns.dict["weight"]])

            # 处理单字字典
            if len(word) == 1:
                # 取全码
                if word in self._characterDict:
                    if len(self._characterDict[word]) < len(code):
                        self._characterDict[word] = code
                else:
                    self._characterDict[word] = code

            # 处理编码字典
            if code in self._codeDict:
                exist = False
                for c in self._codeDict[code]:
                    if c["word"] == word:
                        # 覆盖同编码同词条项的权重
                        c["weight"] = weight
                        c["source"] = tableName
                        exist = True
                        break
                if not exist:
                    self._codeDict[code].append(
                        {"word": word, "weight": weight, "source": tableName}
                    )
            else:
                self._codeDict[code] = [
                    {"word": word, "weight": weight, "source": tableName}
                ]

    def _parseCharset(self) -> None:
        """解析字集码表内容为字集集合"""
        charsetFile = self._tigressFiles["charset"]
        logger.info("开始解析字集码表: {}", charsetFile)

        lines = readFile(charsetFile)
        for line in lines:
            item = line.strip()
            fields = item.split("\t")
            if len(fields) != 2:
                continue
            word = fields[0]
            self._charset.add(word)

        logger.info(
            "解析完毕，读取到 {} 个常用字",
            len(self._charset),
        )

        # * 补充一些字母
        letters = "abcdefghijklmnopqrstuvwxyz"
        for ch in letters:
            self._charset.add(ch)
            self._charset.add(ch.upper())

    def _parseName(self) -> None:
        """解析原名码表文件"""
        if self._isParseName:
            return
        self._isParseName = True

        nameFile = self._tigressFiles["name"]
        logger.info("开始解析原名码表: {}", nameFile)

        lines = readFile(nameFile)
        for line in lines:
            item = line.strip()
            fields = item.split("\t")
            if len(fields) != 2:
                continue
            word = fields[0]
            units = fields[1].split(" ")
            if len(units) == 1:
                continue
            self._nameDict[word] = units[1:]

        logger.info(
            "解析完毕，读取到 {} 条原名",
            len(self._nameDict),
        )

    def _parseEmoji(self) -> None:
        """解析表情码表文件"""
        if self._isParseEmoji:
            return
        self._isParseEmoji = True

        emojiFile = self._tigressFiles["emoji"]
        logger.info("开始解析表情码表: {}", emojiFile)

        lines = readFile(emojiFile)
        for line in lines:
            item = line.strip()
            fields = item.split("\t")
            if len(fields) != 2:
                continue
            word = fields[0]
            units = fields[1].split(" ")
            if len(units) == 1:
                continue
            self._emojiDict[word] = units[1:]

        logger.info("解析完毕，读取到 {} 条表情", len(self._emojiDict))

    def _parseSymbols(self) -> None:
        """解析符号码表文件"""
        if self._isParseSymbols:
            return
        self._isParseSymbols = True

        symbolsFile = self._tigressFiles["symbols"]
        logger.info("开始解析符号码表: {}", symbolsFile)

        lines = readFile(symbolsFile, False)
        inShape = True
        lastComment = ""
        for line in lines:
            item = line.strip()
            if inShape:
                if item == "symbols:":
                    inShape = False
                    continue
            else:
                if item.startswith("#"):
                    lastComment = item[1:]
                    continue
                fields = item.split(": ")
                if len(fields) != 2:
                    lastComment = ""
                    continue
                wordList = re.findall(r"'/([a-zA-Z0-9]+)'", fields[0])
                if len(wordList) == 0:
                    lastComment = ""
                    continue
                word = wordList[0]
                units = [ele.strip() for ele in fields[1].strip(" []").split(",")]
                self._symbolsDict[word] = {
                    "comment": lastComment,
                    "symbols": units,
                }
                lastComment = ""

        logger.info("解析完毕，读取到 {} 条符号", len(self._symbolsDict))

    def _parseEnglish(self) -> None:
        """解析英文码表内容为英文字典"""
        if self._isParseEnglish:
            return
        self._isParseEnglish = True

        englishFile = self._tigressFiles["english"]
        logger.info("开始解析英文码表: {}", englishFile)

        lines = readFile(englishFile)
        inHeader = True
        for line in lines:
            item = line.strip()
            if inHeader:
                if item == "...":
                    inHeader = False
                    continue
            else:
                fields = item.split("\t")
                if len(fields) < 2:
                    continue
                word = fields[0]
                code = fields[1]

                if code in self._englishDict:
                    self._englishDict[code].append(word)
                else:
                    self._englishDict[code] = [word]

        logger.info(
            "解析完毕，读取到 {} 个英文",
            len(self._englishDict),
        )

    def _getCleanWord(self, word: str) -> str:
        """获取不带符号的字符串

        Args:
            word (str): 源字符串

        Returns:
            str: 不带符号的字符串
        """
        return word.translate(self._deleteCharsTable)

    def _getCode(self, char: str, codeSize: int) -> str:
        """获取单字的编码

        Args:
            char (str): 单字
            codeSize (int): 取码位数

        Returns:
            str: 编码
        """
        if char in self._characterDict:
            return self._characterDict[char][0:codeSize]
        return ""

    def _getRange(self, word: str) -> bool:
        """获取词条所属的字集范围

        Args:
            word (str): 词条

        Returns:
            bool: `True` 表示属于常用字集范围，否则为全集
        """
        for ch in word:
            if not ch in self._charset:
                return False
        return True

    def _writeEnglish(self):
        """重写英文码表文件"""
        englishFile = self._tigressFiles["english"]
        sourceContent: list[str] = []
        englishList: list[EnglishUnit] = []
        cacheList: list[EnglishUnit] = []

        logger.info("开始重写英文码表: {}", englishFile)

        for item in self._englishCached:
            word = item["word"]
            tempCode = item["code"]
            while True:
                cacheList.append({"word": word, "code": tempCode})
                newCode = tempCode[0] + tempCode[1:].lower()
                if newCode == tempCode:
                    newCode = tempCode.lower()
                    if newCode == tempCode:
                        break

                tempCode = newCode

        lines = readFile(englishFile)
        inHeader = True
        for line in lines:
            item = line.strip()
            if inHeader:
                sourceContent.append(line)
                if item == "...":
                    inHeader = False
                    continue
            else:
                fields = item.split("\t")
                if len(fields) < 2:
                    continue
                word = fields[0]
                code = fields[1]

                state = False
                for cacheItem in cacheList:
                    if cacheItem["word"] == word and cacheItem["code"] == code:
                        englishList.append(cacheItem)
                        cacheList.remove(cacheItem)
                        state = True
                        logger.info(
                            "忽略 {word}({code})",
                            word=word,
                            code=code,
                        )
                if not state:
                    englishList.append({"word": word, "code": code})

        if len(cacheList) > 0:
            for item in cacheList:
                word = item["word"]
                code = item["code"]
                englishList.append({"word": word, "code": code})
                logger.info("新增英文词条: {word}({code})", word=word, code=code)

        with io.open(englishFile, mode="w", newline="\n", encoding="utf-8") as f:
            f.write("# encoding: utf-8\n# 英文单词码表\n\n")
            for line in sourceContent:
                f.write(line + "\n")
            for item in englishList:
                input = f"{item["word"]}\t{item["code"]}"
                f.write("\n" + input)
        logger.info("重写英文单词码表完成")

    def _writeCharset(self):
        """重写字集码表文件"""
        charsetFile = self._tigressFiles["charset"]
        logger.info("开始重写字集码表: {}", charsetFile)
        with io.open(charsetFile, mode="a+", newline="\n", encoding="utf-8") as f:
            f.seek(0)  # ? 因为 "a+" 权限打开时默认在文件末尾
            content = f.read()

            # 移动到文件末尾以准备写入
            f.seek(0, 2)

            # 检查最后一行是否以换行符结束
            if not content.endswith("\n"):
                f.write("\n")

            for cache in self._charsetCached:
                input = cache + "\tt"
                f.write(input + "\n")
                logger.info("新增常用字: {word}", word=cache)
        logger.info("处理字集码表完成")

    def _writeCharacters(self):
        """重写单字码表文件"""
        charactersFile = self._tigressFiles["tigressCharacters"]
        sourceContent: list[str] = []
        charactersLines: list[str] = []
        columns = ColumnsModel()

        logger.info("开始重写单字码表: {}", charactersFile)
        lines = readFile(charactersFile)
        for line in lines:
            item = line.strip()
            if not columns.isCompleted:
                sourceContent.append(line)
                columns.lineHandler(item)
                continue

            fields = item.split("\t")
            if len(fields) < 3:
                continue
            word = fields[columns.dict["text"]]
            code = fields[columns.dict["code"]]
            weight = fields[columns.dict["weight"]]

            state = False
            for cacheItem in self._charactersCached:
                if cacheItem["word"] == word and cacheItem["code"] == code:
                    input = columns.str.format(
                        text=word, code=code, weight=cacheItem["weight"]
                    )
                    if len(fields) == 4:
                        # ? 补全造词码部分
                        input += "\t" + fields[3]
                    charactersLines.append(input)
                    self._charactersCached.remove(cacheItem)
                    state = True
                    logger.info(
                        "将 {word}({code}) 的字频由 {old} 替换为 {new}",
                        word=word,
                        code=code,
                        old=weight,
                        new=cacheItem["weight"],
                    )
            if not state:
                input = columns.str.format(text=word, code=code, weight=weight)
                if len(fields) == 4:
                    # ? 补全造词码部分
                    input += "\t" + fields[3]
                charactersLines.append(input)

        for cacheItem in self._charactersCached:
            input = columns.str.format(
                text=cacheItem["word"],
                code=cacheItem["code"],
                weight=cacheItem["weight"],
            )
            charactersLines.append(input)
            logger.info(
                "新增单字: {word}({code}) - {weight}",
                word=cacheItem["word"],
                code=cacheItem["code"],
                weight=cacheItem["weight"],
            )

        with io.open(charactersFile, mode="w", newline="\n", encoding="utf-8") as f:
            f.write("# encoding: utf-8\n# 虎码单字码表\n\n")
            for line in sourceContent:
                f.write(line + "\n")
            for line in charactersLines:
                f.write("\n" + line)
        logger.info("重写单字码表完成")

    def _writePhrases(self):
        """重写词组码表文件"""
        phrasesFile = self._tigressFiles["tigressPhrases"]
        sourceContent: list[str] = []
        phrasesList: list[CacheUnit] = []
        columns = ColumnsModel()

        logger.info("开始重写词组码表: {}", phrasesFile)
        lines = readFile(phrasesFile)
        for line in lines:
            item = line.strip()
            if not columns.isCompleted:
                sourceContent.append(line)
                columns.lineHandler(item)
                continue

            fields = item.split("\t")
            if len(fields) < 3:
                continue
            word = fields[columns.dict["text"]]
            code = fields[columns.dict["code"]]
            weight = fields[columns.dict["weight"]]

            state = False
            for cache_item in self._phrasesCached:
                if cache_item["word"] == word and cache_item["code"] == code:
                    phrasesList.append(cache_item)
                    self._phrasesCached.remove(cache_item)
                    state = True
                    logger.info(
                        "将 {word}({code}) 的字频由 {old} 替换为 {new}",
                        word=word,
                        code=code,
                        old=weight,
                        new=cache_item["weight"],
                    )
            if not state:
                phrasesList.append({"word": word, "code": code, "weight": weight})

        if len(self._phrasesCached) > 0:
            self._tigressCached = self._tigressCached + self._phrasesCached

        with io.open(phrasesFile, mode="w", newline="\n", encoding="utf-8") as f:
            f.write("# encoding: utf-8\n# 虎码词组码表\n\n")
            for line in sourceContent:
                f.write(line + "\n")
            for item in phrasesList:
                input = columns.str.format(
                    text=item["word"],
                    code=item["code"],
                    weight=item["weight"],
                )
                f.write("\n" + input)
        logger.info("重写词组码表完成")

    def _writeSimple(self):
        """重写简词码表文件"""
        simpleFile = self._tigressFiles["tigressSimple"]
        sourceContent: list[str] = []
        simpList: list[CacheUnit] = []
        deleteSet: set[str] = set()
        columns = ColumnsModel()

        for charsetCache in self._charsetCached:
            deleteSet.add(self._getCode(charsetCache, 3))

        logger.info("开始重写简词码表: {}", simpleFile)
        lines = readFile(simpleFile)
        for line in lines:
            item = line.strip()
            if not columns.isCompleted:
                sourceContent.append(line)
                columns.lineHandler(item)
                continue

            fields = item.split("\t")
            if len(fields) < 3:
                continue
            word = fields[columns.dict["text"]]
            code = fields[columns.dict["code"]]
            weight = fields[columns.dict["weight"]]

            if code in deleteSet:
                logger.info(
                    "简词码 {word}({code}) 与新增的常用字冲突，故删除",
                    word=word,
                    code=code,
                )
                continue

            state = False
            for cacheItem in self._simpleCached:
                if cacheItem["code"] == code:
                    simpList.append(cacheItem)
                    self._simpleCached.remove(cacheItem)
                    state = True
                    logger.info(
                        "将 {code} 的简词由 {old} 替换为 {new}",
                        code=code,
                        old=word,
                        new=cacheItem["word"],
                    )
            if not state:
                simpList.append({"word": word, "code": code, "weight": weight})

        for cacheItem in self._simpleCached:
            if cacheItem["code"] in deleteSet:
                logger.info("简词码 {code} 与新增常用字冲突，故跳过处理")
            else:
                logger.info(
                    "新增简词: {word}({code}) - {weight}",
                    word=cacheItem["word"],
                    code=cacheItem["code"],
                    weight=cacheItem["weight"],
                )
                simpList.append(cacheItem)

        with io.open(simpleFile, mode="w", newline="\n", encoding="utf-8") as f:
            f.write("# encoding: utf-8\n# 虎码简词码表\n\n")
            for line in sourceContent:
                f.write(line + "\n")
            for item in simpList:
                input = columns.str.format(
                    text=item["word"],
                    code=item["code"],
                    weight=item["weight"],
                )
                f.write("\n" + input)
        logger.info("重写简词码表完成")

    def _writeMain(self):
        """重写主码表文件和拼音滤镜文件"""
        mainFile = self._tigressFiles["tigressMain"]
        pinyinFile = self._tigressFiles["pinyin"]
        pinyinOpenccFile = self._tigressFiles["openccPinyin"]
        sourceContent: list[str] = []
        extendedList: list[CacheUnit] = []
        columns = ColumnsModel()

        logger.info("开始重写主码表: {}", mainFile)
        lines = readFile(mainFile)
        for line in lines:
            item = line.strip()
            if not columns.isCompleted:
                sourceContent.append(line)
                columns.lineHandler(item)
                continue

            fields = item.split("\t")
            if len(fields) < 3:
                continue
            word = fields[columns.dict["text"]]
            code = fields[columns.dict["code"]]
            weight = fields[columns.dict["weight"]]

            state = False
            for cacheItem in self._tigressCached:
                if cacheItem["word"] == word and cacheItem["code"] == code:
                    extendedList.append(cacheItem)
                    self._tigressCached.remove(cacheItem)
                    state = True
                    logger.info(
                        "将 {word}({code}) 的字频由 {old} 替换为 {new}",
                        word=word,
                        code=code,
                        old=weight,
                        new=cacheItem["weight"],
                    )
            if not state:
                extendedList.append({"word": word, "code": code, "weight": weight})

        if len(self._tigressCached) > 0:
            extendedList = extendedList + self._tigressCached
            for item in self._tigressCached:
                logger.info(
                    "新增词条: {word}({code}) - {weight}",
                    word=item["word"],
                    code=item["code"],
                    weight=item["weight"],
                )

            logger.info("开始处理拼音码表文件: {}", pinyinFile)
            with io.open(pinyinFile, mode="a+", newline="\n", encoding="utf-8") as f:
                pinyinColmuns = ColumnsModel()
                f.seek(0)  # ? 因为 "a+" 权限打开时默认在文件末尾
                for line in f:
                    if pinyinColmuns.isCompleted:
                        break
                    item = line.strip()
                    pinyinColmuns.lineHandler(item)

                f.seek(0)
                content = f.read()

                # 移动到文件末尾以准备写入
                f.seek(0, 2)

                # 检查最后一行是否以换行符结束
                if not content.endswith("\n"):
                    f.write("\n")

                for unit in self._tigressCached:
                    word = unit["word"]
                    code = getPinyin(self._getCleanWord(word))
                    input = pinyinColmuns.str.format(text=word, code=code, weight=0)
                    f.write(input + "\n")
                    logger.info("新增拼音词条: {word}({code})", word=word, code=code)
                logger.info("处理拼音码表文件完成")

            logger.info("开始处理拼音滤镜文件: {}", pinyinOpenccFile)
            with io.open(
                pinyinOpenccFile, mode="a+", newline="\n", encoding="utf-8"
            ) as f:
                for unit in self._tigressCached:
                    word = unit["word"]
                    code = getTonePinyin(self._getCleanWord(word))
                    input = word + "\t〔" + code + "〕\n"
                    f.write(input)
                    logger.info(
                        "新增拼音滤镜词条: {word}({code})", word=word, code=code
                    )
                logger.info("处理拼音滤镜文件完成")

        with io.open(mainFile, mode="w", newline="\n", encoding="utf-8") as f:
            f.write("# encoding: utf-8\n# 虎码主码表\n\n")
            for line in sourceContent:
                f.write(line + "\n")
            for item in extendedList:
                input = columns.str.format(
                    text=item["word"],
                    code=item["code"],
                    weight=item["weight"],
                )
                f.write("\n" + input)
        logger.info("重写主码表完成")

    def _writeName(self):
        """重写原名码表文件"""
        nameFile = self._tigressFiles["name"]
        writeList: list[str] = []

        logger.info("开始重写原名码表: {}", nameFile)
        lines = readFile(nameFile)
        for line in lines:
            line = line.strip()
            fields = line.split("\t")
            if len(fields) != 2:
                continue

            word = fields[0]
            tempUnits = fields[1].split(" ")
            units = tempUnits[1:]

            for cacheKey in list(self._nameCached.keys()):
                if cacheKey == word:
                    units = [
                        re.sub(" ", "&nbsp;", x) for x in self._nameCached[cacheKey]
                    ]
                    del self._nameCached[cacheKey]
                    logger.info("重写原名: {word} -> {units}", word=word, units=units)

            if len(units) != 0:
                # ? 忽略空列表，即表示删除此行
                writeList.append(f"{word}\t{word} {' '.join(units)}")

        for cacheKey in self._nameCached:
            if len(self._nameCached[cacheKey]) != 0:
                units = [re.sub(" ", "&nbsp;", x) for x in self._nameCached[cacheKey]]
                writeList.append(f"{cacheKey}\t{cacheKey} {' '.join(units)}")
                logger.info("新增原名: {word} -> {units}", word=cacheKey, units=units)

        with io.open(nameFile, mode="w", newline="\n", encoding="utf-8") as f:
            for line in writeList:
                f.write(line + "\n")
        logger.info("重写原名码表完成")

    def _writeEmoji(self):
        """重写表情码表文件"""
        emojiFile = self._tigressFiles["emoji"]
        writeList: list[str] = []

        logger.info("开始重写表情码表: {}", emojiFile)
        lines = readFile(emojiFile)
        for line in lines:
            line = line.strip()
            fields = line.split("\t")
            if len(fields) != 2:
                continue

            word = fields[0]
            tempUnits = fields[1].split(" ")
            units = tempUnits[1:]

            for cacheKey in list(self._emojiCached.keys()):
                if cacheKey == word:
                    units = self._emojiCached[cacheKey]
                    del self._emojiCached[cacheKey]
                    logger.info("重写表情: {word} -> {units}", word=word, units=units)

            if len(units) != 0:
                # ? 忽略空列表，即表示删除此行
                writeList.append(f"{word}\t{word} {' '.join(units)}")

        for cacheKey in self._emojiCached:
            units = self._emojiCached[cacheKey]
            if len(units) != 0:
                writeList.append(f"{cacheKey}\t{cacheKey} {' '.join(units)}")
                logger.info("新增表情: {word} -> {units}", word=cacheKey, units=units)

        with io.open(emojiFile, mode="w", newline="\n", encoding="utf-8") as f:
            for line in writeList:
                f.write(line + "\n")
        logger.info("重写表情码表完成")

    def _writeSymbols(self):
        """重写符号码表文件"""
        symbolsFile = self._tigressFiles["symbols"]
        writeList: list[str] = []

        logger.info("开始重写符号码表: {}", symbolsFile)
        lines = readFile(symbolsFile, False)
        inShape = True
        lastComment = ""
        for line in lines:
            item = line.strip()
            if inShape:
                writeList.append(line)
                if item == "symbols:":
                    inShape = False
                    continue
            elif item.startswith("#"):
                lastComment = item[1:]
                continue
            else:
                fields = item.split(": ")
                if len(fields) != 2:
                    writeList.append(line)
                    lastComment = ""
                    continue
                wordList = re.findall(r"'/([a-zA-Z0-9]+)'", fields[0])
                if len(wordList) == 0:
                    writeList.append(line)
                    lastComment = ""
                    continue
                word = wordList[0]
                units = [ele.strip() for ele in fields[1].strip(" []").split(",")]

                for cacheKey in list(self._symbolsCached.keys()):
                    if cacheKey == word:
                        units = self._symbolsCached[cacheKey].get("symbols")
                        lastComment = self._symbolsCached[cacheKey].get("comment")
                        del self._symbolsCached[cacheKey]
                        logger.info(
                            "重写符号: {word} -> {units} | 注释: {comment}",
                            word=word,
                            units=units,
                            comment=lastComment,
                        )

                if len(units) != 0:
                    # ? 忽略空列表，即表示删除此行
                    if lastComment:
                        writeList.append(f"#{lastComment}")
                    writeList.append(f"    '/{word}': [ {', '.join(units)} ]")
                lastComment = ""

        for cacheKey in self._symbolsCached:
            units = self._symbolsCached[cacheKey].get("symbols")
            if len(units) != 0:
                lastComment = self._symbolsCached[cacheKey].get("comment")
                if lastComment:
                    writeList.append(f"#{lastComment}")
                writeList.append(f"    '/{cacheKey}': [ {', '.join(units)} ]")
                logger.info(
                    "新增符号: {word} -> {units} | 注释: {comment}",
                    word=cacheKey,
                    units=units,
                    comment=lastComment,
                )

        with io.open(symbolsFile, mode="w", newline="\n", encoding="utf-8") as f:
            for line in writeList:
                f.write(line + "\n")
        logger.info("重写符号码表完成")

    def fileChecker(self) -> str:
        """文件存在性检查器

        Returns:
            str: 所不存在的文件路径
        """
        for key in self._tigressFiles:
            filepath = self._tigressFiles[key]
            if not os.path.exists(filepath):
                return filepath
        return ""

    def encode(self, word: str) -> EncodeResult:
        """编码词条

        Args:
            word (str): 词条内容

        Returns:
            str: 编码结果
        """
        cleanWord = self._getCleanWord(word)
        newWordLen = len(cleanWord)

        if newWordLen == 0:
            return {
                "cleanWord": "",
                "isEnglish": False,
                "code": "",
                "weight": 0,
                "range": False,
            }

        isEnglish = isPureEnglish(cleanWord)  # 是否为英文单词
        if isEnglish:
            self._parseEnglish()
        else:
            self._parseMain()

        newCode = ""
        weight = 0
        if isEnglish:
            # 英文单词
            newCode = cleanWord
        elif newWordLen == 1:
            # 单字
            newCode = self._getCode(cleanWord, 4)
        elif newWordLen == 2:
            # 二字词组
            newCode = self._getCode(cleanWord[0], 2) + self._getCode(cleanWord[1], 2)
        elif newWordLen == 3:
            # 三字词组
            newCode = (
                self._getCode(cleanWord[0], 1)
                + self._getCode(cleanWord[1], 1)
                + self._getCode(cleanWord[2], 2)
            )
        else:
            # 多字词组
            newCode = (
                self._getCode(cleanWord[0], 1)
                + self._getCode(cleanWord[1], 1)
                + self._getCode(cleanWord[2], 1)
                + self._getCode(cleanWord[-1], 1)
            )

        if not isEnglish and newCode and not newCode in self._codeDict:
            weight = 255

        if isEnglish:
            logger.debug("编码英文单词: {word} | 编码: {code}", word=word, code=newCode)
        else:
            logger.debug(
                "编码词条: {word}({code})",
                word=word,
                code=newCode,
            )

        return {
            "cleanWord": cleanWord,
            "isEnglish": isEnglish,
            "code": newCode,
            "weight": weight,
            "range": self._getRange(cleanWord),
        }

    def simple(self, word: str) -> EncodeResult:
        """简码编码词条

        Args:
            word (str): 词条内容

        Returns:
            EncodeResult: 编码结果
        """
        cleanWord = self._getCleanWord(word)
        newWordLen = len(cleanWord)

        if newWordLen == 0:
            return {
                "cleanWord": "",
                "isEnglish": False,
                "code": "",
                "weight": 0,
                "range": False,
            }

        isEnglish = isPureEnglish(cleanWord)  # 是否为英文单词
        if isEnglish:
            self._parseEnglish()
        else:
            self._parseMain()

        newCode = ""
        weight = 0

        if isEnglish:
            # 英文单词
            newCode = cleanWord.lower()  # 小写化
        elif newWordLen == 1:
            # 单字
            newCode = self._getCode(cleanWord, 1)  # 只取首码
        elif newWordLen == 2:
            # 二字词组
            newCode = self._getCode(cleanWord[0], 1) + self._getCode(cleanWord[1], 1)
        elif newWordLen == 3:
            # 三字词组
            newCode = (
                self._getCode(cleanWord[0], 1)
                + self._getCode(cleanWord[1], 1)
                + self._getCode(cleanWord[2], 1)
            )
        else:
            # 多字词组
            newCode = (
                self._getCode(cleanWord[0], 1)
                + self._getCode(cleanWord[1], 1)
                + self._getCode(cleanWord[2], 1)
                + self._getCode(cleanWord[-1], 1)
            )

        if not isEnglish and newCode and not newCode in self._codeDict:
            weight = 255

        if isEnglish:
            logger.debug("英文单词简码: {word} | 编码: {code}", word=word, code=newCode)
        else:
            logger.debug(
                "简码词条: {word}({code})",
                word=word,
                code=newCode,
            )

        return {
            "cleanWord": cleanWord,
            "isEnglish": isEnglish,
            "code": newCode,
            "weight": weight,
            "range": self._getRange(cleanWord),
        }

    def query(self, code: str, isEnglish: bool) -> list[CodeTableUnit]:
        """查询输入编码的重码详情

        Args:
            code (str): 输入编码
            isEnglish (bool): 是否为英文

        Returns:
            list[CodeTableUnit]: 重码详情
        """
        if len(code) == 0:
            return []

        results: list[CodeTableUnit] = []
        if isEnglish:
            if code in self._englishDict:
                for item in self._englishDict[code]:
                    results.append(
                        {
                            "word": item,
                            "weight": 0,
                            "source": "english",
                            "range": True,
                        }
                    )
        else:
            self._parseMain()
            if code in self._codeDict:
                # 降序排序
                self._codeDict[code].sort(key=lambda item: item["weight"], reverse=True)
                for item in self._codeDict[code]:
                    rangeState = self._getRange(self._getCleanWord(item["word"]))
                    results.append(
                        {
                            **item,
                            "range": rangeState,
                        }
                    )

        return results

    def nameQuery(self, name: str) -> list[str]:
        """查询原名

        Args:
            name (str): 译名

        Returns:
            list[str]: 原名列表
        """
        self._parseName()
        if name in self._nameDict:
            return copy.deepcopy(self._nameDict[name])
        return []

    def emojiQuery(self, name: str) -> list[str]:
        """查询表情

        Args:
            name (str): 表情名称

        Returns:
            list[str]: 表情列表
        """
        self._parseEmoji()
        if name in self._emojiDict:
            return copy.deepcopy(self._emojiDict[name])
        return []

    def symbolsQuery(self, name: str) -> SymbolsUnit:
        """查询符号

        Args:
            name (str): 符号编码

        Returns:
            SymbolsUnit: 符号信息
        """
        self._parseSymbols()
        if name in self._symbolsDict:
            return copy.deepcopy(self._symbolsDict[name])
        return {"comment": "", "symbols": []}

    def updateName(self, transName: str, oriNames: list[str]):
        """更新名称列表

        Args:
            transName (str): 译名
            oriNames (list[str]): 原名列表
        """
        self._nameCached[transName] = oriNames
        self._nameDict[transName] = oriNames
        logger.debug("更新原名缓存: {trans} -> {ori}", trans=transName, ori=oriNames)

    def updateEmoji(self, emojiName: str, emojiList: list[str]):
        """更新表情列表

        Args:
            emojiName (str): 表情名称
            emojiList (list[str]): 表情列表
        """
        self._emojiCached[emojiName] = emojiList
        self._emojiDict[emojiName] = emojiList
        logger.debug("更新表情缓存: {name} -> {list}", name=emojiName, list=emojiList)

    def updateSymbols(self, code: str, comment: str, symbols: list[str]):
        """更新符号列表

        Args:
            code (str): 符号编码
            symbols (list[str]): 符号列表
        """
        symbol: SymbolsUnit = {"comment": comment, "symbols": symbols}
        self._symbolsCached[code] = symbol
        self._symbolsDict[code] = symbol
        logger.debug(
            "更新符号缓存: {code} -> {list} | 注释: {comment}",
            code=code,
            list=symbols,
            comment=comment,
        )

    def findMaxWeight(self, code: str) -> int:
        """获取编码的最大权重值

        Args:
            code (str): 编码

        Returns:
            int: 权重值，未找到时为 `0`
        """
        if code and code in self._codeDict:
            # 降序排序
            self._codeDict[code].sort(key=lambda item: item["weight"], reverse=True)
            return self._codeDict[code][0]["weight"]
        return 0

    def findMinWeight(self, code: str) -> int:
        """获取编码的最小权重值

        Args:
            code (str): 编码

        Returns:
            int: 权重值，未找到时为 `0`
        """
        if code and code in self._codeDict:
            # 升序排序
            self._codeDict[code].sort(key=lambda item: item["weight"], reverse=False)
            return self._codeDict[code][0]["weight"]
        return 0

    def add(self, word: str, code: str, weight: int) -> bool:
        """添加词条

        Args:
            word (str): 词条内容
            code (str): 编码
            weight (int): 权重

        Returns:
            bool: 是否为三字词且非添加简码
        """
        cleanWord = self._getCleanWord(word)
        isEnglish = isPureEnglish(cleanWord)  # 是否为英文单词

        if isEnglish:
            # 缓存至英文表中
            self._englishCached.append({"word": word, "code": code})
            if code in self._englishDict:
                self._englishDict[code].append(word)
            else:
                self._englishDict[code] = [word]
            logger.debug("缓存至英文码表: {word}({code})", word=word, code=code)
        elif cleanWord and code:
            source = self._mainSourceName
            isSimp = len(cleanWord) > 2 and len(code) < 4  # 是否为简词

            if isSimp:
                # 缓存至简词表中
                self._simpleCached.append(
                    {"word": word, "code": code, "weight": weight}
                )
                logger.debug(
                    "缓存至简词码表: {word}({code}) - {weight}",
                    word=word,
                    code=code,
                    weight=weight,
                )
                source = self._simpleSourceName
            else:
                isHandle = False
                if code in self._codeDict:
                    for unit in self._codeDict[code]:
                        if word == unit["word"]:
                            if unit["source"] == "tigress_phrases":
                                self._phrasesCached.append(
                                    {
                                        "word": word,
                                        "code": code,
                                        "weight": weight,
                                    }
                                )
                                logger.debug(
                                    "缓存至词组码表: {word}({code}) - {weight}",
                                    word=word,
                                    code=code,
                                    weight=weight,
                                )
                                source = self._phrasesSourceName
                                isHandle = True
                            elif unit["source"] == "tigress_characters":
                                self._charactersCached.append(
                                    {
                                        "word": word,
                                        "code": code,
                                        "weight": weight,
                                    }
                                )
                                logger.debug(
                                    "缓存至单字码表: {word}({code}) - {weight}",
                                    word=word,
                                    code=code,
                                    weight=weight,
                                )
                                source = self._charactersSourceName
                                isHandle = True
                            break

                if not isHandle:
                    if len(word) == 1:
                        self._charactersCached.append(
                            {
                                "word": word,
                                "code": code,
                                "weight": weight,
                            }
                        )
                        logger.debug(
                            "缓存至单字码表: {word}({code}) - {weight}",
                            word=word,
                            code=code,
                            weight=weight,
                        )
                    else:
                        self._tigressCached.append(
                            {
                                "word": word,
                                "code": code,
                                "weight": weight,
                            }
                        )
                        logger.debug(
                            "缓存至主码表: {word}({code}) - {weight}",
                            word=word,
                            code=code,
                            weight=weight,
                        )

            # 更新当前字典
            if code in self._codeDict:
                exist = False
                for unit in self._codeDict[code]:
                    if word == unit["word"]:
                        unit["weight"] = weight
                        unit["source"] = source
                        exist = True
                        break
                if not exist:
                    self._codeDict[code].append(
                        {
                            "word": word,
                            "weight": weight,
                            "source": source,
                        }
                    )
            else:
                self._codeDict[code] = [
                    {
                        "word": word,
                        "weight": weight,
                        "source": source,
                    }
                ]

            for ch in cleanWord:
                if not self._getRange(ch):
                    self._charsetCached.add(ch)
                    self._charset.add(ch)
                    logger.debug("缓存至字集码表: {word}", word=ch)

        return not isEnglish and not isSimp and len(cleanWord) == 3

    def writer(self) -> int:
        """码表文件写入器

        Returns:
            int: 状态码，`0` 表示有常规写入；`3` 表示无实际写入操作
        """
        writeState = False

        if len(self._englishCached) > 0:
            self._writeEnglish()
            writeState = True
        if len(self._charsetCached) > 0:
            self._writeCharset()
            writeState = True
        if len(self._charactersCached) > 0:
            self._writeCharacters()
            writeState = True
        if len(self._phrasesCached) > 0:
            self._writePhrases()
            writeState = True
        if len(self._simpleCached) > 0 or len(self._charsetCached) > 0:
            self._writeSimple()
            writeState = True
        if len(self._tigressCached) > 0:
            self._writeMain()
            writeState = True
        if len(self._nameCached) > 0:
            self._writeName()
            writeState = True
        if len(self._emojiCached) > 0:
            self._writeEmoji()
            writeState = True
        if len(self._symbolsCached) > 0:
            self._writeSymbols()
            writeState = True

        return 0 if writeState else 3


class AdderController(QObject):
    """控制器，继承 `QObject` 以便连接信号/槽"""

    def __init__(self, model: CalcModel, view: AdderWindow) -> None:
        super().__init__()
        self._model = model
        self._view = view

        self._view.closeSignal.connect(self._handleCloseEvent)  # 监听关闭信号
        self._view.encodeButton.clicked.connect(self._handleEncodeEvent)
        self._view.addButton.clicked.connect(self._handleAddEvent)
        self._view.queryButton.clicked.connect(self._handleQueryEvent)
        self._view.simpleButton.clicked.connect(self._handleSimpleEvent)
        self._view.indentButton.clicked.connect(self._handleIndentEvent)
        self._view.topButton.clicked.connect(self._handleTopEvent)
        self._view.maxButton.clicked.connect(self._handleMaxEvent)
        self._view.minButton.clicked.connect(self._handleMinEvent)
        self._view.nameQueryButton.clicked.connect(self._handleNameQueryEvent)
        self._view.nameDoneButton.clicked.connect(self._handleNameDoneEvent)
        self._view.emojiQueryButton.clicked.connect(self._handleEmojiQueryEvent)
        self._view.emojiDoneButton.clicked.connect(self._handleEmojiDoneEvent)
        self._view.symbolsQueryButton.clicked.connect(self._handleSymbolsQueryEvent)
        self._view.symbolsDoneButton.clicked.connect(self._handleSymbolsDoneEvent)

    def _handleCloseEvent(self, forceExit: bool):
        """处理关闭事件"""
        if forceExit:
            exitCode = 4  # 4 表示强制退出
        else:
            exitCode = self._model.writer()
        logger.info("程序结束运行，退出代码: {}", exitCode)
        adderApp.exit(exitCode)

    def _handleAddEvent(self):
        """处理添加事件"""
        word = self._view.getWord()
        code = self._view.getCode()
        weight = self._view.getWeight()
        if word and code:
            autoEncodeThree = self._model.add(word, code, weight)
            if autoEncodeThree:
                info = self._model.simple(word)
                self._view.setEncodeInfo(info)
                results = self._model.query(info["code"], info["isEnglish"])
                self._view.setTableData(results)
                self._view.showMsg("添加成功并自动编码三简词")
            else:
                self._view.clear()
                self._view.showMsg("添加成功")

    def _handleEncodeEvent(self):
        """处理词条编码事件"""
        word = self._view.getWord()
        info = self._model.encode(word)
        self._view.setEncodeInfo(info)
        if info["code"]:
            results = self._model.query(info["code"], info["isEnglish"])
            if not info["isEnglish"] and len(results) > 0 and info["weight"] == 0:
                newWeight = results[-1]["weight"] - 10
                self._view.setWeight(newWeight if newWeight >= 0 else 0)
            self._view.setTableData(results)
            self._view.showMsg("编码成功")
        else:
            self._view.clear()
            self._view.showMsg("未编码，请检查输入")

    def _handleSimpleEvent(self):
        """处理词条简码事件"""
        word = self._view.getWord()
        info = self._model.simple(word)
        self._view.setEncodeInfo(info)
        if info["code"]:
            results = self._model.query(info["code"], info["isEnglish"])
            if not info["isEnglish"] and len(results) > 0 and info["weight"] == 0:
                newWeight = results[-1]["weight"] - 10
                self._view.setWeight(newWeight if newWeight >= 0 else 0)
            self._view.setTableData(results)
            self._view.showMsg("简码编码成功")
        else:
            self._view.clear()
            self._view.showMsg("未编码，请检查输入")

    def _handleQueryEvent(self):
        """处理编码查询事件"""
        code = self._view.getCode()
        if code:
            results = self._model.query(code, False)
            self._view.setTableData(results)
            self._view.showMsg("查询完成")
        else:
            self._view.clear()
            self._view.showMsg("没有找到编码，请检查输入")

    def _handleIndentEvent(self):
        """处理缩进查询事件"""
        code = self._view.getCode()
        indentCode = code[:-1]
        if indentCode:
            self._view.setCode(indentCode)
            results = self._model.query(indentCode, False)
            self._view.setTableData(results)
            self._view.showMsg("缩进查询完成")
        else:
            self._view.clear()
            self._view.showMsg("已经变为空编码，请检查输入")

    def _handleTopEvent(self):
        """处理权重值置顶事件"""
        code = self._view.getCode()
        if code:
            weight = self._model.findMaxWeight(code) + 512
            self._view.setWeight(weight)
            self._view.showMsg("已置顶词条")
        else:
            self._view.showMsg("没有找到编码，请检查输入")

    def _handleMaxEvent(self):
        """处理权重值最大化事件"""
        code = self._view.getCode()
        if code:
            weight = self._model.findMaxWeight(code)
            self._view.setWeight(weight)
            self._view.showMsg("已最大化权重值")
        else:
            self._view.showMsg("没有找到编码，请检查输入")

    def _handleMinEvent(self):
        """处理权重值最小化事件"""
        code = self._view.getCode()
        if code:
            weight = self._model.findMinWeight(code)
            self._view.setWeight(weight)
            self._view.showMsg("已最小化权重值")
        else:
            self._view.showMsg("没有找到编码，请检查输入")

    def _handleNameQueryEvent(self):
        """处理查询原名事件"""
        name = self._view.getTransName()
        results = self._model.nameQuery(name)
        self._view.setNameTableData(results)
        self._view.showMsg("查询原名完成")

    def _handleNameDoneEvent(self):
        """处理完成原名事件"""
        transName = self._view.getTransName()
        if transName:
            oriNames = self._view.getNameTableData()
            self._model.updateName(transName, oriNames)
            self._view.clearName()
            self._view.showMsg("完成原名更新")
            self._extraQuery(transName)
        else:
            self._view.showMsg("译名为空，请检查输入")

    def _handleEmojiQueryEvent(self):
        """处理查询表情事件"""
        emojiText = self._view.getEmojiText()
        results = self._model.emojiQuery(emojiText)
        self._view.setEmojiTableData(results)
        self._view.showMsg("查询表情完成")

    def _handleEmojiDoneEvent(self):
        """处理完成表情事件"""
        emojiText = self._view.getEmojiText()
        if emojiText:
            emojiList = self._view.getEmojiTableData()
            self._model.updateEmoji(emojiText, emojiList)
            self._view.clearEmoji()
            self._view.showMsg("完成表情更新")
            self._extraQuery(emojiText)
        else:
            self._view.showMsg("表情文本为空，请检查输入")

    def _handleSymbolsQueryEvent(self):
        """处理查询符号事件"""
        symbolCode = self._view.getSymbolsCode()
        result = self._model.symbolsQuery(symbolCode)
        self._view.setSymbolsTableData(result["symbols"])
        self._view.setSymbolsComment(result["comment"])
        self._view.showMsg("查询符号完成")

    def _handleSymbolsDoneEvent(self):
        """处理完成符号事件"""
        code = self._view.getSymbolsCode()
        if code:
            symbols = self._view.getSymbolsTableData()
            comment = self._view.getSymbolsComment()
            self._model.updateSymbols(code, comment, symbols)
            self._view.clearSymbols()
            self._view.showMsg("完成符号更新")
        else:
            self._view.showMsg("符号编码为空，请检查输入")

    def _extraQuery(self, word: str):
        """额外查询处理"""
        info = self._model.encode(word)
        if info["code"]:
            results = self._model.query(info["code"], info["isEnglish"])
            exists = any(item["word"] == word for item in results)
            if not exists:
                self._view.setWord(word)
                self._view.setEncodeInfo(info)
                if not info["isEnglish"] and len(results) > 0 and info["weight"] == 0:
                    newWeight = results[-1]["weight"] - 10
                    self._view.setWeight(newWeight if newWeight >= 0 else 0)
                self._view.setTableData(results)
                self._view.switchToTab(0)
                self._view.showMsg("完成事件并为新词条编码")
        else:
            self._view.showMsg("完成事件但额外查询词条存在性异常")


@logger.catch
def readFile(path: str, filterComment=True) -> list[str]:
    """读取文件至列表，行尾不含换行符

    Args:
        path (str): 文件路径
        filterComment (bool): 是否过滤掉空行和以 `#` 开头的项

    Returns:
        list[str]: 行内容列表
    """
    try:
        with io.open(path, mode="r", encoding="utf-8") as f:
            readList = f.read().splitlines()  # 不读入行尾的换行符
            if filterComment:
                readList = [
                    item for item in readList if item and not item.startswith("#")
                ]

            return readList
    except FileExistsError:
        logger.error("尝试处理不存在的文件: {}", path)
    except PermissionError:
        logger.error("没有权限访问该文件: {}", path)
    except IOError:
        logger.error("I/O 错误: {}", path)
    except ValueError:
        logger.error("值错误: {}", path)
    return []


def getPinyin(word: str) -> str:
    """获取词条拼音

    Args:
        word (str): 词条

    Returns:
        str: 空格分隔的拼音编码
    """
    pyList = lazy_pinyin(word, strict=False)
    return " ".join([p for p in pyList if p.isalpha()]).lower()


def getTonePinyin(word: str) -> str:
    """获取词条的音调拼音

    Args:
        word (str): 词条

    Returns:
        str: `·` 分隔的音调拼音编码
    """
    pyList = lazy_pinyin(word, v_to_u=True, style=Style.TONE)
    return "·".join([p for p in pyList if p.isalpha()]).lower()


def getTableSource(filename: str) -> str:
    """获取码表对应的源名称

    Args:
        filename (str): 码表名称

    Returns:
        str: 源名称
    """
    tableNameList = re.findall(r"([^/\\]+)\.dict\.yaml$", filename)
    return tableNameList[0] if len(tableNameList) > 0 else filename


def isPureEnglish(text: str) -> bool:
    """判断文本是否为纯英文

    Args:
        text (str): 文本

    Returns:
        bool: 纯英文时为 `True`
    """
    return bool(re.fullmatch(r"[A-Za-z]+", text))


def strToInt(input: str):
    """将字符串转换为整数，若无法转换则返回 `0`

    Args:
        input (str): 待转换字符串

    Returns:
        int: 转换后的整数
    """
    if input.isdigit():
        return int(input)
    return 0


def loadConfig(configFile="config.ini"):
    """从程序目录下的 config.ini 文件加载配置，优先级低于命令行"""
    config = {}
    programPath = getProgramPath()
    configPath = os.path.join(programPath, configFile)

    if not os.path.exists(configPath):
        return config

    try:
        parser = configparser.ConfigParser()
        parser.read(configPath)

        if "DEFAULT" in parser:
            # 将配置转换为字典，排除空值
            for key, value in parser["DEFAULT"].items():
                if value:
                    config[key] = value
    except Exception as e:
        logger.warning(f"警告：读取配置文件失败: {e}", file=sys.stderr)

    return config


def parseArgs(parser: argparse.ArgumentParser):
    """解析命令行参数，合并配置文件设置"""
    # 首先加载配置文件
    configSettings = loadConfig()

    # 解析命令行参数
    args = parser.parse_args()

    # 处理日志配置（命令行优先级高于配置文件）
    if not args.log:
        args.log = configSettings.get("log", "false").lower() in (
            "true",
            "1",
            "yes",
            "on",
        )

    # 处理工作目录配置（命令行优先级高于配置文件）
    if not args.work:
        args.work = configSettings.get("work")

    return args


def copyConfigToTemp():
    """将配置文件复制到临时目录并返回新路径"""
    programPath = getProgramPath()
    configFile = os.path.join(programPath, "config.ini")

    if not os.path.exists(configFile):
        return None

    # 创建临时目录
    tempDir = os.path.join(tempfile.gettempdir(), "猛击虎码加词器")
    os.makedirs(tempDir, exist_ok=True)

    # 复制配置文件
    tempConfig = os.path.join(tempDir, "config.ini")
    shutil.copy2(configFile, tempConfig)

    return tempConfig


def getProgramPath():
    """获取程序所在的原始目录（考虑 PyInstaller 打包情况）"""
    try:
        # PyInstaller 打包后获取程序原始路径
        if getattr(sys, "frozen", False):
            return os.path.dirname(sys.executable)
        else:
            return os.path.dirname(os.path.abspath(__file__))
    except:
        return os.path.dirname(os.path.abspath(__file__))


def parseArgsWithConfig(parser: argparse.ArgumentParser):
    """支持从临时目录加载配置的参数解析"""
    # 复制配置文件到临时目录
    tempConfig = copyConfigToTemp()

    # 解析命令行参数
    args = parser.parse_args()

    if tempConfig:
        try:
            parserConfig = configparser.ConfigParser()
            parserConfig.read(tempConfig)

            if "DEFAULT" in parserConfig:
                # 日志配置
                if not args.log:
                    args.log = parserConfig["DEFAULT"].get("log", "false").lower() in (
                        "true",
                        "1",
                        "yes",
                        "on",
                    )

                # 工作目录配置
                if not args.work:
                    args.work = parserConfig["DEFAULT"].get("work")
        except Exception as e:
            print(f"警告：读取临时配置文件失败: {e}", file=sys.stderr)

    return args


if __name__ == "__main__":
    # 启动参数
    ap = argparse.ArgumentParser(description=f"猛击虎码加词器(v{APP_VERSION})")
    ap.add_argument("-l", "--log", action="store_true", help="记录日志")
    ap.add_argument("-w", "--work", required=False, help="自定义工作目录")

    # 使用支持配置文件的新解析函数
    args = parseArgsWithConfig(ap)

    if args.log:
        logger.add("logs/adder.log", level="TRACE", rotation="100 MB")

    logger.info(f"猛击虎码加词器(v{APP_VERSION})开始运行...")

    # 设定工作目录
    workDir = getProgramPath()  # 使用程序原始目录作为默认工作目录
    if args.work:
        if os.path.exists(args.work) and os.path.isdir(args.work):
            workDir = args.work
        else:
            logger.warning("指定的工作目录不存在: {}", args.work)

    os.chdir(workDir)
    logger.info("工作目录: {}", workDir)

    model = CalcModel(
        workDir,
        {
            "tigressMain": "tigress.dict.yaml",
            "tigressCharacters": "tigress_characters.dict.yaml",
            "tigressPhrases": "tigress_phrases.dict.yaml",
            "tigressSimple": "tigress_simple.dict.yaml",
            "english": "english.dict.yaml",
            "charset": "charset.dict.yaml",
            "pinyin": "pinyin.dict.yaml",
            "openccPinyin": "opencc/pinyin_phrases.txt",
            "name": "opencc/name.txt",
            "emoji": "opencc/emoji.txt",
            "symbols": "symbols.yaml",
        },
    )
    errFile = model.fileChecker()
    if len(errFile) > 0:
        logger.error("没有找到码表文件: {}", errFile)
        logger.error("缺失码表文件，程序结束运行，退出代码: {}", 1)
        sys.exit(1)  #! 退出程序

    adderWindow = AdderWindow()
    controller = AdderController(model=model, view=adderWindow)
    adderWindow.show()
    sys.exit(adderApp.exec())
