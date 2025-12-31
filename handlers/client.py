from aiogram import Dispatcher, types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup

import buttons
from create_bot import bot
from sql_bd import *


# ===========================================================
# Регистрация клиента
# Инлайн-кнопка(колбэк-кнопка)
async def clients_start_inline(call: types.CallbackQuery):
    llist = [str(call.from_user.id)]
    info = cursor.execute('SELECT * FROM Клиент WHERE id=?', llist)
    with open("admins.txt") as file:
        content = file.read()
    if info.fetchone() is None:
        llist = [call.from_user.id, 0]
        cursor.execute("INSERT INTO [Клиент] VALUES (?, ?)", llist)
        connection.commit()

        await call.message.edit_text('Регистрация прошла успешно')

        if str(call.from_user.id) in content:
            await bot.send_message(call.from_user.id, 'Вот ваши возможности:',
                                   reply_markup=buttons.greet_inlfunctions_admin)
        else:
            await bot.send_message(call.from_user.id, 'Вот ваши возможности:', reply_markup=buttons.greet_inlfunctions)
    else:
        await call.message.edit_text("Вы уже зарегистрированы")
        if str(call.from_user.id) in content:
            await bot.send_message(call.from_user.id, 'Вот ваши возможности:',
                                   reply_markup=buttons.greet_inlfunctions_admin)
        else:
            await bot.send_message(call.from_user.id, 'Вот ваши возможности:', reply_markup=buttons.greet_inlfunctions)


# ===========================================================
# Пополнение кошелька
class Walet(StatesGroup):
    id = State()
    sum = State()


# Инлайн-кнопка(колбэк-кнопка)
async def walet_start_inline(call: types.CallbackQuery, state: FSMContext):
    await Walet.id.set()

    llist = [call.from_user.id]
    cursor.execute("SELECT БалансКошелька FROM Клиент WHERE id=?", llist)
    results = cursor.fetchall()
    balance = str(results[0][0])

    msg = await call.message.edit_text(f'Ваш баланс: {balance}&#8381;\nВведите сумму пополнения:', parse_mode="HTML",
                                       reply_markup=buttons.greet_inlbacktomenu)
    async with state.proxy() as data:
        data['msg'] = msg  # Для сохранения предыдущего сообщения бота для изменения


async def walet_sum(message: types.Message, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['id'] = message.from_user.id
        await Walet.next()

        if int(message.text) > 0:
            async with state.proxy() as data:
                data['sum'] = message.text

            cursor.execute("EXEC Пополнение_в_кошельке ?, ?", [data['id'], data['sum']])
            connection.commit()

            await state.finish()
            await message.delete()
            await data['msg'].edit_text('Успешно пополнено на сумму: ' + str(data['sum']) + '&#8381;',
                                        parse_mode="HTML", reply_markup=buttons.greet_inlbacktomenu)
        else:
            await state.finish()
            await message.delete()
            await data['msg'].edit_text(text='Введите сумму пополнения больше 0',
                                        reply_markup=buttons.greet_inlbacktomenu)
    except:
        await state.finish()
        await message.delete()
        await data['msg'].edit_text(text='Ой! Что-то пошло не так', reply_markup=buttons.greet_inlbacktomenu)


# ===========================================================
# Баланс кошелька
# Инлайн-кнопка(колбэк-кнопка)
async def balance_start_inline(call: types.CallbackQuery):
    try:
        llist = [call.from_user.id]

        cursor.execute("SELECT БалансКошелька FROM Клиент WHERE id=?", llist)
        results = cursor.fetchall()

        balance = str(results[0][0])

        await call.message.edit_text('Ваш баланс: ' + balance + '&#8381;', parse_mode="HTML",
                                     reply_markup=buttons.greet_inlbalance)
    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu)


# ===========================================================
# Вывод всех категорий компьютеров
# Инлайн-кнопка(колбэк-кнопка)
async def category_start_inline(call: types.CallbackQuery):
    try:
        cursor.execute("SELECT Категория, ЦенаЗаЧасИгры FROM КатегорияКомпьютера WHERE Статус='Активная'")
        results = cursor.fetchall()
        txt = ''
        for row in results:
            txt = txt + 'Категория: ' + str(row[0]) + '\nЦена: ' + str(row[1]) + '&#8381;' + '\n\n'
        await call.message.edit_text(txt, parse_mode="HTML", reply_markup=buttons.greet_inlbacktomenu)
    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu)


# ===========================================================
# Покупка сеанса
# В веб-приложении


# ==========================================================================
# Вывод всех купленных сеансов пользователя
# Инлайн-кнопка(колбэк-кнопка)
async def sessionclient_start_inline(call: types.CallbackQuery):
    try:
        llist = [str(call.from_user.id)]
        info = cursor.execute("SELECT с.ИДСеанса FROM Сеанс с INNER JOIN Клиент к ON с.ИДКлиента=к.ИДКлиента WHERE "
                              "к.id=?", llist)
        if info.fetchone() is None:
            await call.message.edit_text("У вас нет купленных сеансов", reply_markup=buttons.greet_inlbacktomenu)
        else:
            await call.message.edit_text("Купленные сеансы:", reply_markup=buttons.greet_all_sessionclient)
    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu)


async def sessionclient_active(call: types.CallbackQuery):
    try:
        llist = [str(call.from_user.id)]
        cursor.execute("EXEC Просмотр_активных_сеансов_пользователя ?", llist)
        results = cursor.fetchall()
        if results:
            txt = ''
            for row in results:
                txt = txt + 'Цена: ' + str(row[0]) + '\n' + 'Номер компьютера: ' + str(
                    row[1]) + '\n' + 'Категория компьютера: ' + str(row[2]) + '\n''Время начала: ' + str(
                    row[3])[:16] + '\n' + 'Время окончания: ' + str(row[4])[:16] + '\n' + 'Время покупки: ' + str(
                    row[5])[:16] + '\n\n\n'

            await call.message.edit_text(txt, reply_markup=buttons.greet_inlbacktomenu)
        else:
            await call.message.edit_text("У вас нет активных сеансов", reply_markup=buttons.greet_inlbacktomenu)
    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu)


async def sessionclient_inactive(call: types.CallbackQuery):
    try:
        llist = [str(call.from_user.id)]
        cursor.execute("EXEC Просмотр_неактивных_сеансов_пользователя ?", llist)
        results = cursor.fetchall()
        if results:
            txt = ''
            for row in results:
                txt = txt + 'Цена: ' + str(row[0]) + '\n' + 'Номер компьютера: ' + str(
                    row[1]) + '\n' + 'Категория компьютера: ' + str(row[2]) + '\n''Время начала: ' + str(
                    row[3])[:16] + '\n' + 'Время окончания: ' + str(row[4])[:16] + '\n' + 'Время покупки: ' + str(
                    row[5])[:16] + '\n\n\n'

            await call.message.edit_text(txt, reply_markup=buttons.greet_inlbacktomenu)
        else:
            await call.message.edit_text("У вас нет неактивных сеансов", reply_markup=buttons.greet_inlbacktomenu)

    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu)


# ==========================================================================
# Вывод всех игр, установленных на компьютерах
# Инлайн-кнопка(колбэк-кнопка)
async def allgames_start_inline(call: types.CallbackQuery):
    try:
        cursor.execute("SELECT * FROM КатегорияКомпьютера WHERE Статус = 'Активная'")
        results = cursor.fetchall()

        txt = ''
        for i in results:
            txt += 'Название категории: ' + str(i[1]) + "\n" + 'Игры:\n'
            llist = [str(i[0])]
            cursor.execute("SELECT НазваниеИгры FROM Игра и INNER JOIN ИграКатегория ик ON и.ИДИгры=ик.ИДИгры WHERE "
                           "ик.ИДКатегории=?", llist)
            results1 = cursor.fetchall()
            for j in results1:
                txt += str(j[0]) + '\n'
            txt += '\n'

        await call.message.edit_text(txt, reply_markup=buttons.greet_inldetailaboutgame)
    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu)


# ==========================================================================
# Более подробный вывод всех игр, установленных на компьютерах
# Инлайн-кнопка(колбэк-кнопка)
async def allgamesdetail_start_inline(call: types.CallbackQuery):
    try:
        cursor.execute("SELECT * FROM ВсеИгры")
        results = cursor.fetchall()

        txt = ''
        for row in results:
            txt = txt + 'Название игры: ' + str(row[0]) + '\n'
            if str(row[1]) != 'NULL' and str(row[1]) != 'None':
                txt += 'Жанр игры: ' + str(row[1]) + '\n'
            else:
                txt += 'Жанр игры не указан' + '\n'
            if str(row[2]) != 'NULL' and str(row[2]) != 'None':
                txt += 'Разработчик игры: ' + str(row[2]) + '\n'
            else:
                txt += 'Разработчик игры не указан' + '\n'
            if str(row[3]) != 'NULL' and str(row[3]) != 'None':
                txt += 'Дата выхода игры: ' + str(row[3]) + '\n'
            else:
                txt += 'Дата выхода игры не указана' + '\n'
            txt += '\n'

        await call.message.edit_text(txt, reply_markup=buttons.greet_inlbacktomenu)
    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu)


# ==========================================================================
# Вывод свободного времени на основе дня и категории
# В веб-приложении


def register_handlers_client(dp: Dispatcher):
    dp.register_callback_query_handler(clients_start_inline, text="registration")
    dp.register_callback_query_handler(walet_start_inline, text="top_up")
    dp.register_message_handler(walet_sum, content_types=['text'], state=Walet.id)
    dp.register_callback_query_handler(balance_start_inline, text="balance")
    dp.register_callback_query_handler(category_start_inline, text="computer_categories")
    dp.register_callback_query_handler(sessionclient_start_inline, text="all_sessions")
    dp.register_callback_query_handler(sessionclient_active, text="active_sessions")
    dp.register_callback_query_handler(sessionclient_inactive, text="inactive_sessions")
    dp.register_callback_query_handler(allgames_start_inline, text="all_games")
    dp.register_callback_query_handler(allgamesdetail_start_inline, text="Detail_About_Game")
