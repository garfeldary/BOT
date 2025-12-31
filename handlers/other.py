from aiogram import Dispatcher, types
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters import Text

import buttons
from create_bot import bot
from sql_bd import *


# Команда /menu
async def command_menu(message: types.Message, state: FSMContext):
    try:
        await state.finish()
        await message.delete()
        if message.text == '/start':
            msg = await bot.send_message(message.chat.id, 'Инструкция:\nБот служит для заказа сеанса в '
                                                          'компьютерном клубе.\nУправление ведется с помощью кнопок, '
                                                          'которые доступны при выходе в меню или по команде /menu.\n\n'
                                                          'Для начала сеанса в компьютерном клубе следует назвать '
                                                          f'ваш id: {message.from_user.id}')
            id_msg = msg.message_id
            await bot.pin_chat_message(chat_id=message.chat.id, message_id=id_msg)
        with open("admins.txt") as file:
            content = file.read()
        llist = [message.from_user.id]
        info = cursor.execute('SELECT * FROM Клиент WHERE id=?', llist)
        if info.fetchone() is None:
            await bot.send_message(message.from_user.id, 'Пожалуйста, зарегистрируйтесь для продолжения работы',
                                   reply_markup=buttons.inlreg)
        else:
            if str(message.from_user.id) in content:
                await bot.send_message(message.from_user.id, 'Ваши возможности:',
                                       reply_markup=buttons.greet_inlfunctions_admin)
            else:
                await bot.send_message(message.from_user.id, 'Ваши возможности:',
                                       reply_markup=buttons.greet_inlfunctions)
    except:
        await message.reply('Ой! Что-то пошло не так')


# Выход из состояний (отмена действий)
async def cancel_handler(message: types.Message, state: FSMContext):
    if await state.get_state() is None:
        llist = [message.from_user.id]
        info = cursor.execute('SELECT * FROM Клиент WHERE id=?', llist)
        if info.fetchone() is None:
            await bot.send_message(message.from_user.id, 'Пожалуйста, зарегистрируйтесь для продолжения работы',
                                   reply_markup=buttons.inlreg)
        else:
            await message.delete()
            await message.answer('Отменять нечего', reply_markup=buttons.greet_inlbacktomenu)
    else:
        await state.finish()
        await message.delete()
        await message.answer('Действие отменено', reply_markup=buttons.greet_inlbacktomenu)


# Выход в меню пользователя и администратора
async def back_to_menu(call: types.CallbackQuery, state: FSMContext):
    if await state.get_state() is None:
        with open("admins.txt") as file:
            content = file.read()
        if str(call.from_user.id) in content:
            await call.message.edit_text('Ваши возможности:', reply_markup=buttons.greet_inlfunctions_admin)
        else:
            await call.message.edit_text('Ваши возможности:', reply_markup=buttons.greet_inlfunctions)
    else:
        await state.finish()
        with open("admins.txt") as file:
            content = file.read()
        if str(call.from_user.id) in content:
            await call.message.edit_text('Ваши возможности:', reply_markup=buttons.greet_inlfunctions_admin)
        else:
            await call.message.edit_text('Ваши возможности:', reply_markup=buttons.greet_inlfunctions)


# Выход в функции администратора
async def back_to_menu_admin(call: types.CallbackQuery, state: FSMContext):
    if await state.get_state() is None:
        await call.message.edit_text('Меню администратора:', reply_markup=buttons.greet_inladmin)
    else:
        await state.finish()
        await call.message.edit_text('Меню администратора:', reply_markup=buttons.greet_inladmin)


def register_handlers_other(dp: Dispatcher):
    dp.register_message_handler(command_menu, commands=['menu', 'start'], state="*")
    dp.register_message_handler(cancel_handler, commands='cancel', state="*")
    dp.register_message_handler(cancel_handler, Text(equals='cancel', ignore_case=True), state="*")
    dp.register_callback_query_handler(back_to_menu, text="Menu", state="*")
    dp.register_callback_query_handler(back_to_menu_admin, text="Menu_Admin", state="*")
