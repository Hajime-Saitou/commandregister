# commandregister/samples/sample.py
# Copyright 2026, Hajime Saito. All rights reserved.
# MIT License. See LICENSE file in the project root for full license information.
# https://github.com/Hajime-Saitou/commandregister

import os
from commandregister import SlashCommandRegister
from commands import HelloCommand

if __name__ == "__main__":
    register = SlashCommandRegister(
        bot_token=os.environ["SLACK_BOT_TOKEN"],
        app_token=os.environ["SLACK_APP_TOKEN"],
    )
    register.append(HelloCommand())
    register.mount()
