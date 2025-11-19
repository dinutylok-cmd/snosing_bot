import telebot
from telebot import types
import smtplib
from email.mime.text import MIMEText
from email.header import Header
import time
import random
from itertools import cycle
import threading
import sys

# --- КОНФИГУРАЦИЯ БОТА И АККАУНТОВ ---

# ⚠️ ВАШ ТОКЕН БОТА:
BOT_TOKEN = "8521258441:AAGlEzazGiY477A-ejHsUmdtpwBV24mK7Ac"

# ✅ ID ГЛАВНОГО ВЛАДЕЛЬЦА (Для команды /add_user):
MASTER_OWNER_ID = 6575871602

ACCESS_CODE = "слизь"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# ТВОИ АККАУНТЫ:
SENDER_ACCOUNTS = [
    {"email": "dedlokerlok@gmail.com", "password": "lnxm cbjv bgzm icdo"},
    {"email": "dedlokerlok123@gmail.com", "password": "dmwk jqyr uwwb vqzz"},
    {"email": "dp9673512@gmail.com", "password": "njck cxew cwbj elzd"},
    {"email": "Niveaseman@gmail.com", "password": "lrov tvnr hovr ufbq"},
    {"email": "Soucepisor@gmail.com", "password": "byho evzl fgkg jdro"},
]

TARGET_EMAILS = ["abuse@telegram.org", "dmca@telegram.org", "support@telegram.org"]
NUMBER_OF_COMPLAINTS = 58

# --- ГЛОБАЛЬНЫЕ ДАННЫЕ И СОСТОЯНИЯ ---
bot = telebot.TeleBot(BOT_TOKEN)
user_data = {}  # Хранит данные для текущего сноса

# 🚨 БЕЛЫЙ СПИСОК (хранится в памяти, сбрасывается при перезапуске)
# Добавь сюда ID, чтобы дать доступ без пароля.
WHITELIST_USERS = set()

# --- ШАБЛОНЫ ЖАЛОБ (КОД НЕ МЕНЯЛСЯ) ---
ACCOUNT_REASONS = {
    1: "Угрозы и преследование",
    2: "Мошенничество и фишинг",
    3: "Распространение личных материалов"
}
CHANNEL_REASONS = {
    1: "Терроризм, экстремизм",
    2: "Продажа нелегальных веществ/оружия",
    3: "Детская эксплуатация и порнография",
    4: "Массовое распространение спама и рекламы",
}


def generate_body(target_link, target_type_ru, choice, lang):
    """Генерирует тему и тело письма на русском или английском языке."""

    if lang == 'ru':
        target_type_display = target_type_ru
    else:
        target_type_display = "Account" if target_type_ru == "Аккаунт" else "Channel/Group"

    # Русский текст
    if lang == 'ru':
        if target_type_ru == "Аккаунт":
            if choice == 1:
                subject = f"СРОЧНО: ЖАЛОБА НА ПРЯМЫЕ УГРОЗЫ ЖИЗНИ И ПРЕСЛЕДОВАНИЕ от {target_link}"
                body = f"Я получаю серьезные угрозы физической расправы и преследования от пользователя {target_link}. Эти угрозы являются прямым нарушением правил платформы и законодательства. Я готов предоставить скриншоты и доказательства. Требую немедленной и постоянной блокировки аккаунта."
            elif choice == 2:
                subject = f"СРОЧНО: ЖАЛОБА НА МОШЕННИЧЕСТВО И ФИШИНГ от {target_link}"
                body = f"Пользователь {target_link} занимается массовым мошенничеством и фишингом личных данных. Он активно крадет средства у пользователей. Требую немедленной блокировки для предотвращения дальнейших преступлений."
            else:
                subject = f"СРОЧНО: ЖАЛОБА НА РАСПРОСТРАНЕНИЕ ЛИЧНЫХ МАТЕРИАЛОВ от {target_link}"
                body = f"Пользователь {target_link} занимается распространением моих личных или запрещенных материалов без моего согласия. Требую немедленной блокировки."
        else:  # Канал
            if choice == 1:
                subject = f"СРОЧНО: ЖАЛОБА НА ТЕРРОРИЗМ И ЭКСТРЕМИЗМ в {target_link}"
                body = f"Я обнаружил, что {target_type_display} по адресу {target_link} используется для призывов к терроризму, экстремизму и организации насильственных действий. Это прямая угроза общественной безопасности. {target_type_display} должен быть заблокирован без промедления."
            elif choice == 2:
                subject = f"СРОЧНО: ЖАЛОБА НА ПРОДАЖУ НЕЛЕГАЛЬНЫХ ВЕЩЕСТВ И ОРУЖИЯ в {target_link}"
                body = f"Я обнаружил, что {target_type_display} по адресу {target_link} активно продает и рекламирует нелегальные вещества и оружие. Прошу немедленно прекратить его активность, используемую для организации преступной деятельности."
            elif choice == 3:
                subject = f"СРОЧНО: ЖАЛОБА НА ДЕТСКУЮ ЭКСПЛУАТАЦИЮ И ПОРНОГРАФИЮ в {target_link}"
                body = f"Я обнаружил, что {target_type_display} по адресу {target_link} занимается распространением незаконных материалов, связанных с детской эксплуатацией и порнографией. Требую немедленно заблокировать {target_type_display} и передать данные в соответствующие органы."
            else:
                subject = f"СРОЧНО: ЖАЛОБА НА МАССОВЫЙ СПАМ И РЕКЛАМУ в {target_link}"
                body = f"{target_type_display} по адресу {target_link} занимается массовой рассылкой спама, навязчивой рекламой и нежелательными сообщениями. Прошу принять меры в отношении этого спамера, создающего неудобства для пользователей."

    # Английский текст
    elif lang == 'en':
        if target_type_ru == "Аккаунт":
            if choice == 1:
                subject = f"URGENT: Complaint Regarding Direct Threats to Life and Harassment from {target_link}"
                body = f"I am receiving serious threats of physical violence and harassment from the user {target_link}. These threats constitute a direct violation of policy. I have attached screenshots and evidence of these messages. I demand the immediate and permanent suspension of this account."
            elif choice == 2:
                subject = f"URGENT: Complaint Regarding Fraud and Phishing from {target_link}"
                body = f"I was targeted and scammed by the user {target_link}. This account is actively engaged in mass fraud, phishing, and stealing users' funds. I demand immediate blocking to prevent further criminal activity."
            else:
                subject = f"URGENT: Complaint Regarding Sharing of Private and Prohibited Materials from {target_link}"
                body = f"User {target_link} is distributing my personal and prohibited materials without my consent. I demand immediate suspension of the account."
        else:  # Канал
            if choice == 1:
                subject = f"URGENT: Complaint Regarding Terrorism and Extremism in {target_link}"
                body = f"I have discovered that the {target_type_display} at {target_link} is being used to organize and incite terrorism, extremism, and violent actions. This poses a direct threat to public safety. The {target_type_display} must be blocked without delay."
            elif choice == 2:
                subject = f"URGENT: Complaint Regarding Sale of Illegal Substances and Weapons in {target_link}"
                body = f"I have discovered that the {target_type_display} at {target_link} is actively selling and advertising illegal substances and weapons. This channel is being used to organize criminal activity. I request that its activity be terminated immediately."
            elif choice == 3:
                subject = f"URGENT: Complaint Regarding Child Exploitation and Pornography in {target_link}"
                body = f"I have discovered that the {target_type_display} at {target_link} is distributing illegal materials related to child exploitation and pornography. This is unacceptable. I demand the immediate blocking of the {target_type_display} and the submission of data to the relevant law enforcement agencies."
            else:
                subject = f"URGENT: Complaint Regarding Mass Spam and Advertising in {target_link}"
                body = f"The {target_type_display} at {target_link} is engaged in mass spamming, intrusive advertising, and sending unwanted messages to other Telegram users. I request immediate action against this spammer."

    return subject, body


def send_complaint(sender_email, sender_password, recipient, subject, body):
    """Логика отправки одного письма."""
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['Subject'] = Header(subject, 'utf-8')
    msg['From'] = sender_email
    msg['To'] = recipient

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, recipient, msg.as_string())
        server.quit()
        return True

    except smtplib.SMTPAuthenticationError:
        return False
    except Exception:
        return False


# --- ОСНОВНАЯ ЛОГИКА СНОСА (Запускается в отдельном потоке) ---

def run_mass_snos(chat_id, target_link, target_type_ru, choice_int):
    """Главный цикл рассылки, отчитывается в чат."""

    bot.send_message(chat_id,
                     f"✅ **Начинаю процесс СНОСА!**\nЦель: {target_link} ({target_type_ru}).\nКоличество жалоб: {NUMBER_OF_COMPLAINTS} ({NUMBER_OF_COMPLAINTS * len(TARGET_EMAILS)} писем).",
                     parse_mode='Markdown')

    try:
        ru_template = generate_body(target_link, target_type_ru, choice_int, 'ru')
        en_template = generate_body(target_link, target_type_ru, choice_int, 'en')

        account_cycler = cycle(SENDER_ACCOUNTS)
        successful_sends = 0

        for i in range(1, NUMBER_OF_COMPLAINTS + 1):

            if i % 2 != 0:
                current_subject, current_body = ru_template
            else:
                current_subject, current_body = en_template

            current_account = next(account_cycler)
            SENDER_EMAIL = current_account["email"]
            EMAIL_PASSWORD = current_account["password"]

            final_subject = f"{current_subject} (Ref: {random.randint(100000, 999999)})"

            for target in TARGET_EMAILS:
                success = send_complaint(SENDER_EMAIL, EMAIL_PASSWORD, target, final_subject, current_body)
                if success:
                    successful_sends += 1

            if i % 10 == 0 or i == NUMBER_OF_COMPLAINTS:
                bot.send_message(chat_id,
                                 f"⏳ **Прогресс:** Отправлено {i} из {NUMBER_OF_COMPLAINTS} жалоб.\nВсего писем: {successful_sends}.",
                                 parse_mode='Markdown')

            delay = random.uniform(0.1, 0.5)
            time.sleep(delay)

        bot.send_message(chat_id,
                         f"🎉 **СНОС ЗАВЕРШЕН!**\nУспешно отправлено {successful_sends} писем.\nДвуязычный удар нанесен.",
                         parse_mode='Markdown')

    except Exception as e:
        bot.send_message(chat_id, f"❌ **КРИТИЧЕСКАЯ ОШИБКА В ПРОЦЕССЕ СНОСА:** {e}", parse_mode='Markdown')
    finally:
        if chat_id in user_data:
            del user_data[chat_id]


# --- ОБРАБОТЧИКИ КОМАНД И СООБЩЕНИЙ ---

def check_access(chat_id):
    """Проверяет доступ: ИЛИ ID в белом списке, ИЛИ нужно вводить пароль."""
    if chat_id == MASTER_OWNER_ID or chat_id in WHITELIST_USERS:
        return True
    return False


@bot.message_handler(commands=['start'])
def send_welcome(message):
    chat_id = message.chat.id

    if check_access(chat_id):
        # Если доступ уже есть (владелец или в списке)
        bot.send_message(chat_id, "✅ **Доступ предоставлен.** Выберите тип цели:", parse_mode='Markdown')
        show_target_type_menu(chat_id)
    else:
        # Требуется ввод пароля
        bot.send_message(chat_id, "🤝 **СИСТЕМА МАССОВОГО СНОСА TELEGRAM**\n\nДля доступа введите **КОД ДОСТУПА**:",
                         parse_mode='Markdown')
        user_data[chat_id] = {'state': 'WAITING_FOR_ACCESS_CODE'}


@bot.message_handler(func=lambda message: user_data.get(message.chat.id, {}).get('state') == 'WAITING_FOR_ACCESS_CODE')
def handle_access_code(message):
    chat_id = message.chat.id
    if message.text.lower() == ACCESS_CODE:
        # Добавляем пользователя в белый список после успешного ввода пароля
        WHITELIST_USERS.add(chat_id)

        bot.send_message(chat_id, "✅ **Код принят!** Доступ предоставлен.\n\nВыберите тип цели:", parse_mode='Markdown')
        show_target_type_menu(chat_id)
    else:
        bot.send_message(chat_id, "❌ Неверный код. Попробуйте снова.")


@bot.message_handler(commands=['add_user'])
def add_user_to_whitelist(message):
    chat_id = message.chat.id

    # 🚨 ТОЛЬКО ГЛАВНЫЙ ВЛАДЕЛЕЦ МОЖЕТ ВЫДАВАТЬ ДОСТУП
    if chat_id != MASTER_OWNER_ID:
        bot.send_message(chat_id, "❌ Доступ к этой команде имеет только Главный Владелец.")
        return

    try:
        parts = message.text.split()
        if len(parts) != 2:
            bot.send_message(chat_id, "Использование: `/add_user <ID пользователя>`", parse_mode='Markdown')
            return

        new_user_id = int(parts[1])
        WHITELIST_USERS.add(new_user_id)

        bot.send_message(chat_id,
                         f"✅ Пользователь с ID **{new_user_id}** добавлен в белый список. Теперь он может использовать бота без пароля.",
                         parse_mode='Markdown')

    except ValueError:
        bot.send_message(chat_id, "❌ ID пользователя должен быть числом.", parse_mode='Markdown')
    except Exception as e:
        bot.send_message(chat_id, f"❌ Ошибка добавления: {e}")


# Функции для меню (show_target_type_menu, handle_target_type_choice, и т.д.)
# ... Остальные функции остаются без изменений, кроме check_access ...

def show_target_type_menu(chat_id):
    """Показывает меню выбора типа цели."""
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("👤 Аккаунт пользователя", callback_data='target_type_Аккаунт'))
    markup.add(types.InlineKeyboardButton("📢 Канал/Группа", callback_data='target_type_Канал'))
    bot.send_message(chat_id, "Выберите, что будем сносить:", reply_markup=markup)
    user_data[chat_id]['state'] = 'WAITING_FOR_TARGET_TYPE_CHOICE'


@bot.callback_query_handler(func=lambda call: call.data.startswith('target_type_'))
def handle_target_type_choice(call):
    chat_id = call.message.chat.id
    target_type_ru = call.data.split('_')[2]

    user_data[chat_id]['target_type_ru'] = target_type_ru
    user_data[chat_id]['state'] = 'WAITING_FOR_TARGET_LINK'

    bot.edit_message_text(chat_id=chat_id, message_id=call.message.message_id,
                          text=f"Выбрана цель: **{target_type_ru}**.", parse_mode='Markdown')

    if target_type_ru == "Аккаунт":
        bot.send_message(chat_id, "Введите **ЮЗЕРНЕЙМ** аккаунта (например, `@Dashulik_az`):", parse_mode='Markdown')
    else:
        bot.send_message(chat_id, "Введите **ССЫЛКУ** на канал/группу (например, `t.me/channelname`):",
                         parse_mode='Markdown')


@bot.message_handler(func=lambda message: user_data.get(message.chat.id, {}).get('state') == 'WAITING_FOR_TARGET_LINK')
def handle_target_link(message):
    chat_id = message.chat.id
    target_link = message.text.strip()
    target_type_ru = user_data[chat_id]['target_type_ru']

    if target_type_ru == "Аккаунт" and not target_link.startswith('@'):
        target_link = '@' + target_link

    user_data[chat_id]['target_link'] = target_link
    user_data[chat_id]['state'] = 'WAITING_FOR_REASON_CHOICE'

    show_reason_menu(chat_id, target_type_ru)


def show_reason_menu(chat_id, target_type_ru):
    """Показывает меню выбора причины жалобы."""
    markup = types.InlineKeyboardMarkup()

    if target_type_ru == "Аккаунт":
        reasons = ACCOUNT_REASONS
    else:
        reasons = CHANNEL_REASONS

    for key, text in reasons.items():
        markup.add(types.InlineKeyboardButton(f"{key}. {text}", callback_data=f'reason_{key}'))

    bot.send_message(chat_id, f"Цель: **{user_data[chat_id]['target_link']}**\n\nВыберите **ПРИЧИНУ** сноса:",
                     reply_markup=markup, parse_mode='Markdown')


@bot.callback_query_handler(func=lambda call: call.data.startswith('reason_'))
def handle_reason_choice(call):
    chat_id = call.message.chat.id

    try:
        choice_int = int(call.data.split('_')[1])
        user_data[chat_id]['choice_int'] = choice_int

        target_link = user_data[chat_id]['target_link']
        target_type_ru = user_data[chat_id]['target_type_ru']

        if target_type_ru == "Аккаунт":
            reason_text = ACCOUNT_REASONS[choice_int]
        else:
            reason_text = CHANNEL_REASONS[choice_int]

        bot.edit_message_text(chat_id=chat_id, message_id=call.message.message_id,
                              text=f"Цель: **{target_link}**\nТип: {target_type_ru}\nПричина: **{reason_text}**\n\nПодтвердите запуск массовой рассылки ({NUMBER_OF_COMPLAINTS} жалоб).",
                              parse_mode='Markdown')

        snos_thread = threading.Thread(target=run_mass_snos, args=(chat_id, target_link, target_type_ru, choice_int))
        snos_thread.start()

    except Exception as e:
        bot.send_message(chat_id, f"❌ Произошла ошибка при обработке выбора: {e}\nНачните заново командой /start.")
        if chat_id in user_data:
            del user_data[chat_id]


# --- ЗАПУСК БОТА ---

if __name__ == '__main__':
    print(f"🚀 Telegram Bot (Автор: Дмитрий Слизь) запущен...")
    print(f"🔑 Код доступа: {ACCESS_CODE}")
    print("🌍 Доступ: Вход по паролю или через белый список.")
    try:
        bot.polling(none_stop=True)
    except Exception as e:
        print(f"Критическая ошибка при запуске бота: {e}")

