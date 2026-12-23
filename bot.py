# -*- coding: utf-8 -*-
"""にゃんこ大戦争 セーブ編集 Discord Bot
引き継ぎコードを受け取り、猫缶・XP・全キャラをカンストさせて新しいコードを返す。
"""

import os
import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.environ.get("DISCORD_TOKEN", "")
if not TOKEN:
    raise SystemExit("DISCORD_TOKEN が設定されていません")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")


@bot.tree.command(name="edit", description="セーブを編集して猫缶カンスト")
@app_commands.describe(
    transfer_code="引き継ぎコード（ゲーム内で発行）",
    confirmation_code="認証番号（ゲーム内で発行）"
)
async def edit(
    interaction: discord.Interaction,
    transfer_code: str,
    confirmation_code: str,
):
    await interaction.response.defer(ephemeral=True)

    try:
        from bcsfe_wrapper_python.wrapper import BCSFEWrapper

        save = BCSFEWrapper.from_transfer_code(
            transfer_code, confirmation_code, cc="jp"
        )
        save.set_catfood(99999)
        save.max_xp()
        save.unlock_all_cats()

        new_transfer, new_confirm = save.upload_to_server()

        await interaction.followup.send(
            f"✅ 編集完了\n"
            f"**新しい引き継ぎコード**: `{new_transfer}`\n"
            f"**新しい認証番号**: `{new_confirm}`\n\n"
            f"ゲーム内で「機種変更」→「手続きしたデータを引継ぐ」から入力してください。",
            ephemeral=True,
        )

    except Exception as e:
        await interaction.followup.send(
            f"❌ 失敗: `{type(e).__name__}: {e}`",
            ephemeral=True,
        )


bot.run(TOKEN)
