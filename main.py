import logging
import datetime
import os
from tinydb import TinyDB, Query
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Database Setup
db = TinyDB('db.json')
Expense = Query()

logging.basicConfig(level=logging.INFO)
MEMBERS = ["Gehan", "Dinusha", "Rashen"]

def get_current_month():
    return datetime.datetime.now().strftime("%Y-%m")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "🏠 **Apartment Manager Ready**\n\n/add [නම] [වර්ගය] [මුදල]\n/status - වාර්තාව\n/details - සියලු විස්තර"
    await update.message.reply_text(msg, parse_mode='Markdown')

async def add_expense(update: Update, context: ContextTypes.DEFAULT_TYPE):
    month = get_current_month()
    try:
        name = context.args[0].capitalize()
        category = context.args[1]
        amount = float(context.args[2])

        if name in MEMBERS:
            db.insert({'month': month, 'name': name, 'category': category, 'amount': amount})
            await update.message.reply_text(f"✅ සටහන් කළා: {name} - {category} - {amount}")
        else:
            await update.message.reply_text("❌ නම වැරදියි.")
    except:
        await update.message.reply_text("❌ උදා: /add Gehan Gas 1500")

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    month = get_current_month()
    records = db.search(Expense.month == month)
    total = sum(r['amount'] for r in records)
    per_person = total / 3 if total > 0 else 0
    
    summary = {name: 0.0 for name in MEMBERS}
    for r in records: summary[r['name']] += r['amount']

    report = f"📊 **වාර්තාව: {month}**\n💰 මුළු: {total:.2f}\n"
    for name, paid in summary.items():
        bal = per_person - paid
        tag = "⚠️ ගෙවන්න" if bal > 0 else "✅ වැඩිපුර"
        report += f"👤 {name}: {paid:.2f} ({tag}: {abs(bal):.2f})\n"
    await update.message.reply_text(report, parse_mode='Markdown')

if __name__ == '__main__':
    TOKEN = os.getenv("TOKEN")
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add_expense))
    app.add_handler(CommandHandler("status", status))
    app.run_polling()
