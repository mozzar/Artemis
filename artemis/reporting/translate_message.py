from __future__ import annotations

import tempfile
from functools import lru_cache
from pathlib import Path
from typing import Callable, Optional

from jinja2 import Environment

from artemis.reporting.base.language import Language
from artemis.reporting.exceptions import TranslationNotFoundException
from artemis.reporting.export.translations import install_translations


@lru_cache(maxsize=16)
def _get_translator(language: Language) -> Callable[[str], str]:
    environment = Environment(extensions=["jinja2.ext.i18n"])
    with tempfile.TemporaryDirectory() as tmp_dir:
        translations_path = Path(tmp_dir) / "translations.po"
        compiled_path = Path(tmp_dir) / "compiled_translations.mo"
        install_translations(language, environment, translations_path, compiled_path)
    return environment.gettext


def translate_status_message(status_reason: Optional[str], language: Optional[Language]) -> Optional[str]:
    if not status_reason or not language:
        return status_reason

    translator = _get_translator(language)
    try:
        return translator(status_reason)
    except TranslationNotFoundException:
        return status_reason
