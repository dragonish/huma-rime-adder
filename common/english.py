#!/usr/bin/env python

import re


def isPureEnglish(text: str) -> bool:
    """判断文本是否为纯英文

    仅由 ASCII 字母和数字组成且至少包含一个字母时视为纯英文，
    例如 `IPv4`、`HTML5`、`3D` 均为英文，而 `123`、`中文` 不是。

    Args:
        text (str): 文本

    Returns:
        bool: 纯英文时为 `True`
    """
    return bool(re.fullmatch(r"[A-Za-z0-9]*[A-Za-z][A-Za-z0-9]*", text))
