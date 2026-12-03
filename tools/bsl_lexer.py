# -*- coding: utf-8 -*-
"""Подсветка языка 1С для страниц сайта."""
import re

from pygments.lexer import RegexLexer
from pygments.token import Comment, Keyword, Literal, Name, Number, Operator, String, Text

KEYWORDS = (
    "СГРУППИРОВАТЬ",
    "УПОРЯДОЧИТЬ",
    "АВТОУПОРЯДОЧИВАНИЕ",
    "ОБЪЕДИНИТЬ",
    "ВНУТРЕННЕЕ",
    "СОЕДИНЕНИЕ",
    "ИМЕЮЩИЕ",
    "ПОМЕСТИТЬ",
    "ПЕРИОДАМИ",
    "РАЗЛИЧНЫЕ",
    "ВЫБРАТЬ",
    "ПЕРВЫЕ",
    "ИТОГИ",
    "ГДЕ",
    "КонецПроцедуры",
    "КонецФункции",
    "КонецПопытки",
    "КонецЦикла",
    "КонецЕсли",
    "Процедура",
    "Функция",
    "ИначеЕсли",
    "Исключение",
    "Попытка",
    "Возврат",
    "Продолжить",
    "Прервать",
    "Экспорт",
    "Каждого",
    "Тогда",
    "Иначе",
    "Пока",
    "Цикл",
    "Если",
    "Для",
    "Новый",
    "Перем",
    "Знач",
    "Выполнить",
    "Перейти",
    "ВызватьИсключение",
    "Или",
    "Не",
    "Из",
    "По",
    "И",
)


class BslLexer(RegexLexer):
    name = "1C Enterprise"
    aliases = ["bsl", "1c"]
    filenames = ["*.bsl"]
    flags = re.MULTILINE | re.IGNORECASE

    tokens = {
        "root": [
            (r"//.*?$", Comment.Single),
            (r'"(?:[^"]|"")*"', String.Double),
            (r"'[^'\n]*'", Literal.Date),
            (r"&[A-Za-zА-Яа-яЁё_]+", Comment.Preproc),
            (r"\b\d+(?:\.\d+)?\b", Number),
            ("\\b(?:" + "|".join(KEYWORDS) + ")\\b", Keyword),
            (r"\b(?:Истина|Ложь|Неопределено|NULL)\b", Literal),
            (r"[A-Za-zА-Яа-яЁё_][A-Za-zА-Яа-яЁё_0-9]*", Name),
            (r"\s+", Text),
            (r"[+\-*/%=<>]+", Operator),
            (r".", Text),
        ]
    }


def register():
    import pygments.lexers as lexers

    current = lexers.get_lexer_by_name
    if getattr(current, "_bsl", False):
        return
    original = current

    def get_lexer_by_name(alias, **options):
        if str(alias).lower() in {"bsl", "1c"}:
            return BslLexer(**options)
        return original(alias, **options)

    get_lexer_by_name._bsl = True
    lexers.get_lexer_by_name = get_lexer_by_name
    try:
        import pymdownx.highlight as highlight
    except ImportError:
        return
    highlight.get_lexer_by_name = get_lexer_by_name
