# commandregister/register.py
# Copyright 2026, Hajime Saito. All rights reserved.
# MIT License. See LICENSE file in the project root for full license information.
# https://github.com/Hajime-Saitou/commandregister

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from .base import BaseSlashCommand

class SlashCommandRegister:
    def __init__(self, bot_token: str, app_token: str) -> None:
        self.app = App(token=bot_token)
        self.app_token = app_token
        self._commands: list[BaseSlashCommand] = []

    def append(self, command: BaseSlashCommand) -> "SlashCommandRegister":
        if not getattr(command, "command_name", None):
            raise ValueError(f"{command.__class__.__name__} に command_name が定義されていません。")
        self._commands.append(command)
        return self

    def mount(self) -> None:
        if not self._commands:
            raise ValueError("登録されたコマンドがありません。")

        for cmd in self._commands:
            self.app.command(cmd.command_name)(
                ack=cmd.ack,
                lazy=[cmd.execute],
            )

        handler = SocketModeHandler(self.app, self.app_token)
        handler.start()
