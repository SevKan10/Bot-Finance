import os
from dotenv import load_dotenv

from telegram import ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    ContextTypes,
    filters
)

from finance import process_transaction

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

HELP_TEXT = """
📌 Hướng dẫn

Ví dụ:

chi Cash 10000 bánh mì
thu Main 500000 bán đồ

Tài khoản:
• Main
• Saving
• Cash

Lệnh:
/sodu
/lichsu
/help
"""

keyboard = ReplyKeyboardMarkup(
    [
        ["/sodu", "/lichsu"],
        ["/help"]
    ],
    resize_keyboard=True
)


async def handle(update, context):

    text = update.message.text.strip()

    print("Tin nhan:", text)

    try:

        # ===== COMMANDS =====

        if text == "/help":

            await update.message.reply_text(
                HELP_TEXT,
                reply_markup=keyboard
            )
            return

        if text == "/sodu":

            await update.message.reply_text(
                "🚧 Chức năng đang phát triển",
                reply_markup=keyboard
            )
            return

        if text == "/lichsu":

            await update.message.reply_text(
                "🚧 Chức năng đang phát triển",
                reply_markup=keyboard
            )
            return

        # ===== TRANSACTION =====

        parts = text.split(maxsplit=3)

        if len(parts) < 4:
            raise Exception(
                "Cú pháp: chi Cash 10000 bánh mì"
            )

        action = parts[0]
        account = parts[1]
        amount = int(parts[2])
        note = parts[3]

        print(
            action,
            account,
            amount,
            note
        )

        new_balance = process_transaction(
            action,
            account,
            amount,
            note
        )

        await update.message.reply_text(
            f"""✅ Đã ghi nhận

Loại: {action}
Tài khoản: {account}
Số tiền: {amount:,}đ

Số dư mới:
{new_balance:,}đ

{HELP_TEXT}
""",
            reply_markup=keyboard
        )

    except Exception as e:

        print("LOI:", e)

        await update.message.reply_text(
            f"""❌ {e}

{HELP_TEXT}
""",
            reply_markup=keyboard
        )


app = ApplicationBuilder().token(
    TOKEN
).build()

app.add_handler(
    MessageHandler(
        filters.TEXT,
        handle
    )
)

print("Bot đang chạy...")

app.run_polling()