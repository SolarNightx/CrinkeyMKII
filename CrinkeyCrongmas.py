# This example requires the 'message_content' intent.
import os
import random
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

TestGuilds = [discord.Object(1083838433258115192), discord.Object(919075238480859177)]
fuckyou = ["https://tenor.com/view/goodbye-and-feck-off-bye-bye-bye-see-ya-adios-gif-23127302",
           "https://tenor.com/view/twenty-century-fox-meme-gfy-go-fuck-yourself-meme-get-lost-gif-26260205",
           "https://tenor.com/view/gif-gif-18320655203885529395",
           "https://tenor.com/view/snoop-dogg-rapper-raper-angry-anger-gif-17002797",
           "https://tenor.com/view/sml-junior-loser-you-suck-you-stink-gif-25385827",
           "https://tenor.com/view/fuck-you-bill-murphy-f-is-for-family-middle-finger-screw-you-gif-17583120",
           "https://tenor.com/view/on-my-way-to-beat-you-up-on-my-way-beat-up-omw-meme-running-gif-26065569",
           "https://tenor.com/view/fuck-fuck-off-mario-flip-off-finger-middle-finger-gif-26149531",
           "https://tenor.com/view/up-yours-fizzy-drink-contempt-go-away-screw-you-gif-26180087"]

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
os.system("color")

class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

tree = app_commands.CommandTree(client)

@tree.command(
    name="fuckyou",
    description="For someone you dont like.",
    guilds=TestGuilds
)
async def fuck_you(interaction:discord.Interaction, member:discord.Member):
    await member.send(f"{interaction.user.mention} says {random.choice(fuckyou)}")
    await interaction.response.send_message(f"Sent to {member.display_name}!")

@client.event
async def on_ready():
    print(f'{bcolors.OKGREEN}We have logged in as {client.user}{bcolors.ENDC}')
    print(f'{bcolors.OKBLUE}{client.user} is connected to the following guilds:{bcolors.ENDC}')
    for guild in client.guilds:
        print(f'{guild.name}(id: {guild.id})')
    for guild in TestGuilds:
        await tree.sync(guild=guild)
    print(f'{bcolors.OKBLUE}Synced commands to the following guilds:{bcolors.ENDC}')
    for guild in TestGuilds:
        print(f'id: {guild.id}')
    await tree.sync()
    print(f'{bcolors.OKBLUE}Synced commands to all guilds(global){bcolors.ENDC}')

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    print(f'{message.author.display_name}({message.author.name}): {message.content}')

    if message.content.startswith('<@'):
        await message.channel.send(message.author.mention)

client.run(TOKEN)