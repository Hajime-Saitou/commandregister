# commandregister
Slackのスラッシュコマンドを実行するためのサーバーフレームワークです。
Slack Appsのソケットモードを利用し、slack-bolt側で待ち受けます。

## Slack Appsの準備
1. 任意のSlack Appsを作成します。
1. サイドメニューから[Settings] - [Socket Mode]を開きます。
1. [Connect using Socket Mode]内の項目を設定します。
   1. [Enable Socket Mode]を有効にします。
   1. [Features affected] - [Slash Commands]のリンクをクリックし、スラッシュコマンドを登録します。
1. サイドメニューから[Settings] - [Install Apps]を開き、任意のワークスペースへインストールします。
1. xobxで始まるBotトークンを取得します。
1. サイドメニューから[Settings] - [Basic Information]を開きます。
1. [App-Level Tokens]内に登録されているリンクをクリックし、xappで始まるAppsトークンを取得します。

## Pythonコードの準備
Python側でSlack Appsに登録したスラッシュコマンドを実装します。
ここでは引数にnameオプションをひとつ持つ/helloコマンドを例にします。

### コマンドクラスの実装
スラッシュコマンド1つに対し、BasSlashCommandクラスを基底にした派生クラスを作成します。
/helloコマンドをハンドリングするクラスなので名前をHelloCommandとしています。

1. クラス変数command_nameを設定します。Slack Appsで登録したコマンドと一致させます。
2. option_specはコマンドのオプションパラメーターです（省略可能）。ここではnameパラメーターを設定しています。
3. Slackへ3秒以内に応答を返すためのackメソッドを実装します。
4. 具体的な処理をexecuteメソッド内で実装します。
   
```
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
```

### レジスターへの登録と実行
スラッシュコマンドの統括はレジスタークラスで行ないます。

1. Slack Appsの準備手順で取得した2つのトークンをSlashCommandRegisterへ与えてインスタンスを作成します。
1. appendメソッドを使ってレジスターへスラッシュコマンドを登録します。ここではHelloCommandを登録しています。
    1. 複数のスラッシュコマンドを登録したい場合は連続してappendメソッドを呼び出します。
1. スラッシュコマンドを登録し終わったらmountメソッドを呼び出してSlack側のスラッシュコマンド実行を待ち受けます。

```
register = SlashCommandRegister(
    bot_token=os.environ["SLACK_BOT_TOKEN"],
    app_token=os.environ["SLACK_APP_TOKEN"],
)
register.add(HelloCommand())
register.mount()
```
