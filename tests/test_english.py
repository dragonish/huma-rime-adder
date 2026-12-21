#!/usr/bin/env python

import unittest

from common.conversion import getCleanWord
from common.english import isPureEnglish


class TestIsPureEnglish(unittest.TestCase):
    def test_english_words(self):
        for text in ["a", "word", "English", "iPhone"]:
            with self.subTest(text=text):
                self.assertTrue(isPureEnglish(text))

    def test_english_words_with_digits(self):
        for text in ["IPv4", "HTML5", "B2B", "3D", "4K", "5G", "A1B2"]:
            with self.subTest(text=text):
                self.assertTrue(isPureEnglish(text))

    def test_non_english(self):
        for text in [
            "",
            "123",
            "2024",
            "IPv4地址",
            "中文",
            "αβ",
            "hello world",
            "IPv_4",
            "v4.0",
            "C++",
            "IPv4-6",
            "ａｂｃ",
            "٣",
        ]:
            with self.subTest(text=text):
                self.assertFalse(isPureEnglish(text))

    def test_clean_word_with_english(self):
        # 与调用方组合：getCleanWord 去除标点后再判断
        self.assertTrue(isPureEnglish(getCleanWord("IPv4")))
        self.assertTrue(isPureEnglish(getCleanWord("Wi-Fi")))  # 清洗后为 WiFi
        self.assertFalse(isPureEnglish(getCleanWord("123")))


if __name__ == "__main__":
    unittest.main()
