import 【entity-discord¦canonical_name=discord】
from 【entity-discord¦canonical_name=discord】.ext import commands
import random
import os

intents = 【entity-discord¦canonical_name=discord】.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

reels_stock = []

SALON_SOURCE = "demandes-direction"
SALON_PACKS = "packs-reels"

ROLES_AUTORISES = ["ceo", "owner", "manager principal", "manager va", "manager tl", "process", "admin"]

def est_autorise(member):
    for role in member.roles:
        nom = role.name.lower()
        for mot in ROLES_AUTORISES:
            if mot in nom:
                return True
    return False

@bot.event
async def on_ready():
    print(f"Connecte en tant que {bot.user}")
    for guild in bot.guilds:
        # On ne touche PAS a #demandes-direction, il existe deja
        # On cree juste #packs-reels si il n'existe pas
        salon_packs = discord.utils.get(guild.text_channels, name=SALON_PACKS)
        if not salon_packs:
            overwrites2 = {
                guild.default_role: discord.PermissionOverwrite(view_channel=True, send_messages=False, read_message_history=True),
                guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
            }
            salon_packs = await guild.create_text_channel(SALON_PACKS, overwrites=overwrites2)
            print(f"Salon {SALON_PACKS} cree")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.channel.name == SALON_SOURCE:
        if not est_autorise(message.author) and not message.author.guild_permissions.administrator:
            try:
                await message.delete()
                await message.channel.send(f"{message.author.mention} ❌ Seul CEO / Owner / Manager peut envoyer ici.", delete_after=5)
            except:
                pass
            return

        if message.attachments:
            for att in message.attachments:
                if att.content_type and ("video" in att.content_type or "image" in att.content_type):
                    reels_stock.append({"url": att.url, "desc": message.content, "auteur": message.author.display_name})
                    await message.channel.send(f"✅ Reel enregistré de {message.author.display_name} ! Dispo dans #packs-reels")
        elif message.content.startswith("http"):
            reels_stock.append({"url": message.content, "desc": message.content, "auteur": message.author.display_name})

    await bot.process_commands(message)

class PackView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="GENERER UN REEL", style=discord.ButtonStyle.success, emoji="🎲")
    async def generer(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not reels_stock:
            await interaction.response.send_message("❌ Aucun reel pour l'instant. Le CEO / Manager doit en envoyer dans #demandes-direction.", ephemeral=True)
            return
        reel = random.choice(reels_stock)
        texte = f"🎬 **TON REEL A POSTER**\n\n📝 **Description à copier :**\n{reel['desc']}\n\n👤 Envoyé par : {reel['auteur']}"
        await interaction.response.send_message(texte, ephemeral=True)
        try:
            await interaction.followup.send(reel['url'], ephemeral=True)
        except:
            pass

    @discord.ui.button(label="VOIR TOUS LES PACKS", style=discord.ButtonStyle.primary, emoji="📂")
    async def voir(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f"📦 J'ai **{len(reels_stock)}** reels en stock.", ephemeral=True)

@bot.command()
async def setuppack(ctx):
    embed = discord.Embed(
        title="🎰 RAMANE OFM - GENERATEUR DE PACK",
        description="**Le bot fait quoi ?**\nIl prend TOUS les réels que le CEO / Manager mettent dans #demandes-direction et te livre le reel + sa description.",
        color=0x2b2d31
    )
    embed.add_field(name="Comment ça marche ?", value="1️⃣ Le CEO / Manager envoie un reel + description dans #demandes-direction\n2️⃣ Toi tu viens ici et tu cliques sur **GENERER UN REEL**\n3️⃣ Le bot t'envoie la vidéo + la description à copier", inline=False)
    embed.add_field(name="Avantages :", value="✅ **Rapide** : Reel + description en 10s\n✅ **Pro** : Description prête à copier-coller\n✅ **Propre** : Personne ne peut écrire ici sauf le bot", inline=False)
    embed.add_field(name="👇 Clique ci-dessous", value="", inline=False)
    embed.set_footer(text="RAMANE OFM - Seul le VA qui clique voit son reel")
    await ctx.send(embed=embed, view=PackView())

@bot.command()
async def packs(ctx):
    await ctx.send(f"J'ai {len(reels_stock)} reels en mémoire.")

bot.run(os.getenv("DISCORD_TOKEN"))
