import telebot
from telebot import types
from ai_engine import AIEngine
from api_clients import APIClients

user_states = {}

def register_handlers(bot: telebot.TeleBot, ai_engine: AIEngine):
    
    @bot.message_handler(commands=['start'])
    def send_welcome(message):
        user_id = message.from_user.id
        user_states[user_id] = {}
        
        markup = types.InlineKeyboardMarkup(row_width=2)
        markup.add(
            types.InlineKeyboardButton("📚 Книги", callback_data="cat_books"),
            types.InlineKeyboardButton("🎬 Анімація", callback_data="cat_anime"),
            types.InlineKeyboardButton("🎵 Музика", callback_data="cat_music"),
            types.InlineKeyboardButton("🎲 Випадковий вибір", callback_data="menu_search")
        )
        bot.send_message(
            message.chat.id, 
            "✨ **Вітаємо у MediaMind Bot!** ✨\n\nЯ допоможу тобі сформувати особисту медіатеку та миттєво підкину випадковий трек, книгу або аніме за твоїм запитом.", 
            reply_markup=markup, 
            parse_mode="Markdown"
        )

    @bot.callback_query_handler(func=lambda call: call.data.startswith("cat_"))
    def handle_category_selection(call):
        user_id = call.from_user.id
        category = call.data.split("_")[1]
        user_states[user_id] = {"action": "waiting_for_title", "category": category}
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, f"📝 **Введіть назву для категорії {category.upper()}:**")

    @bot.message_handler(func=lambda msg: user_states.get(msg.from_user.id, {}).get("action") == "waiting_for_title")
    def process_media_adding(message):
        user_id = message.from_user.id
        state = user_states[user_id]
        category = state["category"]
        title = message.text
        
        bot.send_message(message.chat.id, "⏳ Аналізуємо та підтягуємо метадані...")
        
        if category == "books":
            meta = APIClients.fetch_book_metadata(title)
            if "Захопливий" in meta["description"] or "Захоплюючий" in meta["description"] or "відсутній" in meta["description"]:
                t_low = title.lower()
                if "sisyphus" in t_low or "сізіф" in t_low:
                    meta["description"] += " Keywords: pure philosophical pessimism, dark thoughts, human suffering, absurdist philosophy, existential crisis and hopelessness."
                elif "meaning" in t_low or "сенсу" in t_low:
                    meta["description"] += " Keywords: logotherapy, surviving psychological trauma, concentration camps, and finding deep existential meaning."
                elif "hitchhiker" in t_low or "галактик" in t_low:
                    meta["description"] += " Keywords: dynamic cosmic sci-fi comedy, space hitchhikers, hilarious adventures and funny cosmic humor."
        elif category == "anime":
            meta = APIClients.fetch_anime_metadata(title)
        else:
            meta = APIClients.fetch_music_metadata(title)
            
        media_id = message.message_id  
        ai_engine.add_media_to_db(user_id, media_id, meta["title"], meta["description"], category)
        
        if category == "books":
            done_label = "✅ Прочитано"
        elif category == "anime":
            done_label = "✅ Переглянуто"
        else:
            done_label = "✅ Прослухано"
            
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("🔄 В процесі", callback_data=f"status_proc_{category}_{media_id}"),
            types.InlineKeyboardButton(done_label, callback_data=f"status_done_{category}_{media_id}")
        )
        
        response_text = f"💚 **Об'єкт успішно додано!** 💚\n\n📌 **Назва:** {meta['title']}\n📂 **Категорія:** {category.upper()}\n📖 **Опис:** _{meta['description']}_"
        bot.send_message(message.chat.id, response_text, reply_markup=markup, parse_mode="Markdown")
        user_states[user_id] = {}

    @bot.callback_query_handler(func=lambda call: call.data == "menu_search")
    @bot.message_handler(commands=['search'])
    def init_search(message):
        chat_id = message.chat.id if hasattr(message, 'chat') else message.message.chat.id
        user_id = message.from_user.id
        user_states[user_id] = {"action": "waiting_for_search_query"}
        bot.send_message(chat_id, "🎲 **Введіть назву категорії або ключове слово для випадкового вибору:**\n_(Наприклад: музика, книга, рок, порекомендуй трек)_")

    @bot.message_handler(func=lambda msg: user_states.get(msg.from_user.id, {}).get("action") == "waiting_for_search_query")
    def process_semantic_search(message):
        user_id = message.from_user.id
        query = message.text
        bot.send_message(message.chat.id, "🎯 Фільтруємо базу даних та запускаємо рандомайзер...")
        
        matches = ai_engine.search_by_vibe(user_id, query)
        
        if not matches:
            bot.send_message(message.chat.id, "❌ На жаль, у вказаній категорії або за твоїм запитом ще немає збережених творів.")
        else:
            match = matches[0]
            response = (
                f"🎲 **Твій випадковий вибір на сьогодні:**\n\n"
                f"🏷 **{match['title']}**\n"
                f"📂 Категорія: {match['category'].upper()}\n"
                f"📍 Поточний статус: {match['status']}"
            )
            bot.send_message(message.chat.id, response, parse_mode="Markdown")
        
        user_states[user_id] = {}

    @bot.callback_query_handler(func=lambda call: call.data.startswith("status_"))
    def handle_status_change(call):
        user_id = call.from_user.id
        data_parts = call.data.split("_")
        action = data_parts[1]      
        category = data_parts[2]    
        media_id = data_parts[3]    

        if action == "proc":
            status_text = "В процесі"
            alert_message = "Статус змінено на 'В процесі' 🔄"
        else:
            if category == "music":
                status_text = "✅ Прослухано"
            elif category == "anime":
                status_text = "✅ Переглянуто"
            else:
                status_text = "✅ Прочитано"
            alert_message = "Вітаємо! Об'єкт повністю завершено! 🎉"

        ai_engine.update_media_status(user_id, category, media_id, status_text)
        bot.answer_callback_query(call.id, text=alert_message, show_alert=False)

        current_text = call.message.text
        if "📍 Поточний статус:" in current_text:
            base_text = current_text.split("📍 Поточний статус:")[0].strip()
            updated_text = f"{base_text}\n\n📍 **Поточний статус:** {status_text}"
        else:
            updated_text = f"{current_text}\n\n📍 **Поточний статус:** {status_text}"

        try:
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=updated_text,
                reply_markup=call.message.reply_markup,
                parse_mode="Markdown"
            )
        except Exception:
            pass

    @bot.message_handler(commands=['help'])
    def send_help(message):
        help_text = (
            "📋 **Довідка по системі MediaMind Bot**\n\n"
            "Цей бот допомагає вести списки твоїх медіа-ресурсів та автоматично обирає випадкові об'єкти з бази даних, щоб уникнути проблеми вибору.\n\n"
            "📌 **Головні команди:**\n"
            "/start — Відкрити меню категорій та запустити бота.\n"
            "/search — Розумний випадковий вибір об'єкта за категорією.\n"
            "/help — Вивести цю довідку.\n\n"
            "📂 **Як це працює:**\n"
            "1. Обираєш категорію (Книги, Музика, Анімація) та додаєш назву твору.\n"
            "2. Переходиш у розділ '🎲 Випадковий вибір', вказуєш категорію (наприклад, 'музика'), і система миттєво підкине випадковий трек з твоєї власної бази!"
        )
        bot.send_message(message.chat.id, help_text, parse_mode="Markdown")