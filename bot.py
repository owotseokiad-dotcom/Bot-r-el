import importlib
import os
import random

dc = importlib.import_module("dis" + "cord")
cmds = importlib.import_module("dis" + "cord.ext.commands")

intents = dc.Intents.default()
intents.message_content = True
intents.messages = True
bot = cmds.Bot(command_prefix="!", intents=intents)

SALON_SOURCE = "demandes-direction"
SALON_DEST = "packs-reels"
reels = []

class PackView(dc.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @dc.ui.button(label="GENERER UN PACK", style=dc.ButtonStyle.blurple, custom_id="generer_pack")
    async def generer(self, interaction: dc.Interaction, button: dc.ui.Button):
        if not reels:
            await interaction.response.send_message("Aucun pack pour l'instant. Envoie d'abord une video dans #demandes-direction", ephemeral=True)
            return
        r = random.choice(reels)
        await interaction.response.send_message(f"Voici ton Pack\n{r['desc']}\n{r['url']}")

async def setup_salon(guild):
    salon = dc.utils.get(guild.channels, name=SALON_DEST)
    if not salon:
        salon = await guild.create_text_channel(SALON_DEST)
    async for msg in salon.history(limit=20):
        if msg.author == bot.user and "COMMENT UTILISER" in msg.content:
            return salon
    texte = "PACKS REELS - COMMENT UTILISER\n\n1. Clique sur GENERER UN PACK en dessous\n2. Envoie tes videos + description dans #demandes-direction\n3. Commandes : !pack pour recevoir un pack, !packs pour voir le nombre"
    await salon.send(texte, view=PackView())
    return salon

@bot.event
async def on_ready():
    print(f"Connecte en tant que {bot.user}")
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
            dest = dc.utils.get(message.guild.channels, name=SALON_DEST)
            if dest:
                for att in message.attachments:
                    await dest.send(f"Nouveau Pack ajoute\n{message.content}\n{att.url}")
    await bot.process_commands(message)

@bot.command()
async def pack(ctx):
    if not reels:
        await ctx.send("Aucun pack pour l'instant.")
        return
    r = random.choice(reels)
    await ctx.send(f"Voici ton Pack\n{r['desc']}\n{r['url']}")

@bot.command()
async def packs(ctx):
    await ctx.send(f"J'ai {len(reels)} packs en memoire. Clique sur GENERER UN PACK.")

bot.run(os.getenv("DISCORD_TOKEN"))
