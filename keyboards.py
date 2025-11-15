import utils
import aiogram


def make_choose_device_keyboard(user_id):
    keyboard = []
    devices = utils.get_user_devices(user_id)
    if not devices:
        return False
    for device in devices:
        keyboard.append([
            aiogram.types.InlineKeyboardButton(
                text=device[0] + ' ' + ('🟢' if device[1] else '🔴'),
                callback_data=f'{device[2]}'
            )
        ]
        )
    return aiogram.types.InlineKeyboardMarkup(
        inline_keyboard=keyboard
    )


def make_manage_device_keyboard(device_id, is_work):
    keyboard = [
        [
            aiogram.types.InlineKeyboardButton(
                text='Удалить 🗑',
                callback_data=f'del;;;{device_id}'
            )
        ],
        [
            aiogram.types.InlineKeyboardButton(
                text='Ключ для подключения 🔐',
                callback_data=f'file;;;{device_id}'
            )   
        ],
        []
    ]
    if is_work:
        keyboard[-1].append(
            aiogram.types.InlineKeyboardButton(
                text='Отключить 🔴',
                callback_data=f'off;;;{device_id}'
            )
        )
    else:
        keyboard[-1].append(
            aiogram.types.InlineKeyboardButton(
                text='Включить 🟢',
                callback_data=f'on;;;{device_id}'
            )
        )
    return aiogram.types.InlineKeyboardMarkup(
        inline_keyboard=keyboard
    )
