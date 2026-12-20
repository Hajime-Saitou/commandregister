# commandregister/base.py
# Copyright 2026, Hajime Saito. All rights reserved.
# MIT License. See LICENSE file in the project root for full license information.
# https://github.com/Hajime-Saitou/commandregister

from abc import ABC, abstractmethod
from typing import Any, Dict
from .parser import OptionSpec, ParsedCommandArgs, SlashCommandParser

class BaseSlashCommand(ABC):
    """スラッシュコマンドのベースクラス"""

    command_name: str
    usage: str = ""
    option_specs: list[OptionSpec] = []

    def __init__(self) -> None:
        self._parser = SlashCommandParser(self.option_specs)

    def build_usage(self) -> str:
        """明示的な usage があればそれを返し、なければオプション定義から生成"""
        if self.usage:
            return self.usage

        lines = [f"使い方: `{self.command_name}` [options] [args...]"]
        for spec in self.option_specs:
            short_part = f"{spec.short}, " if spec.short else ""
            req_part = " (必須)" if spec.required else ""
            type_part = "" if spec.is_flag else f" <{spec.value_type.__name__}>"
            lines.append(f"• `{short_part}{spec.long}{type_part}`{req_part}: {spec.help}")
        return "\n".join(lines)

    def parse_args(self, body: Dict[str, Any]) -> ParsedCommandArgs:
        """Slack payload の text をパース"""
        return self._parser.parse(body.get("text"))

    @abstractmethod
    def ack(self, body, ack) -> None:
        """Slackへ3秒以内に応答するための処理"""
        pass

    @abstractmethod
    def execute(self, respond, body, parsed_args) -> None:
        """メイン処理"""
        pass
