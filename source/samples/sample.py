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
