from aiogram import executor
from create_bot import dp

from handlers import client, admin, other, messages

other.register_handlers_other(dp)
client.register_handlers_client(dp)
admin.register_handlers_admin(dp)
admin.register_handlers_admin(dp)
messages.register_handlers_messages(dp)


if __name__ == '__main__':
    executor.start_polling(dp, skip_updates=True)
