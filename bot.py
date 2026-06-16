import discord
from discord.ext import commands
from discord import app_commands
import os
from dotenv import load_dotenv
import asyncio
import random

# Загружаем токен из .env
load_dotenv()
TOKEN = os.getenv('MTUxNTc4MDIxNDU2NTc2OTM0MA.GDlCqS.OhlclZO5Bp6_FyzmujiWxqOmgfgHFDX149Yph0')

# Если токен не загрузился — вставь сюда вручную
# TOKEN = 'твой_токен_сюда'

# Настройки бота
intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents)

# Словарь для хранения активных тикетов
active_tickets = {}


# ========================================
# 1. СОБЫТИЕ ГОТОВНОСТИ
# ========================================
@bot.event
async def on_ready():
    print(f'✅ Бот {bot.user} запущен и готов!')
    await bot.change_presence(activity=discord.Game(name='Pskovchik 3.0 🚗'))

    # Синхронизация слеш-команд
    try:
        synced = await bot.tree.sync()
        print(f'✅ Синхронизировано {len(synced)} команд')
    except Exception as e:
        print(f'❌ Ошибка синхронизации: {e}')


# ========================================
# 2. ПРИВЕТСТВИЕ НОВЫХ УЧАСТНИКОВ
# ========================================
@bot.event
async def on_member_join(member):
    channel = discord.utils.get(member.guild.text_channels, name='общий-чат')
    if channel:
        await channel.send(
            f'🚗 **Добро пожаловать на сервер, {member.mention}!**\n\n🎮 Игра: Pskovchik 3.0\n📌 Проверь канал **#правила** и нажми ✅ в **#верификация** для доступа.')


# ========================================
# 3. ОБРАБОТКА ТЕКСТОВЫХ СООБЩЕНИЙ (ЧАТ)
# ========================================
@bot.event
async def on_message(message):
    # Игнорируем сообщения самого бота
    if message.author == bot.user:
        return

    # Обработка команд (!) — не удаляем, чтобы !ping работал
    await bot.process_commands(message)

    # Ответ в общем чате на ключевые слова
    if isinstance(message.channel, discord.TextChannel):
        content = message.content.lower()

        # Приветствие
        if 'привет' in content or 'здарова' in content or 'hi' in content:
            await message.channel.send(f'Привет, {message.author.mention}! 🚗 Добро пожаловать в Pskovchik 3.0!')

        # Вопрос про игру
        elif 'как играть' in content or 'где играть' in content or 'ссылка' in content:
            await message.channel.send(f'🎮 Игра **Pskovchik 3.0**: https://www.roblox.com/games/ТВОЙ_ID_ИГРЫ')

        # Вопрос про разработчика
        elif 'кто создал' in content or 'разработчик' in content or 'weekzq' in content:
            await message.channel.send('👑 **Разработчик:** Weekzq (да, это я) 😎')

        # Вопрос про обновления
        elif 'обновление' in content or 'новая версия' in content or '3.0' in content:
            await message.channel.send('🔧 Следи за обновлениями в канале **#новости-pskova**!')

        # Просто ответ на "спасибо"
        elif 'спасибо' in content or 'благодарю' in content:
            await message.channel.send(f'Всегда пожалуйста, {message.author.mention}! 😊')

        # Ответ на "помоги"
        elif 'помоги' in content or 'help' in content:
            await message.channel.send(
                f'🆘 Чем могу помочь, {message.author.mention}? Напиши **!help** для списка команд!')


# ========================================
# 4. ОБЫЧНЫЕ КОМАНДЫ (!)
# ========================================
@bot.command()
async def ping(ctx):
    await ctx.send(f'🏓 Понг! Задержка: {round(bot.latency * 1000)}ms')


@bot.command()
async def info(ctx):
    embed = discord.Embed(
        title='🚗 Pskovchik 3.0',
        description='Городская гоночная RPG!',
        color=discord.Color.green()
    )
    embed.add_field(name='👑 Разработчик', value='Weekzq', inline=True)
    embed.add_field(name='📅 Версия', value='3.0', inline=True)
    embed.add_field(name='🎮 Игра', value='[Ссылка на Roblox]', inline=False)
    await ctx.send(embed=embed)


# ========================================
# 5. СИСТЕМА ТИКЕТОВ (Поддержка)
# ========================================
@bot.command()
@commands.has_permissions(manage_channels=True)
async def ticket(ctx):
    embed = discord.Embed(
        title='📩 Создать тикет',
        description='Нажми на кнопку ниже, чтобы создать обращение в поддержку.',
        color=discord.Color.blue()
    )
    view = discord.ui.View()
    view.add_item(
        discord.ui.Button(label='Создать тикет', style=discord.ButtonStyle.primary, custom_id='create_ticket'))
    await ctx.send(embed=embed, view=view)


@bot.event
async def on_interaction(interaction):
    if interaction.type == discord.InteractionType.component and interaction.data.get('custom_id') == 'create_ticket':
        # Проверяем, есть ли уже активный тикет у пользователя
        if interaction.user.id in active_tickets:
            await interaction.response.send_message('❌ У тебя уже есть активный тикет!', ephemeral=True)
            return

        # Создаём канал
        guild = interaction.guild
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        category = discord.utils.get(guild.categories, name='Тикеты')
        channel = await guild.create_text_channel(f'тикет-{interaction.user.name}', overwrites=overwrites,
                                                  category=category)
        active_tickets[interaction.user.id] = channel.id

        await interaction.response.send_message(f'✅ Тикет создан: {channel.mention}', ephemeral=True)
        await channel.send(
            f'📩 {interaction.user.mention}, опиши свою проблему. Напиши **/close**, чтобы закрыть тикет.')


# ========================================
# 6. ЗАКРЫТИЕ ТИКЕТА (команда)
# ========================================
@bot.command()
async def close(ctx):
    if ctx.channel.id not in active_tickets.values():
        await ctx.send('❌ Это не тикет-канал.')
        return
    await ctx.send('🔒 Тикет будет закрыт через 5 секунд...')
    await asyncio.sleep(5)
    for user_id, channel_id in list(active_tickets.items()):
        if channel_id == ctx.channel.id:
            del active_tickets[user_id]
            break
    await ctx.channel.delete()


# ========================================
# 7. КОМАНДА /roll (Голосование)
# ========================================
@bot.tree.command(name='roll', description='Бросить кубик')
@app_commands.describe(dice='Количество граней кубика')
async def roll(interaction: discord.Interaction, dice: int = 6):
    result = random.randint(1, dice)
    await interaction.response.send_message(f'🎲 {interaction.user.mention} бросил кубик {dice} и выпало: **{result}**')


# ========================================
# 8. КОМАНДА /say (Только для админов)
# ========================================
@bot.tree.command(name='say', description='Отправить сообщение от имени бота')
@app_commands.describe(text='Текст сообщения')
@app_commands.default_permissions(administrator=True)
async def say(interaction: discord.Interaction, text: str):
    await interaction.response.send_message('✅ Сообщение отправлено!', ephemeral=True)
    await interaction.channel.send(text)


# ========================================
# 9. КОМАНДА !help (переопределяем)
# ========================================
@bot.command()
async def help(ctx):
    embed = discord.Embed(
        title='📋 Список команд',
        description='Доступные команды бота Pskovchik 3.0',
        color=discord.Color.gold()
    )
    embed.add_field(name='!ping', value='Проверить задержку бота', inline=False)
    embed.add_field(name='!info', value='Информация о сервере', inline=False)
    embed.add_field(name='!ticket', value='Создать тикет поддержки (только админы)', inline=False)
    embed.add_field(name='!close', value='Закрыть тикет (внутри тикета)', inline=False)
    embed.add_field(name='/roll [число]', value='Бросить кубик (по умолчанию 6)', inline=False)
    embed.add_field(name='/say [текст]', value='Отправить сообщение от имени бота (только админы)', inline=False)
    await ctx.send(embed=embed)


# ========================================
# 10. ЗАПУСК БОТА
# ========================================
if __name__ == "__main__":
    bot.run(TOKEN)