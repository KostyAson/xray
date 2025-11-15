import aiogram
import aiogram.fsm
import aiogram.fsm.context
import keyboards
import utils
import states
import log

router = aiogram.Router()


@router.message(aiogram.F.text=='/add')
async def add_device(message : aiogram.types.Message, state : aiogram.fsm.context.FSMContext):
    log.logger.info(f"Пользователь {utils.get_user_username(message)} отправил комманду add")
    if utils.check_user_sub(message.from_user.id):
        if len(utils.get_user_devices(message.from_user.id)) < 3 or message.from_user.id in (2096978507, 434640426) or (message.from_user.id in (802024759, 792248687, 7390669402, 372036369) and len(utils.get_user_devices(message.from_user.id)) <= 5):
            await state.set_state(states.AddDevice.get_name)
            await message.answer('Отправьте название для нового устройства 🖊')
        else:
            await message.answer('Вы достигли лимита в 3 устройства ❌\n\nДля добавления нового устройства, вы можете удалить одно из созданных - /management 🗑')
    else:
        await message.answer('Сначала оплатите подписку - /pay')


@router.message(states.AddDevice.get_name)
async def get_device_name(message : aiogram.types.Message, state : aiogram.fsm.context.FSMContext):
    log.logger.info(f"Пользователь {utils.get_user_username(message)} добавил новое устройство")
    await state.set_state(None)
    name = message.from_user.username
    if name is None:
        name = str(message.from_user.first_name) + " " + str(message.from_user.last_name)
    key = utils.add_device(message.from_user.id, message.text, name)
    await message.answer(
        f'<code>{key}</code>',
        parse_mode='HTML'
    )
    await message.answer('Ключ для подключения к VPN')


@router.message(aiogram.F.text=='/management')
async def device_management(message : aiogram.types.Message, state : aiogram.fsm.context.FSMContext):
    log.logger.info(f"Пользователь {utils.get_user_username(message)} отправил комманду management")
    if utils.check_user_sub(message.from_user.id):
        keyboard = keyboards.make_choose_device_keyboard(message.from_user.id)
        if not keyboard:
            await message.answer(
                text='У вас нет добавленных устройств\nДобавьте командой - /add'
            )
        else:
            await state.set_state(states.ManageDevice.choose_device)
            await message.answer(
                text='Выберите устройство',
                reply_markup=keyboard
            )
    else:
        await message.answer('Сначала оплатите подписку - /pay')


@router.callback_query(states.ManageDevice.choose_device)
async def choose_device(callback : aiogram.types.CallbackQuery, state : aiogram.fsm.context.FSMContext):
    await callback.message.edit_reply_markup(
        reply_markup=None
    )
    await state.set_state(states.ManageDevice.get_manage_type)
    id = callback.data
    is_work, name = utils.get_device_info(id)
    keyboard = keyboards.make_manage_device_keyboard(id, is_work)
    await callback.answer()
    await callback.message.answer(
        text=name,
        reply_markup=keyboard
    )


@router.callback_query(states.ManageDevice.get_manage_type)
async def manage_device(callback : aiogram.types.CallbackQuery, state : aiogram.fsm.context.FSMContext):
    await callback.message.edit_reply_markup(
        reply_markup=None
    )
    await state.set_state(None)
    data = callback.data.split(';;;')
    manage_type = data[0]
    device_id = data[1]
    if manage_type == 'del':
        log.logger.info(f"Пользователь {utils.get_user_username(callback)} удалил устройство")
        utils.delete_device(device_id)
        await callback.message.answer(
            text='Устройство удалено 🗑'
        )
    elif manage_type == 'off':
        log.logger.info(f"Пользователь {utils.get_user_username(callback)} отключил устройство")
        utils.change_work_device(device_id, 0)
        await callback.message.answer(
            text='Устройство выключено 🔴'
        )
    elif manage_type == 'on':
        log.logger.info(f"Пользователь {utils.get_user_username(callback)} включил устройство")
        utils.change_work_device(device_id, 1)
        await callback.message.answer(
            text='Устройство включено  🟢'
        )
    elif manage_type == 'file':
        log.logger.info(f"Пользователь {utils.get_user_username(callback)} получил данные для подключения устройства")
        key = utils.get_device_config(device_id)
        await callback.message.answer(
            f'<code>{key}</code>',
            parse_mode='HTML'
        )
        await callback.message.answer('Ключ для подключения к VPN')
