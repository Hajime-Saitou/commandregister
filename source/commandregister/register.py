# commandregister/register.py
# Copyright 2026, Hajime Saito. All rights reserved.
# MIT License. See LICENSE file in the project root for full license information.
# https://github.com/Hajime-Saitou/commandregister

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

from .base import BaseSlashCommand
from .parser import CommandParseError

def _build_lazy_runner(command: BaseSlashCommand):
    def lazy_runner(respond, body):
        try:
            parsed_args = command.parse_args(body)
        except CommandParseError as e:
            respond(f"入力エラー: {e}\n\n{command.build_usage()}")
            return

        if parsed_args.help_requested:
            respond(command.build_usage())
            return

        command.execute(respond=respond, body=body, parsed_args=parsed_args)

    return lazy_runner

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
                lazy=[_build_lazy_runner(cmd)],
            )

        handler = SocketModeHandler(self.app, self.app_token)
        handler.start()
