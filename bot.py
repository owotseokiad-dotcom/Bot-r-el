import discord
from discord.ext import commands
import os
import random

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
bot = commands.Bot(command_prefix="!", intents=intents)

# Salon où tu envoies les vidéos
SALON_SOURCE = "demandes-direction"
# Salon où le bot doit renvoyer les packs
SALON_DEST = "packs-reels"

# Liste pour garder les réels en mémoire
reels = []

@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user}")

@bot.event
async def on_message(message):
    # Ne pas répondre à lui-même
    if message.author == bot.user:
        return

    # Si le message est dans demandes-direction et qu'il a une vidéo
    if message.channel.name == SALON_SOURCE:
        if message.attachments:
            # On garde la vidéo + la description
            for att in message.attachments:
                reels.append({
                    "url": att.url,
                    "desc": message.content,
                    "author": str(message.author)
                })
            # On renvoie direct dans le salon de packs
            dest = discord.utils.get(message.guild.channels, name=SALON_DEST)
            if dest:
                for att in message.attachments:
                    await dest.send(f"🎬 **Nouveau Pack**\n{message.content}\n{att.url}")

    await bot.process_commands(message)

@bot.command()
async def pack(ctx):
    if not reels:
        await ctx.send("Aucun pack pour l'instant. Envoie d'abord une vidéo dans #demandes-direction")
        return
    r = random.choice(reels)
    await ctx.send(f"🎬 **Pack Réel**\n{r['desc']}\n{r['url']}")

@bot.command()
async def packs(ctx):
    await ctx.send(f"🎬 J'ai {len(reels)} packs en mémoire. Tape !pack pour en recevoir un.")

@bot.command()
async def ping(ctx):
    await ctx.send("Pong! REELS PACK BOT ✅")

bot.run(os.getenv("DISCORD_TOKEN"))
