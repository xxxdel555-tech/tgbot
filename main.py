import logging
import pytz
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Группировка городов по континентам с уникальными ID (без Антарктиды)
CONTINENTS_CONFIG = {
    'europe': {
        'name': '🌍 Европа',
        'regions': {
            'Западная Европа': {
                'Лондон': 'Europe/London',
                'Париж': 'Europe/Paris',
                'Берлин': 'Europe/Berlin',
                'Амстердам': 'Europe/Amsterdam',
                'Брюссель': 'Europe/Brussels',
                'Вена': 'Europe/Vienna',
                'Прага': 'Europe/Prague',
                'Мадрид': 'Europe/Madrid',
                'Лиссабон': 'Europe/Lisbon',
                'Дублин': 'Europe/Dublin',
                'Осло': 'Europe/Oslo',
                'Стокгольм': 'Europe/Stockholm',
                'Копенгаген': 'Europe/Copenhagen',
                'Цюрих': 'Europe/Zurich',
            },
            'Восточная Европа': {
                'Москва': 'Europe/Moscow',
                'Санкт-Петербург': 'Europe/Moscow',
                'Киев': 'Europe/Kiev',
                'Минск': 'Europe/Minsk',
                'Варшава': 'Europe/Warsaw',
                'Будапешт': 'Europe/Budapest',
                'Бухарест': 'Europe/Bucharest',
                'София': 'Europe/Sofia',
                'Белград': 'Europe/Belgrade',
                'Загреб': 'Europe/Zagreb',
                'Нижний Новгород': 'Europe/Moscow',
                'Казань': 'Europe/Moscow',
                'Ростов-на-Дону': 'Europe/Moscow',
                'Воронеж': 'Europe/Moscow',
                'Волгоград': 'Europe/Volgograd',
            },
            'Южная Европа': {
                'Рим': 'Europe/Rome',
                'Милан': 'Europe/Rome',
                'Афины': 'Europe/Athens',
                'Стамбул': 'Europe/Istanbul',
                'Барселона': 'Europe/Madrid',
                'Валенсия': 'Europe/Madrid',
            },
            'Северная Европа': {
                'Хельсинки': 'Europe/Helsinki',
                'Осло': 'Europe/Oslo',
                'Стокгольм': 'Europe/Stockholm',
                'Копенгаген': 'Europe/Copenhagen',
                'Рейкьявик': 'Atlantic/Reykjavik',
            }
        }
    },

    'north_america': {
        'name': '🌎 Северная Америка',
        'regions': {
            'США': {
                'Нью-Йорк': 'America/New_York',
                'Лос-Анджелес': 'America/Los_Angeles',
                'Чикаго': 'America/Chicago',
                'Хьюстон': 'America/Chicago',
                'Майами': 'America/New_York',
                'Сан-Франциско': 'America/Los_Angeles',
                'Денвер': 'America/Denver',
                'Вашингтон': 'America/New_York',
                'Бостон': 'America/New_York',
                'Сиэтл': 'America/Los_Angeles',
                'Атланта': 'America/New_York',
                'Даллас': 'America/Chicago',
            },
            'Канада': {
                'Торонто': 'America/Toronto',
                'Ванкувер': 'America/Vancouver',
                'Монреаль': 'America/Toronto',
                'Калгари': 'America/Edmonton',
                'Оттава': 'America/Toronto',
            },
            'Мексика': {
                'Мехико': 'America/Mexico_City',
                'Канкун': 'America/Cancun',
                'Гвадалахара': 'America/Mexico_City',
            }
        }
    },

    'asia': {
        'name': '🌏 Азия',
        'regions': {
            'Восточная Азия': {
                'Токио': 'Asia/Tokyo',
                'Осака': 'Asia/Tokyo',
                'Пекин': 'Asia/Shanghai',
                'Шанхай': 'Asia/Shanghai',
                'Гонконг': 'Asia/Hong_Kong',
                'Сеул': 'Asia/Seoul',
                'Тайбэй': 'Asia/Taipei',
                'Макао': 'Asia/Macau',
            },
            'Юго-Восточная Азия': {
                'Сингапур': 'Asia/Singapore',
                'Бангкок': 'Asia/Bangkok',
                'Куала-Лумпур': 'Asia/Kuala_Lumpur',
                'Джакарта': 'Asia/Jakarta',
                'Манила': 'Asia/Manila',
                'Хошимин': 'Asia/Ho_Chi_Minh',
                'Рангун': 'Asia/Yangon',
                'Пномпень': 'Asia/Phnom_Penh',
            },
            'Южная Азия': {
                'Нью-Дели': 'Asia/Kolkata',
                'Мумбаи': 'Asia/Kolkata',
                'Бангалор': 'Asia/Kolkata',
                'Ченнаи': 'Asia/Kolkata',
                'Карачи': 'Asia/Karachi',
                'Дакка': 'Asia/Dhaka',
                'Коломбо': 'Asia/Colombo',
            },
            'Центральная Азия': {
                'Астана': 'Asia/Almaty',
                'Ташкент': 'Asia/Tashkent',
                'Бишкек': 'Asia/Bishkek',
                'Душанбе': 'Asia/Dushanbe',
                'Ашхабад': 'Asia/Ashgabat',
            },
            'Западная Азия': {
                'Дубай': 'Asia/Dubai',
                'Абу-Даби': 'Asia/Dubai',
                'Доха': 'Asia/Qatar',
                'Эр-Рияд': 'Asia/Riyadh',
                'Тегеран': 'Asia/Tehran',
                'Баку': 'Asia/Baku',
                'Тбилиси': 'Asia/Tbilisi',
                'Ереван': 'Asia/Yerevan',
                'Иерусалим': 'Asia/Jerusalem',
                'Бейрут': 'Asia/Beirut',
                'Дамаск': 'Asia/Damascus',
                'Багдад': 'Asia/Baghdad',
            },
            'Россия (Азия)': {
                'Новосибирск': 'Asia/Novosibirsk',
                'Екатеринбург': 'Asia/Yekaterinburg',
                'Челябинск': 'Asia/Yekaterinburg',
                'Омск': 'Asia/Omsk',
                'Самара': 'Europe/Samara',
                'Уфа': 'Asia/Yekaterinburg',
                'Красноярск': 'Asia/Krasnoyarsk',
                'Пермь': 'Asia/Yekaterinburg',
                'Иркутск': 'Asia/Irkutsk',
                'Владивосток': 'Asia/Vladivostok',
                'Хабаровск': 'Asia/Vladivostok',
                'Якутск': 'Asia/Yakutsk',
            }
        }
    },

    'south_america': {
        'name': '🌎 Южная Америка',
        'regions': {
            'Бразилия': {
                'Рио-де-Жанейро': 'America/Sao_Paulo',
                'Сан-Паулу': 'America/Sao_Paulo',
                'Бразилиа': 'America/Sao_Paulo',
                'Сальвадор': 'America/Bahia',
            },
            'Аргентина': {
                'Буэнос-Айрес': 'America/Argentina/Buenos_Aires',
                'Кордова': 'America/Argentina/Cordoba',
                'Мендоса': 'America/Argentina/Mendoza',
            },
            'Другие страны': {
                'Богота': 'America/Bogota',
                'Лима': 'America/Lima',
                'Сантьяго': 'America/Santiago',
                'Каракас': 'America/Caracas',
                'Монтевидео': 'America/Montevideo',
                'Асунсьон': 'America/Asuncion',
                'Ла-Пас': 'America/La_Paz',
                'Кито': 'America/Guayaquil',
            }
        }
    },

    'africa': {
        'name': '🧑🏿‍🦰 Африка',
        'regions': {
            'Северная Африка': {
                'Каир': 'Africa/Cairo',
                'Александрия': 'Africa/Cairo',
                'Касабланка': 'Africa/Casablanca',
                'Тунис': 'Africa/Tunis',
                'Алжир': 'Africa/Algiers',
                'Триполи': 'Africa/Tripoli',
            },
            'Южная Африка': {
                'Кейптаун': 'Africa/Johannesburg',
                'Йоханнесбург': 'Africa/Johannesburg',
                'Дурбан': 'Africa/Johannesburg',
                'Претория': 'Africa/Johannesburg',
            },
            'Восточная Африка': {
                'Найроби': 'Africa/Nairobi',
                'Дар-эс-Салам': 'Africa/Dar_es_Salaam',
                'Кампала': 'Africa/Kampala',
                'Аддис-Абеба': 'Africa/Addis_Ababa',
            },
            'Западная Африка': {
                'Лагос': 'Africa/Lagos',
                'Абуджа': 'Africa/Lagos',
                'Аккра': 'Africa/Accra',
                'Дакар': 'Africa/Dakar',
            },
            'Центральная Африка': {
                'Киншаса': 'Africa/Kinshasa',
                'Луанда': 'Africa/Luanda',
                'Яунде': 'Africa/Douala',
            }
        }
    },

    'australia': {
        'name': '🌏 Австралия и Океания',
        'regions': {
            'Австралия': {
                'Сидней': 'Australia/Sydney',
                'Мельбурн': 'Australia/Melbourne',
                'Брисбен': 'Australia/Brisbane',
                'Перт': 'Australia/Perth',
                'Аделаида': 'Australia/Adelaide',
                'Канберра': 'Australia/Sydney',
                'Хобарт': 'Australia/Hobart',
            },
            'Новая Зеландия': {
                'Окленд': 'Pacific/Auckland',
                'Веллингтон': 'Pacific/Auckland',
                'Крайстчерч': 'Pacific/Auckland',
            },
            'Острова Тихого океана': {
                'Гонолулу': 'Pacific/Honolulu',
                'Папеэте': 'Pacific/Tahiti',
                'Нумеа': 'Pacific/Noumea',
                'Сува': 'Pacific/Fiji',
            }
        }
    }
}


def flatten_cities():
    """Создает плоский словарь всех городов для поиска"""
    flat_cities = {}
    for continent_config in CONTINENTS_CONFIG.values():
        for region in continent_config['regions'].values():
            flat_cities.update(region)
    return flat_cities


CITIES = flatten_cities()


async def send_start_message(update, context):
    """Отправляет приветственное сообщение"""
    total_cities = len(CITIES)
    total_continents = len(CONTINENTS_CONFIG)

    # Получаем имя пользователя
    user_name = "Друг"
    if hasattr(update, 'effective_user') and update.effective_user:
        user_name = update.effective_user.first_name

    message_text = (
        f"Привет, {user_name}! 👋\n\n"
        f"🌐 Я бот, который показывает текущее время в разных городах мира!\n"
        f"📍 В моей базе {total_cities} городов в {total_continents} регионах мира\n"
        f"🗺️ Все города разделены по континентам и странам\n\n"
        "📌 Используй команды:\n"
        "/continents - выбрать континент и город 🌍\n"
        "/search [город] - поиск города 🔍\n"
        "/all - время во всех городах (осторожно, много!) 📊\n"
        "/time - список всех городов 📋\n"
        "/help - помощь ❓"
    )

    # Определяем, как отправить сообщение
    try:
        if hasattr(update, 'message') and update.message:
            await update.message.reply_text(message_text)
        elif hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.message.edit_text(message_text)
        else:
            if hasattr(update, 'effective_chat') and update.effective_chat:
                await context.bot.send_message(chat_id=update.effective_chat.id, text=message_text)
    except Exception as e:
        logger.error(f"Ошибка при отправке сообщения: {e}")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляет приветственное сообщение при команде /start"""
    await send_start_message(update, context)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправляет сообщение с помощью"""
    help_text = (
        "🤖 Доступные команды:\n\n"
        "🌍 /continents - выбрать город по континенту\n"
        "🔍 /search [город] - найти время в городе\n"
        "📊 /all - показать время во всех городах\n"
        "📋 /time - показать все города списком\n"
        "❓ /help - показать это сообщение\n"
        "🏠 /start - начать заново\n\n"
        "📱 Управляй ботом с помощью кнопок!"
    )

    try:
        if hasattr(update, 'message') and update.message:
            await update.message.reply_text(help_text)
        elif hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.message.edit_text(help_text)
        else:
            if hasattr(update, 'effective_chat') and update.effective_chat:
                await context.bot.send_message(chat_id=update.effective_chat.id, text=help_text)
    except Exception as e:
        logger.error(f"Ошибка при отправке помощи: {e}")


def get_city_time(city_name: str, timezone: str) -> str:
    """Возвращает текущее время для города"""
    try:
        tz = pytz.timezone(timezone)
        current_time = datetime.now(tz)
        return current_time.strftime("%H:%M:%S")
    except Exception as e:
        logger.error(f"Ошибка получения времени для {city_name}: {e}")
        return "Ошибка"


async def continents_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показывает список континентов"""
    keyboard = []
    for continent_id, config in CONTINENTS_CONFIG.items():
        keyboard.append([InlineKeyboardButton(config['name'], callback_data=f"continent_{continent_id}")])

    keyboard.append([InlineKeyboardButton("🔙 В меню", callback_data="back_to_start")])

    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        if hasattr(update, 'message') and update.message:
            await update.message.reply_text("🌎 Выберите континент:", reply_markup=reply_markup)
        elif hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.message.edit_text("🌎 Выберите континент:", reply_markup=reply_markup)
    except Exception as e:
        logger.error(f"Ошибка при показе континентов: {e}")


async def time_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показывает список всех городов для выбора"""
    keyboard = []
    cities_list = list(CITIES.items())
    cities_list.sort()

    for i in range(0, len(cities_list), 2):
        row = []
        for j in range(2):
            if i + j < len(cities_list):
                city_name, _ = cities_list[i + j]
                row.append(InlineKeyboardButton(city_name, callback_data=f"city_{city_name}"))
        keyboard.append(row)

    keyboard.append([
        InlineKeyboardButton("🌍 По континентам", callback_data="show_continents"),
        InlineKeyboardButton("🔙 В меню", callback_data="back_to_start")
    ])

    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        if hasattr(update, 'message') and update.message:
            await update.message.reply_text(
                f"🌍 Все города ({len(cities_list)} доступно):\nВыберите город:",
                reply_markup=reply_markup
            )
        elif hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.message.edit_text(
                f"🌍 Все города ({len(cities_list)} доступно):\nВыберите город:",
                reply_markup=reply_markup
            )
    except Exception as e:
        logger.error(f"Ошибка при показе городов: {e}")


async def all_cities(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показывает время во всех городах по континентам"""
    message = "🕐 Текущее время в разных городах:\n\n"

    for continent_id, config in CONTINENTS_CONFIG.items():
        message += f"━━━ {config['name']} ━━━\n"
        for region, cities in config['regions'].items():
            message += f"  📌 {region}:\n"
            for city_name, timezone in cities.items():
                time_str = get_city_time(city_name, timezone)
                message += f"    • {city_name}: {time_str}\n"
        message += "\n"

    if len(message) > 4000:
        short_message = (
            f"⚠️ Слишком много городов!\n\n"
            "Используйте /continents для выбора конкретного континента\n"
            "или /search для поиска города.\n\n"
            f"Всего доступно городов: {len(CITIES)}"
        )
        try:
            if hasattr(update, 'message') and update.message:
                await update.message.reply_text(short_message)
            elif hasattr(update, 'callback_query') and update.callback_query:
                await update.callback_query.message.edit_text(short_message)
        except Exception as e:
            logger.error(f"Ошибка при показе всех городов: {e}")
        return

    try:
        if hasattr(update, 'message') and update.message:
            await update.message.reply_text(message)
        elif hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.message.edit_text(message)
    except Exception as e:
        logger.error(f"Ошибка при показе всех городов: {e}")


async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Поиск города"""
    if not context.args:
        await send_message(update, context,
                           "ℹ️ Использование: /search [название города]\n"
                           "Пример: /search Лондон\n"
                           "Пример: /search Нью-Йорк"
                           )
        return

    search_query = ' '.join(context.args).lower()
    found_cities = {}

    for city_name, timezone in CITIES.items():
        if search_query in city_name.lower():
            found_cities[city_name] = timezone

    if not found_cities:
        await send_message(update, context,
                           f"❌ Город '{' '.join(context.args)}' не найден.\n\n"
                           "💡 Подсказка:\n"
                           "- Вводите название на русском языке\n"
                           "- Попробуйте сократить запрос\n"
                           "- Используйте /continents для просмотра всех городов"
                           )
        return

    if len(found_cities) > 10:
        message = f"🔍 Найдено {len(found_cities)} городов:\n\n"
        for i, (city_name, timezone) in enumerate(list(found_cities.items())[:10], 1):
            time_str = get_city_time(city_name, timezone)
            message += f"{i}. {city_name}: {time_str}\n"
        message += f"\n... и еще {len(found_cities) - 10} городов"
        await send_message(update, context, message)
    else:
        message = "🔍 Найденные города:\n\n"
        for city_name, timezone in found_cities.items():
            time_str = get_city_time(city_name, timezone)
            date_str = datetime.now(pytz.timezone(timezone)).strftime("%d.%m.%Y")
            message += f"📍 {city_name}\n"
            message += f"   📅 {date_str}\n"
            message += f"   🕐 {time_str}\n"
            message += f"   🏷️ {timezone}\n\n"
        await send_message(update, context, message)


async def send_message(update, context, text):
    """Универсальная функция отправки сообщения"""
    try:
        if hasattr(update, 'message') and update.message:
            await update.message.reply_text(text)
        elif hasattr(update, 'callback_query') and update.callback_query:
            await update.callback_query.message.edit_text(text)
        else:
            if hasattr(update, 'effective_chat') and update.effective_chat:
                await context.bot.send_message(chat_id=update.effective_chat.id, text=text)
    except Exception as e:
        logger.error(f"Ошибка при отправке сообщения: {e}")


def find_city_location(city_name):
    """Находит континент и регион для города"""
    for continent_id, config in CONTINENTS_CONFIG.items():
        for region, cities in config['regions'].items():
            if city_name in cities:
                return continent_id, config['name'], region
    return None, None, None


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обрабатывает нажатия на кнопки"""
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "back_to_start":
        await start(update, context)
        return

    if data == "show_continents":
        await continents_command(update, context)
        return

    if data == "back_to_continents":
        await continents_command(update, context)
        return

    if data.startswith("continent_"):
        continent_id = data.replace("continent_", "")
        config = CONTINENTS_CONFIG.get(continent_id)

        if not config:
            await query.edit_message_text("❌ Континент не найден")
            return

        keyboard = []
        for region in config['regions'].keys():
            region_key = region.replace(' ', '_').replace('(', '').replace(')', '')
            keyboard.append([InlineKeyboardButton(f"📌 {region}", callback_data=f"region_{continent_id}_{region_key}")])

        keyboard.append([InlineKeyboardButton("🔙 Назад к континентам", callback_data="show_continents")])
        keyboard.append([InlineKeyboardButton("🔙 В меню", callback_data="back_to_start")])

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            f"🌍 {config['name']}\nВыберите регион:",
            reply_markup=reply_markup
        )
        return

    if data.startswith("region_"):
        parts = data.split("_", 2)
        if len(parts) < 3:
            await query.edit_message_text("❌ Ошибка в данных")
            return

        continent_id = parts[1]
        region_key = parts[2]

        config = CONTINENTS_CONFIG.get(continent_id)
        if not config:
            await query.edit_message_text("❌ Континент не найден")
            return

        original_region = None
        for region in config['regions'].keys():
            if region.replace(' ', '_').replace('(', '').replace(')', '') == region_key:
                original_region = region
                break

        if not original_region:
            await query.edit_message_text("❌ Регион не найден")
            return

        cities = config['regions'][original_region]

        keyboard = []
        for city_name in cities.keys():
            keyboard.append([InlineKeyboardButton(f"📍 {city_name}", callback_data=f"city_{city_name}")])

        keyboard.append([InlineKeyboardButton("🔙 Назад к регионам", callback_data=f"continent_{continent_id}")])
        keyboard.append([InlineKeyboardButton("🔙 В меню", callback_data="back_to_start")])

        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(
            f"📍 {original_region}\nВыберите город:",
            reply_markup=reply_markup
        )
        return

    if data.startswith("city_"):
        city_name = data.replace("city_", "")
        timezone = CITIES.get(city_name)

        if timezone:
            time_str = get_city_time(city_name, timezone)
            date_str = datetime.now(pytz.timezone(timezone)).strftime("%d.%m.%Y")

            continent_id, continent_name, region = find_city_location(city_name)

            if not continent_id:
                continent_name = "Неизвестно"
                region = "Неизвестно"

            region_key = region.replace(' ', '_').replace('(', '').replace(')', '')

            keyboard = [
                [InlineKeyboardButton("🗺️ Показать на карте", callback_data=f"map_{city_name}")],
                [InlineKeyboardButton("🔙 Назад к городам", callback_data=f"region_{continent_id}_{region_key}")],
                [InlineKeyboardButton("🔙 В меню", callback_data="back_to_start")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)

            await query.edit_message_text(
                f"📍 {city_name}\n"
                f"🌍 {continent_name}\n"
                f"📌 {region}\n"
                f"📅 {date_str}\n"
                f"🕐 {time_str}\n\n"
                f"🏷️ Часовой пояс: {timezone}",
                reply_markup=reply_markup
            )
        return

    if data.startswith("map_"):
        city_name = data.replace("map_", "")
        await query.edit_message_text(
            f"🗺️ Карта для {city_name}\n\n"
            "📍 Вы можете найти этот город на карте:\n"
            f"https://www.google.com/maps/search/{city_name.replace(' ', '+')}/\n\n"
            "Или используйте /search для других городов",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 Назад к городу", callback_data=f"city_{city_name}")],
                [InlineKeyboardButton("🔙 В меню", callback_data="back_to_start")]
            ])
        )
        return


async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обрабатывает неизвестные команды"""
    await send_message(update, context,
                       "❌ Неизвестная команда.\n"
                       "Используйте /help для просмотра всех доступных команд."
                       )


def main() -> None:
    """Запускает бота"""
    # ВСТАВЬТЕ СВОЙ ТОКЕН ЗДЕСЬ
    TOKEN = "8839178795:AAHHb42rPeXaPwXXaBGBGKOojsJRFxS9d10"

    application = Application.builder().token(TOKEN).build()

    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("time", time_command))
    application.add_handler(CommandHandler("all", all_cities))
    application.add_handler(CommandHandler("continents", continents_command))
    application.add_handler(CommandHandler("search", search_command))

    # Обработчик для кнопок
    application.add_handler(CallbackQueryHandler(button_callback))

    # Обработчик неизвестных команд
    application.add_handler(CommandHandler("unknown", unknown))

    # Запускаем бота
    print("🚀 Бот запущен...")
    print(f"📊 Статистика:")
    print(f"   - Континентов: {len(CONTINENTS_CONFIG)}")
    print(f"   - Регионов: {sum(len(config['regions']) for config in CONTINENTS_CONFIG.values())}")
    print(f"   - Городов: {len(CITIES)}")
    print("\n✅ Бот готов к работе!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()