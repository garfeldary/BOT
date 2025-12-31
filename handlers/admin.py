from aiogram import Dispatcher, types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Text
from aiogram.dispatcher.filters.state import State, StatesGroup

import buttons
import asyncio
from sql_bd import *


# ==========================================================================
# Стать админом
async def admin_becomeadmin(message: types.Message):
    with open("admins.txt") as file:
        content = file.read()
    if str(message.from_user.id) in content:
        await message.delete()
        msg = await message.answer('Вы уже являетесь администратором')
        await asyncio.sleep(5)
        await msg.delete()
    else:
        with open("admins.txt", 'a') as file:
            file.write(str(message.from_user.id))
            file.write(" ")
        await message.delete()
        msg = await message.answer('Теперь вы администратор')
        await asyncio.sleep(5)
        await msg.delete()


# ==========================================================================
# Операции с компьютерами и категориями
async def computeroperations_start_inline(call: types.CallbackQuery):
    await call.message.edit_text('Операции с компьютерами и категориями:', reply_markup=buttons.greet_inladmincomputer)


# ==========================================================================
# Изменение цены категории компьютеров
class ChangePrice(StatesGroup):
    category = State()
    price = State()


# Инлайн-кнопка(колбэк-кнопка)
async def changeprice_start_inline(call: types.CallbackQuery, state: FSMContext):
    await ChangePrice.category.set()
    msg = await call.message.edit_text('Выберите категорию компьютера:', reply_markup=buttons.AddingACategory())
    async with state.proxy() as data:
        data['msg'] = msg  # Для сохранения предыдущего сообщения бота для изменения


async def changeprice_category(call: types.CallbackQuery, state: FSMContext):
    try:
        cursor.execute("SELECT Категория FROM КатегорияКомпьютера WHERE Статус = 'Активная'")
        results = cursor.fetchall()

        action = call.data.split("_")[1]
        for row in results:
            if action == str(row[0]):
                async with state.proxy() as data:
                    data['category'] = str(row[0])

        await ChangePrice.next()
        await call.message.edit_text('Название: ' + data['category'] + '\nВведите новую цену:')
    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)
        await state.finish()


async def changeprice_price(message: types.Message, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['price'] = message.text

        cursor.execute("EXEC Изменение_стоимости_тарифа ?, ?", [data['category'], data['price']])
        connection.commit()

        await state.finish()

        await message.delete()
        await data['msg'].edit_text('Цена успешно изменена' + '\n\nНазвание: ' + data['category'] + '\nЦена: ' +
                                    data['price'] + '&#8381;', parse_mode="HTML",
                                    reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await message.delete()
        await data['msg'].edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)
        await state.finish()


# ==========================================================================
# Добавление новой категории компьютеров
class AddCategory(StatesGroup):
    category = State()
    price = State()


# Инлайн-кнопка(колбэк-кнопка)
async def addcategory_start_inline(call: types.CallbackQuery, state: FSMContext):
    await AddCategory.category.set()
    msg = await call.message.edit_text('Введите название категории компьютеров:')
    async with state.proxy() as data:
        data['msg'] = msg  # Для сохранения предыдущего сообщения бота для изменения


async def addcategory_category(message: types.Message, state: FSMContext):
    if '_' in message.text:
        await message.delete()
        async with state.proxy() as data:
            await data['msg'].edit_text('В категории не должно быть символа "_"',
                                        reply_markup=buttons.greet_inlbacktomenu_admin)
        await state.finish()
    else:
        async with state.proxy() as data:
            data['category'] = message.text
        info = cursor.execute('SELECT * FROM КатегорияКомпьютера WHERE Категория=?', [data['category']])
        info1 = info.fetchone()
        if info1 is None:
            await AddCategory.next()
            await message.delete()
            await data['msg'].edit_text('Название: ' + data['category'] + '\nВведите стоимость часа игры:')
        elif info1[3] == 'Неактивная':
            cursor.execute("EXEC Изменение_статуса_категории_на_активный ?", [data['category']])
            connection.commit()
            await message.delete()
            await data['msg'].edit_text('Такая категория ранее была удалена. Она восстановлена',
                                        reply_markup=buttons.greet_inlbacktomenu_admin)
            await state.finish()
        else:
            await message.delete()
            await data['msg'].edit_text('Такая категория есть', reply_markup=buttons.greet_inlbacktomenu_admin)
            await state.finish()


async def addcategory_price(message: types.Message, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['price'] = message.text

        cursor.execute("INSERT INTO [КатегорияКомпьютера] (Категория, ЦенаЗаЧасИгры) VALUES (?, ?)",
                       [data['category'], data['price']])
        connection.commit()

        await state.finish()

        await message.delete()
        await data['msg'].edit_text('Категория добавлена' + '\n\nНазвание: ' + data['category'] + '\nЦена: ' +
                                    data['price'] + '&#8381;', parse_mode="HTML",
                                    reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await message.delete()
        await data['msg'].edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)
        await state.finish()


# ==========================================================================
# Удаление категории
class DeleteCategory(StatesGroup):
    category = State()


async def deletecategory_start_inline(call: types.CallbackQuery):
    await DeleteCategory.category.set()
    await call.message.edit_text('Выберите категорию компьютера', reply_markup=buttons.AddingACategory())


async def deletecategory_category(call: types.CallbackQuery, state: FSMContext):
    try:
        cursor.execute("SELECT Категория FROM КатегорияКомпьютера WHERE Статус = 'Активная'")
        results = cursor.fetchall()

        action = call.data.split("_")[1]
        for row in results:
            if action == str(row[0]):
                async with state.proxy() as data:
                    data['category'] = str(row[0])

        cursor.execute("EXEC Изменение_статуса_категории ?", tuple(data.values()))
        connection.commit()

        await state.finish()
        await call.message.edit_text('Категория ' + data['category'] + ' удалена',
                                     reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await state.finish()
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


# ==========================================================================
# Добавление компьютера по введенной категории
class AddComputer(StatesGroup):
    category = State()


async def addcomputer_start_inline(call: types.CallbackQuery):
    await AddComputer.category.set()
    await call.message.edit_text('Выберите категорию компьютера', reply_markup=buttons.AddingACategory())


async def addcomputer_computer(call: types.CallbackQuery, state: FSMContext):
    try:
        cursor.execute("SELECT Категория FROM КатегорияКомпьютера WHERE Статус = 'Активная'")
        results = cursor.fetchall()

        action = call.data.split("_")[1]
        for row in results:
            if action == str(row[0]):
                async with state.proxy() as data:
                    data['category'] = str(row[0])

        cursor.execute("EXEC Добавление_компьютера ?", tuple(data.values()))
        connection.commit()

        await state.finish()
        await call.message.edit_text('Компьютер добавлен', reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await state.finish()
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


# ==========================================================================
# Вывод всех компьютеров
async def viewcomputer_start_inline(call: types.CallbackQuery):
    try:
        cursor.execute("SELECT * FROM КатегорияКомпьютера WHERE Статус = 'Активная'")
        results = cursor.fetchall()
        txt = ''
        for i in results:
            txt += 'Категория: ' + str(i[1]) + "\n" + 'Инвентарные номера компьютеров:\n'
            llist = [str(i[1])]
            cursor.execute("SELECT * FROM ВсеКомпьютеры WHERE Статус='Активная' and Категория=?", llist)
            results1 = cursor.fetchall()
            for j in results1:
                txt += str(j[0]) + ', '
            txt = txt[:-2]
            txt += '\n\n'
        await call.message.edit_text(txt, reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


# ==========================================================================
# Операции с играми
async def gameoperations_start_inline(call: types.CallbackQuery):
    await call.message.edit_text('Операции с играми:', reply_markup=buttons.greet_inladmingame)


# ==========================================================================
# Добавление игры
class AddGame(StatesGroup):
    name = State()
    genre = State()
    developer = State()
    date = State()


# Инлайн-кнопка(колбэк-кнопка)
async def addgame_start_inline(call: types.CallbackQuery, state: FSMContext):
    await AddGame.name.set()
    msg = await call.message.edit_text('Введите название игры:')
    async with state.proxy() as data:
        data['msg'] = msg  # Для сохранения предыдущего сообщения бота для изменения


async def addgame_name(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['name'] = message.text
    await AddGame.next()
    await message.delete()
    await data['msg'].edit_text(
        'Название: ' + data['name'] + '\n\nВведите жанр игры:', reply_markup=buttons.greet_inladminempty)


# Инлайн кнопка оставить поле жанра пустым
async def addgame_emptygenre(call: types.CallbackQuery, state: FSMContext):
    async with state.proxy() as data:
        data['genre'] = None
    await AddGame.next()
    await call.message.edit_text(
        'Название: ' + str(data['name']) + '\nЖанр: ' + str(data['genre']) + '\n\nВведите разрабочика игры:',
        reply_markup=buttons.greet_inladminempty)


async def addgame_genre(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['genre'] = message.text
    await AddGame.next()
    await message.delete()
    await data['msg'].edit_text(
        'Название: ' + str(data['name']) + '\nЖанр: ' + str(data['genre']) + '\n\nВведите разрабочика игры:',
        reply_markup=buttons.greet_inladminempty)


# Инлайн кнопка оставить поле разработчика пустым
async def addgame_emptydeveloper(call: types.CallbackQuery, state: FSMContext):
    async with state.proxy() as data:
        data['developer'] = None
    await AddGame.next()
    await call.message.edit_text(
        'Название: ' + str(data['name']) + '\nЖанр: ' + str(data['genre']) + '\nРазработчик: ' + str(data['developer'])
        + '\n\nВведите дату выхода игры\nВ формате день-месяц-год:',
        reply_markup=buttons.greet_inladminempty)


async def addgame_developer(message: types.Message, state: FSMContext):
    async with state.proxy() as data:
        data['developer'] = message.text
    await AddGame.next()
    await message.delete()
    await data['msg'].edit_text(
        'Название: ' + str(data['name']) + '\nЖанр: ' + str(data['genre']) + '\nРазработчик: ' + str(data['developer'])
        + '\n\nВведите дату выхода игры\nВ формате день-месяц-год:',
        reply_markup=buttons.greet_inladminempty)


# Инлайн кнопка оставить поле даты выхода игры пустым
async def addgame_emptydate(call: types.CallbackQuery, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['date'] = None
        cursor.execute("INSERT INTO [Игра] VALUES (?, ?, ?, ?)",
                       [data['name'], data['genre'], data['developer'], data['date']])
        connection.commit()

        await state.finish()
        await call.message.edit_text(
            'Игра добавлена' + '\n\nНазвание: ' + str(data['name']) + '\nЖанр: ' + str(data['genre']) +
            '\nРазработчик: ' + str(data['developer']) + '\nДата выхода игры: ' + str(data['date']),
            reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await state.finish()
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


async def addgame_date(message: types.Message, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['date'] = message.text
        cursor.execute("INSERT INTO [Игра] VALUES (?, ?, ?, ?)",
                       [data['name'], data['genre'], data['developer'], data['date']])
        connection.commit()

        await state.finish()
        await message.delete()
        await data['msg'].edit_text(
            'Игра добавлена' + '\n\nНазвание: ' + str(data['name']) + '\nЖанр: ' + str(data['genre']) +
            '\nРазработчик: ' + str(data['developer']) + '\nДата выхода игры: ' + str(data['date']),
            reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await state.finish()
        await message.delete()
        await data['msg'].edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


# ==========================================================================
# Добавление категории игре
class AddCategoryGame(StatesGroup):
    category = State()
    name = State()


# Инлайн-кнопка(колбэк-кнопка)
async def addcategorygame_start_inline(call: types.CallbackQuery, state: FSMContext):
    await AddCategoryGame.category.set()
    msg = await call.message.edit_text('Выберите категорию компьютера:',
                                       reply_markup=buttons.AddingACategory())
    async with state.proxy() as data:
        data['msg'] = msg  # Для сохранения предыдущего сообщения бота для изменения


async def addcategorygame_category(call: types.CallbackQuery, state: FSMContext):
    try:
        cursor.execute("SELECT Категория FROM КатегорияКомпьютера")
        results = cursor.fetchall()

        action = call.data.split("_")[1]
        for row in results:
            if action == str(row[0]):
                async with state.proxy() as data:
                    data['category'] = str(row[0])

        await AddCategoryGame.next()
        await call.message.edit_text('Категория: ' + data['category'] + '\nВведите название игры:')
    except:
        await state.finish()
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


async def addcategorygame_name(message: types.Message, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['name'] = message.text

        cursor.execute("EXEC Добавление_категории_игре ?, ?", [data['category'], data['name']])
        connection.commit()

        await state.finish()
        await message.delete()
        await data['msg'].edit_text('Категория игре добавлена' + '\n\nКатегория: ' + data['category'] + '\nИгра: ' +
                                    data['name'], reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await state.finish()
        await message.delete()
        await data['msg'].edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


# ==========================================================================
# Изменение игры
class ChangeGame(StatesGroup):
    name = State()
    cell = State()
    cellchange = State()


# Инлайн-кнопка(колбэк-кнопка)
async def changegame_start_inline(call: types.CallbackQuery, state: FSMContext):
    await ChangeGame.name.set()
    msg = await call.message.edit_text('Введите название игры:')
    async with state.proxy() as data:
        data['msg'] = msg  # Для сохранения предыдущего сообщения бота для изменения


async def changegame_ganre(message: types.Message, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['name'] = message.text

        cursor.execute("SELECT * FROM ВсеИгры WHERE НазваниеИгры=?", [data['name']])
        results = cursor.fetchall()

        if not results:
            await state.finish()
            await message.delete()
            await data['msg'].edit_text("Такой игры нет", reply_markup=buttons.greet_inlbacktomenu_admin)
        else:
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

            await ChangeGame.next()
            await message.delete()
            await data['msg'].edit_text(txt + '\nЧто вы хотите изменить:',
                                        reply_markup=buttons.greet_inladminchangegame)
    except:
        await state.finish()
        await message.delete()
        await data['msg'].edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


async def changegame_cell(call: types.CallbackQuery, state: FSMContext):
    try:
        action = call.data
        if action == 'Admin_Game_Genre':
            async with state.proxy() as data:
                data['cell'] = 'Жанр'
            await call.message.edit_text('Введите жанр игры:')
        elif action == 'Admin_Game_Developer':
            async with state.proxy() as data:
                data['cell'] = 'Разработчик'
            await call.message.edit_text('Введите разработчика игры:')
        elif action == 'Admin_Game_Date':
            async with state.proxy() as data:
                data['cell'] = 'Дата выхода'
            await call.message.edit_text('Введите дату выхода игры:')

        await ChangeGame.next()
    except:
        await state.finish()
        await call.message.edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


async def changegame_cellchange(message: types.Message, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['cellchange'] = message.text

        cursor.execute("EXEC Изменение_игры ?, ?, ?", [data['name'], data['cell'], data['cellchange']])
        connection.commit()

        await state.finish()
        await message.delete()
        await data['msg'].edit_text('Игра изменена', reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await state.finish()
        await message.delete()
        await data['msg'].edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


# ==========================================================================
# Удаление игры
class DeleteGame(StatesGroup):
    name = State()


# Инлайн-кнопка(колбэк-кнопка)
async def deletegame_start_inline(call: types.CallbackQuery, state: FSMContext):
    await DeleteGame.name.set()
    msg = await call.message.edit_text('Введите название игры:')
    async with state.proxy() as data:
        data['msg'] = msg  # Для сохранения предыдущего сообщения бота для изменения


async def deletegame_name(message: types.Message, state: FSMContext):
    try:
        async with state.proxy() as data:
            data['name'] = message.text

        info = cursor.execute('SELECT * FROM Игра WHERE НазваниеИгры=?', [data['name']])
        if info.fetchone() is None:
            await state.finish()
            await message.delete()
            await data['msg'].edit_text('Такой игры нет', reply_markup=buttons.greet_inlbacktomenu_admin)
        else:
            cursor.execute("EXEC Удаление_игр ?", [data['name']])
            connection.commit()
            await state.finish()
            await message.delete()
            await data['msg'].edit_text('Игра ' + data['name'] + ' удалена',
                                        reply_markup=buttons.greet_inlbacktomenu_admin)
    except:
        await state.finish()
        await message.delete()
        await data['msg'].edit_text("Ой! Что-то пошло не так", reply_markup=buttons.greet_inlbacktomenu_admin)


def register_handlers_admin(dp: Dispatcher):
    dp.register_message_handler(admin_becomeadmin, Text(equals="Стать админом"), state=None)
    dp.register_callback_query_handler(computeroperations_start_inline, text="Admin_ComputerCategory")
    dp.register_callback_query_handler(changeprice_start_inline, text="Admin_Price")
    dp.register_callback_query_handler(changeprice_category, Text(startswith="Category_"), state=ChangePrice.category)
    dp.register_message_handler(changeprice_price, state=ChangePrice.price)
    dp.register_callback_query_handler(addcategory_start_inline, text="Admin_Category")
    dp.register_message_handler(addcategory_category, content_types=['text'], state=AddCategory.category)
    dp.register_message_handler(addcategory_price, state=AddCategory.price)
    dp.register_callback_query_handler(deletecategory_start_inline, text="Admin_DeleteCategory", state=None)
    dp.register_callback_query_handler(deletecategory_category, Text(startswith="Category_"),
                                       state=DeleteCategory.category)
    dp.register_callback_query_handler(addcomputer_start_inline, text="Admin_Computer", state=None)
    dp.register_callback_query_handler(addcomputer_computer, Text(startswith="Category_"), state=AddComputer.category)
    dp.register_callback_query_handler(viewcomputer_start_inline, text="Admin_ViewComputer")
    dp.register_callback_query_handler(gameoperations_start_inline, text="Admin_Game")
    dp.register_callback_query_handler(addgame_start_inline, text="Admin_NewGame")
    dp.register_message_handler(addgame_name, state=AddGame.name)
    dp.register_callback_query_handler(addgame_emptygenre, text="Admin_Empty", state=AddGame.genre)
    dp.register_message_handler(addgame_genre, state=AddGame.genre)
    dp.register_callback_query_handler(addgame_emptydeveloper, text="Admin_Empty", state=AddGame.developer)
    dp.register_message_handler(addgame_developer, state=AddGame.developer)
    dp.register_callback_query_handler(addgame_emptydate, text="Admin_Empty", state=AddGame.date)
    dp.register_message_handler(addgame_date, state=AddGame.date)
    dp.register_callback_query_handler(addcategorygame_start_inline, text="Admin_CategoryGame")
    dp.register_callback_query_handler(addcategorygame_category, Text(startswith="Category_"),
                                       state=AddCategoryGame.category)
    dp.register_message_handler(addcategorygame_name, state=AddCategoryGame.name)
    dp.register_callback_query_handler(changegame_start_inline, text="Admin_ChangeGame")
    dp.register_message_handler(changegame_ganre, content_types=['text'], state=ChangeGame.name)
    dp.register_callback_query_handler(changegame_cell, Text(startswith="Admin_Game_"), state=ChangeGame.cell)
    dp.register_message_handler(changegame_cellchange, state=ChangeGame.cellchange)
    dp.register_callback_query_handler(deletegame_start_inline, text="Admin_DeleteGame")
    dp.register_message_handler(deletegame_name, content_types=['text'], state=DeleteGame.name)
