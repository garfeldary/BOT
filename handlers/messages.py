from aiogram import Dispatcher, types

import buttons
import asyncio
from create_bot import bot
from sql_bd import *


async def echo_send(message: types.Message):
    llist = [message.from_user.id]
    info = cursor.execute('SELECT * FROM Клиент WHERE id=?', llist)
    if info.fetchone() is None:
        await bot.send_message(message.from_user.id, 'Пожалуйста, зарегистрируйтесь для продолжения работы',
                               reply_markup=buttons.inlreg)
    else:
        message_text = message.text
        await message.delete()
        msg = await bot.send_message(message.from_user.id, f'Команда {message_text} не существует, или введена неверно')
        await asyncio.sleep(5)
        await msg.delete()


def register_handlers_messages(dp: Dispatcher):
    dp.register_message_handler(echo_send)
