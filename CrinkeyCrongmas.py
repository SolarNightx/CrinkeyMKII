# This requires the 'message_content' intent.
import os, random, discord, yt_dlp, asyncio, json, yfinance as yf, datetime
from discord import app_commands
from discord.ui import Button, View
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
LOCALPATH = os.getenv('LOCAL_PATH')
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


def my_hook(d):
    if d['status'] == 'finished':
        print('Done downloading, now converting ...')

ydl_opts = {
    'format': 'bestaudio/best',
    'postprocessors': [{
        'key': 'FFmpegExtractAudio',
        'preferredcodec': 'mp3',
        'preferredquality': '192',
    }],
    'progress_hooks': [my_hook],
}
ytdl_stream_options = {
    'format': 'bestaudio/best',
    'noplaylist': True,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0'
}
ytdl_format_options = {
    'format': 'bestaudio/best',
    'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
    'restrictfilenames': True,
    'noplaylist': True,
    'nocheckcertificate': True,
    'ignoreerrors': False,
    'logtostderr': False,
    'quiet': True,
    'no_warnings': True,
    'default_search': 'auto',
    'source_address': '0.0.0.0',  # bind to ipv4 since ipv6 addresses cause issues sometimes
}
ffmpeg_options = {
    'before_options': (
        '-reconnect 1 '
        '-reconnect_streamed 1 '
        '-reconnect_delay_max 10 '
        '-reconnect_on_network_error 1 '
        '-reconnect_on_http_error 4xx,5xx'
    ),
    'options': '-vn'
}

ydl = yt_dlp.YoutubeDL(ydl_opts)
ytdl_stream = yt_dlp.YoutubeDL(ytdl_stream_options)

class YTDLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data, volume=0.5):
        super().__init__(source, volume)

        self.data = data

        self.title = data.get('title')
        self.url = data.get('url')

    @classmethod
    async def from_url(cls, url, *, loop=None, stream=False):
        loop = loop or asyncio.get_event_loop()

        data = await loop.run_in_executor(
            None,
            lambda: ytdl_stream.extract_info(url, download=False)
        )

        if 'entries' in data:
            data = data['entries'][0]

        filename = data['url']

        return cls(
            discord.FFmpegPCMAudio(
                filename,
                before_options='-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
                options='-vn'
            ),
            data=data
        )

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

tree = app_commands.CommandTree(client)

# <---------------------------------- Non Command Functions ---------------------------------->

queue = []
def head(async_iterator): return async_iterator.__anext__()

def create_account(member:discord.Member):
    if get_account(member=member) is None:
        with open(os.path.join(LOCALPATH,'stocks.json')) as f:
            accounts = json.load(f)
        accounts.append(
            {
            "id": member.id,
            "balance": 10000.00,
            "stocks": []
            })
        with open(os.path.join(LOCALPATH,'stocks.json'), 'w', encoding='utf-8') as f:
            json.dump(accounts, f, ensure_ascii=False, indent=4)
        return {
            "id": member.id,
            "balance": 10000.00,
            "stocks": []
            }
    else:
        print("User already in JSON!")

def get_account(member:discord.Member):
    try:
        with open(os.path.join(LOCALPATH,'stocks.json')) as f:
            accounts = json.load(f)
    except:
        accounts = None
        
    if accounts is not None:
        for user in accounts:
            if user['id'] == member.id:
                return user
        return None
    
def update_account(member:discord.Member, new_acc):
    if get_account(member=member) is not None:
        with open(os.path.join(LOCALPATH,'stocks.json')) as f:
            accounts = json.load(f)

        for acc in accounts:
            if acc['id'] == new_acc['id']:
                acc['balance'] = new_acc['balance']
                acc['stocks'] = new_acc['stocks']
        with open(os.path.join(LOCALPATH,'stocks.json'), 'w', encoding='utf-8') as f:
            json.dump(accounts, f, ensure_ascii=False, indent=4)
    else:
        print("User isn't in JSON!")

async def queue_manager(vc, channel):
    while queue != []:
        await channel.send(await play_next(vc))
        while vc.is_playing() or vc.is_paused():
            await asyncio.sleep(1)
    await channel.send('Queue finished!')
    await vc.disconnect()

async def play_next(vc):
    if vc == None:
        return "Cant play next, not in VC."
    else:
        if vc.is_playing():
            vc.stop()
        player = await YTDLSource.from_url(queue.pop(0), loop=client.loop, stream=True)
        vc.play(player, after=lambda e: print(f'Player error: {e}') if e else None)
        return(f'Now playing: {player.title}')

# <---------------------------------- Command Functions ---------------------------------->

@tree.command(
    name='play',
    description='Joins vc and plays a song.',
    guilds=TestGuilds
)
async def play(interaction:discord.Interaction, link:str):
    channel = interaction.user.voice.channel
    if channel != None:
        # info = None
        # info = ydl.extract_info(link,download=False)
        # #print(info)
        # await interaction.response.send_message(f"Playing song: [{info['title']}]")

        # # download as mp3
        # ydl.download(link)

        if not interaction.guild.voice_client:
            # connect to vc
            vc = await interaction.user.voice.channel.connect()
        else:
            vc = interaction.guild.voice_client
        # if somethings playing add song to queue
        #if vc.is_playing():
        queue.append(link)
        await interaction.response.send_message(f'Added to queue.')
        if not vc.is_playing():
            await queue_manager(vc, interaction.channel)
        #else:
            # create Stream Player
            # source = discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(f'{info['title']} [{info['id']}].mp3'))
            #player = await YTDLSource.from_url(link, loop=client.loop, stream=True)
            # head(await play_next(vc=vc,channel=interaction.channel) for _ in '_')
            #vc.play(player, after=lambda e: print(f'Player error: {e}') if e else None)
            #await interaction.response.send_message(f'Now playing: {player.title}')
            #await queue_manager(vc, interaction.channel)
    else:
        await interaction.response.send_message('User not in voice channel.')

@tree.command(
    name='skip',
    description='Skips to the next song in queue.',
    guilds=TestGuilds
)
async def skip(interaction: discord.Interaction):
    vc = interaction.guild.voice_client
    if vc and vc.is_playing():
        vc.stop()  # queue_manager will detect this and call play_next automatically
        await interaction.response.send_message('Skipped!')
    else:
        await interaction.response.send_message('Nothing is playing.')

@tree.command(
    name='stop',
    description='Stops the currently playing song.',
    guilds=TestGuilds
)
async def stop(interaction:discord.Interaction):
    if interaction.guild.voice_client:
        vc = interaction.guild.voice_client
        if vc.is_playing():
            vc.stop()
        await interaction.guild.voice_client.disconnect()
        await interaction.response.send_message("Stopping.")
    else:
        await interaction.response.send_message("Bot isn't in VC.")


@tree.command(
    name="fuckyou",
    description="For someone you dont like.",
    guilds=TestGuilds
)
async def fuck_you(interaction:discord.Interaction, member:discord.Member):
    await member.send(f"{interaction.user.mention} says {random.choice(fuckyou)}")
    await interaction.response.send_message(f"Sent to {member.display_name}!")

@tree.command(
    name="gametime",
    description="Ping for gaming.",
    guilds=TestGuilds
)
async def gametime(interaction:discord.Interaction, message:str = None):
    ConfirmB = Button(label="I'm down!",style=discord.ButtonStyle.green)
    PerchanceB = Button(label="Perchance",style=discord.ButtonStyle.blurple)
    DenyB = Button(label="Not today :(",style=discord.ButtonStyle.red)

    sender_id = interaction.user.id
    responded_users = set()  # Track users who already clicked

    async def button_approve(interaction: discord.Interaction):
        # Checks if user already responded and denys repeats
        if interaction.user.id in responded_users:
            await interaction.response.send_message(
                "You've already responded!", ephemeral=True
            )
            return

        await print(f"{interaction.user.display_name} pressed \"I'm down!\"")
        responded_users.add(interaction.user.id) # Adds user to responded list
        await interaction.response.send_message( # Responds publicly
            f"<@{sender_id}> {interaction.user.display_name} :white_check_mark:"
        )

    async def button_perchance(interaction: discord.Interaction):
            # Checks if user already responded and denys repeats
            if interaction.user.id in responded_users:
                await interaction.response.send_message(
                    "You've already responded!", ephemeral=True
                )
                return

            await print(f"{interaction.user.display_name} pressed \"Perchance\"")
            responded_users.add(interaction.user.id) # Adds user to responded list

            duration = datetime.timedelta(minutes=2)
            try:
                await interaction.user.timeout(duration, reason="Being a Cringe L Loser") # Times out user for being cringe
            except discord.Forbidden:
                await print("I lack permissions or role hierarchy to time out this member.")
            except discord.HTTPException as e:
                await print(f"Failed to time out member: {e}")
            except:
                await print(f"Timeout Failed")


            await interaction.response.send_message( # Responds publicly
                f"<@{sender_id}> {interaction.user.display_name} is uncertain so theyll get some time to think."
            )

    async def button_deny(interaction: discord.Interaction):
        # Checks if user already responded and denys repeats
        if interaction.user.id in responded_users: 
            await interaction.response.send_message(
                "You've already responded!", ephemeral=True
            )
            return

        await print(f"{interaction.user.display_name} pressed \"Not today :(\"")
        responded_users.add(interaction.user.id) # Adds user to responded list
        await interaction.response.send_message( # Responds publicly
            f"<@{sender_id}> {interaction.user.display_name} ❌"
        )

    ConfirmB.callback = button_approve
    PerchanceB.callback = button_perchance
    DenyB.callback = button_deny

    viewL = View(timeout=86400)
    viewL.add_item(ConfirmB)
    viewL.add_item(PerchanceB)
    viewL.add_item(DenyB)
    if message == None:
        await interaction.response.send_message(f"<@&919389733325525022> GAME TIME", 
                                                view=viewL,
                                                allowed_mentions=discord.AllowedMentions(roles=True))
    else:
        await interaction.response.send_message(f"<@&919389733325525022> GAME TIME {message}", 
                                                view=viewL,
                                                allowed_mentions=discord.AllowedMentions(roles=True))

@tree.command(
    name="account",
    description="Check your holdings and cash.",
    guilds=TestGuilds
)
async def account(interaction:discord.Interaction, member:discord.Member = None):
    #print(yf.Ticker("LXRX").get_info())
    #print(yf.Ticker("LXRX").get_info()['currentPrice'])
    if member is None:
        acc = get_account(interaction.user)
    else:
        acc = get_account(member=member)
    if acc is None:
        if member is None:
            acc = create_account(member=interaction.user)
        else:
            await interaction.response.send_message(f"{member.nick if member.name is not None else member.name} hasn't created an account yet.")
            return

    if member is None:
        outputstr = f"{interaction.user.nick if interaction.user.nick is not None else interaction.user.name} has ⏣{round(acc['balance'],2)} and owns:"
    else:
        outputstr = f"{member.nick if member.name is not None else member.name} has ⏣{round(acc['balance'],2)} and owns:"
    for stock in acc['stocks']:
        outputstr += f"\n{stock['ticker']} x {stock['amount']} valued at ⏣{round(float(yf.Ticker(stock['ticker']).get_info()['currentPrice']) * float(stock['amount']),2)} (⏣{round(yf.Ticker(stock['ticker']).get_info()['currentPrice'],2)} each)"
    await interaction.response.send_message(outputstr)

@tree.command(
    name="gains",
    description="Check your gains/losses.",
    guilds=TestGuilds
)
async def gains(interaction:discord.Interaction, member:discord.Member = None):
    if member is None:
        acc = get_account(interaction.user)
    else:
        acc = get_account(member=member)
    if acc is None:
        if member is None:
            acc = create_account(member=interaction.user)
        else:
            await interaction.response.send_message(f"{member.nick if member.name is not None else member.name} hasn't created an account yet.")
            return

    if not acc['stocks']:
        if member is None:
            await interaction.response.send_message(f"You have no stocks to show.")
        else:
            await interaction.response.send_message(f"{member.nick if member.name is not None else member.name} has no stocks to show.")
        return

    changelst = []
    original_spent = 0
    current_value = 0
    for stock in acc['stocks']:
        original_cost = 0
        for purchase in stock['price_at_purchase']:
            original_cost += float(purchase['price']) * float(purchase['amount'])
        original_spent += original_cost
        current_value += float(yf.Ticker(stock['ticker']).get_info()['currentPrice']) * float(stock['amount'])
        changelst.append({"ticker": stock['ticker'], "original_val": original_cost, "current_val": float(yf.Ticker(stock['ticker']).get_info()['currentPrice']) * float(stock['amount'])})
        

    if member is None:
        outputstr = f"{interaction.user.nick if interaction.user.nick is not None else interaction.user.name}"
    else:
        outputstr = f"{member.nick if member.name is not None else member.name}"

    if original_spent > current_value:
        outputstr += f" is down {round(((current_value - original_spent)/original_spent) * -100,2)}% in total value from purchase:"
    elif original_spent < current_value:
        outputstr += f" is up {round(((current_value - original_spent)/original_spent) * 100,2)}% in total value from purchase:"
    else:
        outputstr += f" is even at 0% change in total value from purchase:"

    for stock in acc['stocks']:
        for chnge in changelst:
            if chnge['ticker'] is stock['ticker']:
                if chnge['original_val'] > chnge['current_val']:
                    outputstr += f"\n{stock['ticker']} x {stock['amount']} is down {round(((chnge['current_val'] - chnge['original_val'])/chnge['original_val']) * -100,2)}% since purchase"
                elif chnge['original_val'] < chnge['current_val']:
                    outputstr += f"\n{stock['ticker']} x {stock['amount']} is up {round(((chnge['current_val'] - chnge['original_val'])/chnge['original_val']) * 100,2)}% since purchase"
                else:
                    outputstr += f"\n{stock['ticker']} x {stock['amount']} hasn't changed"

    await interaction.response.send_message(outputstr)

@tree.command(
    name="buy",
    description="Buy a new stock.",
    guilds=TestGuilds
)
async def buy(interaction:discord.Interaction, ticker:str, amount:int = 1):
    acc = get_account(interaction.user)
    if acc is None:
        acc = create_account(interaction.user)

    try:
        value = yf.Ticker(ticker.upper()).get_info()['currentPrice']
    except:
        await interaction.response.send_message(f"Couldn't find {ticker.upper()} on Yahoo!")
        return
    
    if float(value) * float(amount) > acc['balance']:
        amount = int(acc['balance'] / float(value))

    if amount <= 0:
        await interaction.response.send_message(f"You dont have the ⏣ to buy that or attempted to buy 0")
        return

    acc['balance'] -= float(value) * float(amount)
    has = False
    for stock in acc['stocks']:
        if stock['ticker'] == ticker.upper():
            has = True
            stock['amount'] += amount
            stock['price_at_purchase'].append({"amount":amount, "price":value})
    if has is False:
        acc['stocks'].append({"ticker":ticker.upper(),"amount":amount,"price_at_purchase":[{"amount":amount, "price":value}]})

    update_account(interaction.user, new_acc=acc)
    await interaction.response.send_message(f"You bought {amount} x {ticker.upper()} for ⏣{round(float(value) * float(amount),2)} (⏣{round(value,2)} each)\nYour new balance is ⏣{round(acc['balance'],2)}")

@tree.command(
    name="sell",
    description="Sell a stock.",
    guilds=TestGuilds
)
async def sell(interaction:discord.Interaction, ticker:str, amount:int = 1):
    acc = get_account(interaction.user)
    if acc is None:
        acc = create_account(interaction.user)

    try:
        value = yf.Ticker(ticker.upper()).get_info()['currentPrice']
    except:
        await interaction.response.send_message(f"Couldn't find {ticker.upper()} on Yahoo!")
        return

    has = False
    for stock in acc['stocks']:
        if stock['ticker'] == ticker.upper():
            has = True
            if stock['amount'] >= amount:
                stock['amount'] -= amount
                acc['balance'] += float(value) * float(amount)

                lowest = -1
                amount_left = amount
                while(amount_left > 0):
                    for purchase in stock['price_at_purchase']:
                        if lowest == -1:
                            lowest = purchase['price']
                        elif lowest > purchase['price']:
                            lowest = purchase['price']
                    for purchase in stock['price_at_purchase']:
                        if lowest == purchase['price']:
                            if purchase['amount'] >= amount_left:
                                purchase['amount'] -= amount_left
                                amount_left = 0
                            else:
                                amount_left -= purchase['amount']
                                purchase['amount'] = 0
                            if purchase['amount'] <= 0:
                                stock['price_at_purchase'].remove(purchase)

                if stock['amount'] == 0:
                    acc['stocks'].remove(stock)
            else:
                await interaction.response.send_message(f"You only have {stock['amount']} shares of {ticker.upper()} so the sell cannot complete.")
                return
    if has is False:
        await interaction.response.send_message(f"You do not own any {ticker.upper()}!")
        return
    
    update_account(interaction.user, new_acc=acc)
    await interaction.response.send_message(f"You sold {amount} x {ticker.upper()} for ⏣{round(float(value) * float(amount),2)} (⏣{round(value,2)} each)\nYour new balance is ⏣{round(acc['balance'],2)}")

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

    # if message.content.startswith('<@'):
    #     await message.channel.send(message.author.mention)

client.run(TOKEN, log_handler=None)