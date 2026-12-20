# commandregister/samples/commands/hello_command.py
# Copyright 2026, Hajime Saito. All rights reserved.
# MIT License. See LICENSE file in the project root for full license information.
# https://github.com/Hajime-Saitou/commandregister

from commandregister import BaseSlashCommand, OptionSpec

class HelloCommand(BaseSlashCommand):
    command_name = "/hello"
    usage = (
        "使い方: `/hello --name <名前>`\n"
        "例: `/hello --name=John`"
    )

    option_specs = [
        OptionSpec(name="name", long="--name", short="-n", required=True, help="名前"),
    ]

    def ack(self, body, ack):
        ack("コマンドを検証中...")

    def execute(self, respond, body, parsed_args):
        name = parsed_args.options["name"]

        respond(
            f"Hello, {name}!"
        )
