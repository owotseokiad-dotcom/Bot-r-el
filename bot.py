import 【entity-discord¦canonical_name=discord】
from 【entity-discord¦canonical_name=discord】.ext import commands
import os
import random

intents = 【entity-discord¦canonical_name=discord】.Intents.default()
intents.message_content = True
intents.messages = True
bot = commands.Bot(command_prefix="!", intents=intents)

SALON_SOURCE = "demandes-direction"
SALON_DEST = "packs-reels"

reels = []

class PackView(【entity-discord¦canonical_name=discord】.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @【entity-discord¦canonical_name=discord】.ui.button(label="🎬 GÉNÉRER UN PACK", style=【entity-discord¦canonical_name=discord】.ButtonStyle.blurple, custom_id="generer_pack")
    async def generer(self, interaction: 【entity-discord¦canonical_name=discord】.Interaction, button: 【entity-discord¦canonical_name=discord】.ui.Button):
        if not reels:
            await interaction.response.send_message("Aucun pack pour l'instant. Envoie d'abord une vidéo dans #demandes-direction", ephemeral=True)
            return
        r = random.choice(reels)
        await interaction.response.send_message(f"🎬 **Voici ton Pack**\n{r['desc']}\n{r['url']}", ephemeral=False)

async def setup_salon(guild):
    # Cherche si le salon existe déjà
    salon = 【entity-discord¦canonical_name=discord】.utils.get(guild.channels, name=SALON_DEST)
    if not salon:
        salon = await guild.create_text_channel(SALON_DEST)
    
    # Vérifie si le message d'explication est déjà là
    async for msg in salon.history(limit=20):
        if msg.author == bot.user and "COMMENT UTILISER" in msg.content:
            return salon

    texte = """🎬 **PACKS REELS - COMMENT UTILISER** 🎬

**1. COMMENT RECEVOIR UN PACK ?**
Clique sur le bouton **🎬 GÉNÉRER UN PACK** en dessous
Le bot t'envoie un réel au hasard avec sa description.

**2. COMMENT AJOUTER DES PACKS ?**
Envoie tes vidéos + description dans #demandes-direction
Exemple : ta vidéo + `#fortnite #foryou`
Le bot les ajoute automatiquement ici.

**3. COMMANDES :**
`!pack` = recevoir un pack
`!packs` = voir combien de packs il y a

Appuie sur le bouton pour commencer 👇"""

    await salon.send(texte, view=PackView())
    return salon

@bot.event
async def on_ready():
    print(f"Connecté en tant que {bot.user}")
    bot.add_view(PackView())
    for guild in bot.guilds:
        await setup_salon(guild)

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    if message.channel.name == SALON_SOURCE:
        if message.attachments:
            for att in message.attachments:
                reels.append({"url": att.url, "desc": message.content})
            dest = discord.utils.get(message.guild.channels, name=SALON_DEST)
            if dest:
                for att in message.attachments:
                    await dest.send(f"🎬 **Nouveau Pack ajouté**\n{message.content}\n{att.url}")
    await bot.process_commands(message)

@bot.command()
async def pack(ctx):
    if not reels:
        await ctx.send("Aucun pack pour l'instant.")
        return
    r = random.choice(reels)
    await ctx.send(f"🎬 **Voici ton Pack**\n{r['desc']}\n{r['url']}")

@bot.command()
async def packs(ctx):
    await ctx.send(f"🎬 J'ai {len(reels)} packs en mémoire. Clique sur GÉNÉRER UN PACK.")

bot.run(os.getenv("DISCORD_TOKEN"))
