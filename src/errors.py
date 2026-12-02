"""Исключения транслятора."""


class LanguageError(Exception):
    """Базовая ошибка обработки входного языка."""


class LanguageSyntaxError(LanguageError):
    """Ошибка синтаксического разбора исходного текста."""


class SemanticError(LanguageError):
    """Ошибка проверки и вычисления значений конфигурации."""
