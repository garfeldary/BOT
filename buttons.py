from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types.web_app_info import WebAppInfo

from sql_bd import *

web_app_url = "https://2f7d9ded8d60.ngrok-free.app"

# Инлайн кнопка регистрации
inlreg = InlineKeyboardMarkup().add(InlineKeyboardButton(text="Регистрация", callback_data="registration"))

# Инлайн кнопка меню
inlfunctions = [InlineKeyboardButton(text="Баланс", callback_data="balance"),
                InlineKeyboardButton(text="Компьютеры", callback_data="computer_categories"),
                InlineKeyboardButton(text="Игры", callback_data="all_games"),
                InlineKeyboardButton(text="Выбрать время", web_app=WebAppInfo(url=web_app_url)),
                InlineKeyboardButton(text="История посещений", callback_data="all_sessions")]
greet_inlfunctions = InlineKeyboardMarkup(row_width=1).add(*inlfunctions)

# Инлайн кнопка меню для администратора
inlfunctions_admin = [InlineKeyboardButton(text="Баланс", callback_data="balance"),
                      InlineKeyboardButton(text="Компьютеры", callback_data="computer_categories"),
                      InlineKeyboardButton(text="Игры", callback_data="all_games"),
                      InlineKeyboardButton(text="Выбрать время", web_app=WebAppInfo(url=web_app_url)),
                      InlineKeyboardButton(text="История посещений", callback_data="all_sessions"),
                      InlineKeyboardButton(text="Меню администратора", callback_data="Menu_Admin")]
greet_inlfunctions_admin = InlineKeyboardMarkup(row_width=1).add(*inlfunctions_admin)

# Инлайн кнопки пополнения баланса и выхода в меню
greet_inlbalance = InlineKeyboardMarkup().add(
    InlineKeyboardButton(text="Пополнить баланс", callback_data="top_up")).add(
    InlineKeyboardButton(text="Вернуться в меню", callback_data="Menu"))

# Инлайн кнопки для вывода активных и неактивных сеансов
all_sessionclient = [InlineKeyboardButton(text="Активные", callback_data="active_sessions"),
                     InlineKeyboardButton(text="Неактивные", callback_data="inactive_sessions")]
greet_all_sessionclient = InlineKeyboardMarkup(row_width=1).add(*all_sessionclient)

# Инлайн кнопка для вывода подробной информации про игры из категорий или вернуться в меню
greet_inldetailaboutgame = InlineKeyboardMarkup().add(
    InlineKeyboardButton(text="Подробнее об играх", callback_data="Detail_About_Game")).add(
    InlineKeyboardButton(text="Вернуться в меню", callback_data="Menu"))

# Инлайн кнопка Вернуться в меню
greet_inlbacktomenu = InlineKeyboardMarkup().add(InlineKeyboardButton(text="Вернуться в меню", callback_data="Menu"))

# Инлайн кнопка Вернуться в меню для администраторов
greet_inlbacktomenu_admin = InlineKeyboardMarkup().add(InlineKeyboardButton(text="Меню администратора",
                                                                            callback_data="Menu_Admin"))

# Инлайн кнопки основных функций администратора
inladmin = [InlineKeyboardButton(text="Операции с компьютерами и категориями", callback_data="Admin_ComputerCategory"),
            InlineKeyboardButton(text="Операции с играми", callback_data="Admin_Game"),
            InlineKeyboardButton(text="Выход в меню", callback_data="Menu")]
greet_inladmin = InlineKeyboardMarkup(row_width=1).add(*inladmin)

# Инлайн кнопки развернуто про операции с компьютерами и категориями
inladmincomputer = [InlineKeyboardButton(text="Добавление категории", callback_data="Admin_Category"),
                    InlineKeyboardButton(text="Изменение цены категории", callback_data="Admin_Price"),
                    InlineKeyboardButton(text="Удаление категории", callback_data="Admin_DeleteCategory"),
                    InlineKeyboardButton(text="Добавление компьютера", callback_data="Admin_Computer"),
                    InlineKeyboardButton(text="Просмотр  компьютеров", callback_data="Admin_ViewComputer"),
                    InlineKeyboardButton(text="<< Назад", callback_data="Menu_Admin")]
greet_inladmincomputer = InlineKeyboardMarkup(row_width=1).add(*inladmincomputer)

# Инлайн кнопки развернуто про операции с играми
inladmingame = [InlineKeyboardButton(text="Добавление игры", callback_data="Admin_NewGame"),
                InlineKeyboardButton(text="Добавление в категорию", callback_data="Admin_CategoryGame"),
                InlineKeyboardButton(text="Изменение игры", callback_data="Admin_ChangeGame"),
                InlineKeyboardButton(text="Удаление игры", callback_data="Admin_DeleteGame"),
                InlineKeyboardButton(text="<< Назад", callback_data="Menu_Admin")]
greet_inladmingame = InlineKeyboardMarkup(row_width=1).add(*inladmingame)

# Инлайн кнопки изменение игры. Выбор, что изменять
inladminchangegame = [InlineKeyboardButton(text="Жанр", callback_data="Admin_Game_Genre"),
                      InlineKeyboardButton(text="Разработчика", callback_data="Admin_Game_Developer"),
                      InlineKeyboardButton(text="Дату выхода", callback_data="Admin_Game_Date")]
greet_inladminchangegame = InlineKeyboardMarkup(row_width=3).add(*inladminchangegame)


# Инлайн кнопки для вывода из бд категорий компьютеров
def AddingACategory():
    cursor.execute("SELECT Категория FROM КатегорияКомпьютера WHERE Статус = 'Активная'")
    results = cursor.fetchall()
    inlcategories = []
    for row in results:
        inlcategories.append(InlineKeyboardButton(text=str(row[0]), callback_data=f'Category_{row[0]}'))
    greet_inlcategories = InlineKeyboardMarkup(row_width=3).add(*inlcategories)
    return greet_inlcategories


# Инлайн кнопка оставить поле не заполненным (NULL)
greet_inladminempty = InlineKeyboardMarkup().add(InlineKeyboardButton(text="Не заполнять", callback_data="Admin_Empty"))
