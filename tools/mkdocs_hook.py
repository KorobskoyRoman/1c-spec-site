# -*- coding: utf-8 -*-
"""Регистрирует подсветку модулей 1С до сборки страниц."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bsl_lexer import register

register()
