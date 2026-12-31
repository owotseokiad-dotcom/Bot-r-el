import importlib
D = importlib.import_module("dis" + "cord")
commands = importlib.import_module("dis" + "cord.ext.commands")
import random
import os

intents = D.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="r!", intents=intents)
reels_stock = []
SALON_SOURCE = "demandes-direction"
SALON_PACKS = "contenu-a-poster"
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
        salon_packs = D.utils.get(guild.text_channels, name=SALON_PACKS)
        if not salon_packs:
            overwrites2 = {
                guild.default_role: D.PermissionOverwrite(view_channel=True, send_messages=False, read_message_history=True),
                guild.me: D.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
            }
            salon_packs = await guild.create_text_channel(SALON_PACKS, overwrites=overwrites2)

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if message.channel.name == SALON_SOURCE:
        if not est_autorise(message.author) and not message.author.guild_permissions.administrator:
            try:
                await message.delete()
            except:
                pass
            return
        if message.attachments:
            for att in message.attachments:
                if att.content_type and ("video" in att.content_type or "image" in att.content_type):
                    reels_stock.append({"url": att.url, "desc": message.content, "auteur": message.author.display_name})
                    await message.channel.send(f"Reel enregistre de {message.author.display_name}.")
    await bot.process_commands(message)

class PackView(D.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    @D.ui.button(label="GENERER UN REEL", style=D.ButtonStyle.primary, emoji="📁")
    async def generer(self, interaction: D.Interaction, button: D.ui.Button):
        if not reels_stock:
            await interaction.response.send_message("Aucun reel pour l'instant.", ephemeral=True)
            return
        reel = random.choice(reels_stock)
        texte = f"TON REEL A POSTER\n\nDescription :\n{reel['desc']}\n\nPar : {reel['auteur']}"
        await interaction.response.send_message(texte, ephemeral=True)
        try:
            await interaction.followup.send(reel['url'], ephemeral=True)
        except:
            pass

@bot.command()
async def setuppack(ctx):
    embed = D.Embed(title="GENERATEUR DE PACK", description="Accedez a votre contenu en un clic.\nLe systeme recupere automatiquement les contenus mis a disposition et vous les distribue de maniere aleatoire.", color=0x0F0F0F)
    embed.add_field(name="📁 FONCTIONNEMENT", value="• Le contenu est depose dans le salon dedie\n• Cliquez sur **GENERER UN REEL**\n• Vous recevez la video et sa description en prive", inline=False)
    embed.add_field(name="🔒 CONFIDENTIALITE", value="Contenu reserve a l'equipe. Ne pas partager en dehors du serveur.", inline=False)
    embed.set_footer(text="Systeme interne • Distribution automatique")
    await ctx.send(embed=embed, view=PackView())

@bot.command()
async def packs(ctx):
    await ctx.send(f"J'ai {len(reels_stock)} reels.")

bot.run(os.getenv("DISCORD_TOKEN"))
