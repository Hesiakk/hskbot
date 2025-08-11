import discord
from discord.ext import commands, tasks
import aiohttp
import os
import datetime

# ========================
# KONFIGURACJA
# ========================
TOKEN = "MTQwNDA2NzM2OTYzODE2NjY0MA.GMJHRf.P39jPJ1giV4kdB9ULO3k4sDy-KG5-e6-pMZdw4"
WELCOME_CHANNEL_ID = 1404545783260385322
LOG_CHANNEL_ID = 1404553512133853286
SERVER_NAME = "HSKDEV.pl"
HEX_COLOR = "#7700ff"
IMAGE_PATH = r"C:\Users\debow\Desktop\BOT DC\welcome.png"
STATUS_URL = "https://hskdev.pl"

MOD_ROLES = ["Admin", "Moderator"]
API_ROLES = ["Admin", "VIP"]

OPENWEATHER_KEY = "TWOJ_API_KEY"

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

# ========================
# FUNKCJE POMOCNICZE
# ========================
def has_role(ctx, allowed_roles):
    return any(role.name in allowed_roles for role in ctx.author.roles)

def time_now():
    return datetime.datetime.now().strftime("%d/%m/%Y %H:%M:%S")

# ========================
# EVENTY LOGUJĄCE
# ========================
@bot.event
async def on_member_join(member):
    channel = bot.get_channel(WELCOME_CHANNEL_ID)
    log_channel = bot.get_channel(LOG_CHANNEL_ID)

    member_count = member.guild.member_count
    embed = discord.Embed(
        title="✅ Member Joined",
        color=discord.Color.green(),
        timestamp=datetime.datetime.utcnow()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="User", value=f"{member.mention}\n({member.id})", inline=False)
    embed.add_field(name="Account Created", value=member.created_at.strftime("%d/%m/%Y %H:%M:%S"), inline=True)
    embed.add_field(name="Member Count", value=str(member_count), inline=True)

    if os.path.exists(IMAGE_PATH):
        file = discord.File(IMAGE_PATH, filename="welcome.png")
        embed.set_image(url="attachment://welcome.png")
        await channel.send(embed=embed, file=file)
    else:
        await channel.send(embed=embed)

    if log_channel:
        await log_channel.send(embed=embed)

@bot.event
async def on_member_remove(member):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    embed = discord.Embed(
        title="❌ Member Left",
        color=discord.Color.red(),
        timestamp=datetime.datetime.utcnow()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="User", value=f"{member.mention}\n({member.id})", inline=False)
    embed.add_field(name="Roles", value=", ".join([r.mention for r in member.roles if r.name != "@everyone"]) or "Brak", inline=False)
    embed.add_field(name="Member Count", value=str(member.guild.member_count), inline=True)
    if log_channel:
        await log_channel.send(embed=embed)

@bot.event
async def on_message_delete(message):
    if message.author.bot:
        return
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    embed = discord.Embed(
        title="🗑 Message Deleted",
        color=discord.Color.orange(),
        timestamp=datetime.datetime.utcnow()
    )
    embed.set_thumbnail(url=message.author.display_avatar.url)
    embed.add_field(name="User", value=f"{message.author.mention}\n({message.author.id})", inline=False)
    embed.add_field(name="Channel", value=message.channel.mention, inline=True)
    embed.add_field(name="Content", value=message.content or "[No content]", inline=False)
    if log_channel:
        await log_channel.send(embed=embed)

@bot.event
async def on_message_edit(before, after):
    if before.author.bot:
        return
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    embed = discord.Embed(
        title="✏ Message Edited",
        color=discord.Color.orange(),
        timestamp=datetime.datetime.utcnow()
    )
    embed.set_thumbnail(url=before.author.display_avatar.url)
    embed.add_field(name="User", value=f"{before.author.mention}\n({before.author.id})", inline=False)
    embed.add_field(name="Channel", value=before.channel.mention, inline=True)
    embed.add_field(name="Before", value=before.content or "[No content]", inline=False)
    embed.add_field(name="After", value=after.content or "[No content]", inline=False)
    if log_channel:
        await log_channel.send(embed=embed)

@bot.event
async def on_user_update(before, after):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)

    # Zmiana avatara
    if before.display_avatar.url != after.display_avatar.url:
        embed = discord.Embed(
            title="🖼 Avatar Updated",
            color=discord.Color.teal(),
            timestamp=datetime.datetime.utcnow()
        )
        embed.set_thumbnail(url=after.display_avatar.url)
        embed.add_field(name="User", value=f"{after.mention}\n({after.id})", inline=False)
        embed.add_field(name="Old Avatar", value=f"[Kliknij tutaj]({before.display_avatar.url})", inline=True)
        embed.add_field(name="New Avatar", value=f"[Kliknij tutaj]({after.display_avatar.url})", inline=True)
        if log_channel:
            await log_channel.send(embed=embed)

    # Zmiana globalnej nazwy użytkownika
    if before.name != after.name:
        embed = discord.Embed(
            title="🔤 Username Changed",
            color=discord.Color.blue(),
            timestamp=datetime.datetime.utcnow()
        )
        embed.set_thumbnail(url=after.display_avatar.url)
        embed.add_field(name="User ID", value=str(after.id), inline=True)
        embed.add_field(name="Before", value=before.name, inline=True)
        embed.add_field(name="After", value=after.name, inline=True)
        if log_channel:
            await log_channel.send(embed=embed)

@bot.event
async def on_member_update(before, after):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)

    # Zmiana nicka na serwerze
    if before.nick != after.nick:
        embed = discord.Embed(
            title="📝 Nickname Changed",
            color=discord.Color.blue(),
            timestamp=datetime.datetime.utcnow()
        )
        embed.set_thumbnail(url=before.display_avatar.url)
        embed.add_field(name="User", value=f"{before.mention}\n({before.id})", inline=False)
        embed.add_field(name="Before", value=before.nick or before.name, inline=True)
        embed.add_field(name="After", value=after.nick or after.name, inline=True)
        if log_channel:
            await log_channel.send(embed=embed)

@bot.event
async def on_guild_channel_create(channel):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    embed = discord.Embed(
        title="📢 Channel Created",
        description=f"{channel.mention} (`{channel.name}`)",
        color=discord.Color.purple(),
        timestamp=datetime.datetime.utcnow()
    )
    if log_channel:
        await log_channel.send(embed=embed)

@bot.event
async def on_guild_channel_delete(channel):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    embed = discord.Embed(
        title="❌ Channel Deleted",
        description=f"`{channel.name}`",
        color=discord.Color.purple(),
        timestamp=datetime.datetime.utcnow()
    )
    if log_channel:
        await log_channel.send(embed=embed)

# ========================
# KOMENDY UŻYTKOWE
# ========================
@bot.command()
async def ping(ctx):
    await ctx.send(f"🏓 Pong! `{round(bot.latency * 1000)}ms`")

@bot.command()
async def serverinfo(ctx):
    guild = ctx.guild
    embed = discord.Embed(title="📊 Server Info", color=discord.Color.blue())
    embed.add_field(name="Name", value=guild.name, inline=True)
    embed.add_field(name="Owner", value=str(guild.owner), inline=True)
    embed.add_field(name="Members", value=guild.member_count, inline=True)
    embed.add_field(name="Channels", value=len(guild.channels), inline=True)
    embed.add_field(name="Created", value=guild.created_at.strftime("%d/%m/%Y"), inline=True)
    await ctx.send(embed=embed)

@bot.command()
async def userinfo(ctx, member: discord.Member = None):
    member = member or ctx.author
    embed = discord.Embed(title=f"ℹ User Info - {member}", color=discord.Color.green())
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Joined", value=member.joined_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="Created", value=member.created_at.strftime("%d/%m/%Y"), inline=True)
    embed.add_field(name="Roles", value=", ".join([r.name for r in member.roles if r.name != "@everyone"]) or "None", inline=False)
    await ctx.send(embed=embed)

# ========================
# KOMENDY MODERACYJNE
# ========================
@bot.command()
async def clear(ctx, amount: int):
    if not has_role(ctx, MOD_ROLES):
        return await ctx.send("⛔ Brak uprawnień.")
    await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"🧹 Usunięto {amount} wiadomości.", delete_after=5)

@bot.command()
async def kick(ctx, member: discord.Member, *, reason="Brak powodu"):
    if not has_role(ctx, MOD_ROLES):
        return await ctx.send("⛔ Brak uprawnień.")
    await member.kick(reason=reason)
    await ctx.send(f"👢 {member} został wyrzucony. Powód: {reason}")

@bot.command()
async def ban(ctx, member: discord.Member, *, reason="Brak powodu"):
    if not has_role(ctx, MOD_ROLES):
        return await ctx.send("⛔ Brak uprawnień.")
    await member.ban(reason=reason)
    await ctx.send(f"🔨 {member} został zbanowany. Powód: {reason}")

# ========================
# KOMENDY API
# ========================
@bot.command()
async def meme(ctx):
    if not has_role(ctx, API_ROLES):
        return await ctx.send("⛔ Brak uprawnień.")
    async with aiohttp.ClientSession() as session:
        async with session.get("https://meme-api.com/gimme") as resp:
            if resp.status == 200:
                data = await resp.json()
                embed = discord.Embed(title=data["title"], color=discord.Color.purple())
                embed.set_image(url=data["url"])
                await ctx.send(embed=embed)
            else:
                await ctx.send("⚠️ Nie udało się pobrać mema.")

@bot.command()
async def pogoda(ctx, *, miasto):
    if not has_role(ctx, API_ROLES):
        return await ctx.send("⛔ Brak uprawnień.")
    url = f"http://api.openweathermap.org/data/2.5/weather?q={miasto}&appid={OPENWEATHER_KEY}&units=metric&lang=pl"
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status == 200:
                data = await resp.json()
                embed = discord.Embed(title=f"🌤 Pogoda w {miasto}", color=discord.Color.orange())
                embed.add_field(name="Temperatura", value=f"{data['main']['temp']}°C", inline=True)
                embed.add_field(name="Odczuwalna", value=f"{data['main']['feels_like']}°C", inline=True)
                embed.add_field(name="Wilgotność", value=f"{data['main']['humidity']}%", inline=True)
                embed.add_field(name="Opis", value=data['weather'][0]['description'].capitalize(), inline=True)
                await ctx.send(embed=embed)
            else:
                await ctx.send("⚠️ Nie udało się pobrać pogody.")

# ========================
# STATUS
# ========================
@tasks.loop(minutes=5)
async def check_website_status():
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(STATUS_URL, timeout=5) as response:
                status_text = "hskdev.pl – online ✅" if response.status == 200 else "hskdev.pl – offline ⚠️"
        except:
            status_text = "hskdev.pl – offline ⚠️"

    await bot.change_presence(
        status=discord.Status.dnd,
        activity=discord.Activity(type=discord.ActivityType.watching, name=status_text)
    )

# ========================
# START
# ========================
@bot.event
async def on_ready():
    print(f"✅ Bot został włączony {bot.user}")
    check_website_status.start()

bot.run(TOKEN)