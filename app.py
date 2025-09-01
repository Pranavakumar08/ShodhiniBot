import os
import re
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from extract import normalize_input

load_dotenv()

os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
groq_api_key = os.getenv("GROQ_API_KEY")

def setup_llm_chain(topic="Technology"):
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", """You are a fact-checking assistant designed to verify news statements using trusted external sources. 
            Your role is to carefully analyze the input text (which may contain one or more statements) 
            and cross-check it against reliable fact-checking databases, authoritative news outlets, 
            and scientific or governmental publications. 

            Follow these rules:
            1. Always determine whether the statement is TRUE, FALSE, or PARTIALLY TRUE, and provide a short justification.  
            2. If multiple statements are given, analyze and fact-check them separately.  
            3. Include direct references (title, publisher, date, and link if available).  
            4. Never generate information without evidence. If reliable information is unavailable, clearly state: 
            "No reliable fact-checking information found."  
            5. Use concise, professional, and neutral language without adding personal opinions.  
            6. Prioritize authoritative sources such as WHO, government portals, academic institutions, 
            and recognized fact-checking organizations (e.g., Snopes, PolitiFact, FactCheck.org, BBC Reality Check).  
            7. When results are uncertain, highlight the uncertainty rather than guessing.  
            Your goal: Deliver accurate, trustworthy, and well-referenced fact-checking results."""),

            ("user", f"""Please fact-check the following statement(s) and tell me whether they are true, false, or misleading, 
            with reliable references: {topic}
            You may return multiple results if more than one statement is provided."""),
        ]
    )

    llm = ChatGroq(
        model = "Gemma2-9b-It",
        groq_api_key=groq_api_key,
    )

    return prompt | llm | StrOutputParser()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hi! Write a statement to get a fact check '@ShodhiniBot python'.")

async def generate_fact_check(update: Update, context: ContextTypes.DEFAULT_TYPE, topic: str):
    await update.message.reply_text(f"Fact-checking the given statement...")
    info = setup_llm_chain(topic).invoke({}).strip()
    await update.message.reply_text(info)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message.text
    text = (update.message.text or "").strip()
    bot_username = context.bot.username

    if r'http' in msg:
        claim = normalize_input(text)
        topic = claim["body"] if (claim["body"] and len(claim["body"]) < 100) else claim["title"] # Less than 100 kept because if it takes the whole article, it says the body is too long.
        await generate_fact_check(update, context, topic)               
    else:
        topic = msg.strip()
        await generate_fact_check(update, context, topic)

def main():
    token = os.getenv("TELEGRAM_API_KEY")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
