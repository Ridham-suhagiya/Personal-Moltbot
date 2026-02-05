import os
import logging
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters
from src.agent import PersonalAgent

# Load Environment from .env file
load_dotenv()

# Configuration
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
API_KEY = os.getenv("GEMINI_API_KEY")

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Initialize Agent
if not API_KEY:
    logger.error("GEMINI_API_KEY not found in environment variables.")
    exit(1)

agent = PersonalAgent(api_key=API_KEY)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="Hello! I'm your personal bot. How can I help you today?"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    user_message = update.message.text
    
    # Send typing action
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
    
    # Log incoming message info for manual mapping
    username = update.effective_user.username or "Unknown"
    logger.info(f"Incoming message from @{username} (ID: {user_id}): {user_message}")
    
    # Get response from Agent
    response_text = await agent.send_message(user_id, user_message)
    
    # Send response back to Telegram
    logger.info(f"Bot Response to {user_id}: {response_text}")
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=response_text
    )

if __name__ == '__main__':
    if not TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not found in environment variables.")
        exit(1)
        
    application = ApplicationBuilder().token(TOKEN).build()
    
    start_handler = CommandHandler('start', start)
    message_handler = MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message)
    
    application.add_handler(start_handler)
    application.add_handler(message_handler) # Handle all text messages
    
    logger.info("Bot is running...")
    application.run_polling()
