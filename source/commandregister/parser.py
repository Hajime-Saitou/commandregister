# commandregister/parser.py
# Copyright 2026, Hajime Saito. All rights reserved.
# MIT License. See LICENSE file in the project root for full license information.
# https://github.com/Hajime-Saitou/commandregister

from __future__ import annotations
from dataclasses import dataclass, field
import shlex
from typing import Any


class CommandParseError(Exception):
    """コマンドパラメーターのパース失敗を表す例外"""

@dataclass(frozen=True)
class OptionSpec:
    """オプションパラメーター定義"""

    name: str  # 格納先キー名（例: "target"）
    long: str  # 例: "--target"
    short: str | None = None  # 例: "-t"
    required: bool = False
    value_type: type = str  # str, int, float, bool
    default: Any = None
    is_flag: bool = False  # True の場合は値を持たない真偽値フラグ
    help: str = ""

@dataclass
class ParsedCommandArgs:
    """パース結果"""

    options: dict[str, Any] = field(default_factory=dict)
    positionals: list[str] = field(default_factory=list)
    help_requested: bool = False

class SlashCommandParser:
    """スラッシュコマンド文字列を OptionSpec に基づいて解析するパーサー"""

    def __init__(self, specs: list[OptionSpec] | None = None) -> None:
        self.specs = specs or []
        self._by_flag: dict[str, OptionSpec] = {}
        for spec in self.specs:
            self._by_flag[spec.long] = spec
            if spec.short:
                self._by_flag[spec.short] = spec

    def parse(self, raw_text: str | None) -> ParsedCommandArgs:
        text = (raw_text or "").strip()
        result = ParsedCommandArgs(
            options={spec.name: spec.default for spec in self.specs}
        )

        if not text:
            self._validate_required(result)
            return result

        try:
            tokens = shlex.split(text)
        except ValueError as exc:
            raise CommandParseError(f"クォートの閉じ忘れなど書式が不正です: {exc}") from exc

        i = 0
        while i < len(tokens):
            token = tokens[i]

            if token in ("-h", "--help", "help"):
                result.help_requested = True
                return result

            if token == "--":
                result.positionals.extend(tokens[i + 1 :])
                break

            if token.startswith("-"):
                flag, inline_value, has_inline = self._split_inline_value(token)
                spec = self._by_flag.get(flag)
                if spec is None:
                    raise CommandParseError(f"不明なオプションです: {flag}")

                if spec.is_flag:
                    if has_inline:
                        result.options[spec.name] = self._cast_bool(inline_value, flag)
                    else:
                        result.options[spec.name] = True
                    i += 1
                    continue

                if has_inline:
                    raw_value = inline_value
                    i += 1
                else:
                    if i + 1 >= len(tokens):
                        raise CommandParseError(f"オプション {flag} に値が必要です。")
                    raw_value = tokens[i + 1]
                    i += 2

                result.options[spec.name] = self._cast_value(raw_value, spec.value_type, flag)
            else:
                result.positionals.append(token)
                i += 1

        self._validate_required(result)
        return result

    @staticmethod
    def _split_inline_value(token: str) -> tuple[str, str, bool]:
        if "=" in token:
            flag, val = token.split("=", 1)
            return flag, val, True
        return token, "", False

    @staticmethod
    def _cast_bool(raw: str, flag: str) -> bool:
        lowered = raw.lower()
        if lowered in ("1", "true", "yes", "on"):
            return True
        if lowered in ("0", "false", "no", "off"):
            return False
        raise CommandParseError(f"オプション {flag} は真偽値である必要があります: {raw}")

    @staticmethod
    def _cast_value(raw: str, value_type: type, flag: str) -> Any:
        if value_type is bool:
            return SlashCommandParser._cast_bool(raw, flag)
        try:
            return value_type(raw)
        except (ValueError, TypeError) as exc:
            raise CommandParseError(
                f"オプション {flag} の型変換に失敗しました（期待: {value_type.__name__}）: {raw}"
            ) from exc

    def _validate_required(self, result: ParsedCommandArgs) -> None:
        missing = [
            spec.long
            for spec in self.specs
            if spec.required and result.options.get(spec.name) is None
        ]
        if missing:
            raise CommandParseError(f"必須オプションが不足しています: {', '.join(missing)}")
