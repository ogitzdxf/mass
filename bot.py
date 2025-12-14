import discord
from discord import app_commands
from discord.ext import commands

# ---------------- INTENTS ----------------
intents = discord.Intents.default()
intents.members = True  # Required to see members

bot = commands.Bot(command_prefix="!", intents=intents)

# ---------------- BOT READY ----------------
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    await bot.change_presence(activity=discord.Game(name="Created by Rawrage.dxf"))
    await bot.tree.sync()

# ---------------- MASS KICK VIEW ----------------
class MassKickView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=120)
        self.selected_users = []

    # Scrollable user selector
    @discord.ui.user_select(
        placeholder="Select users to kick (scrollable list)",
        min_values=1,
        max_values=25
    )
    async def select_users(self, interaction: discord.Interaction, select: discord.ui.UserSelect):
        self.selected_users = select.values
        await interaction.response.send_message(
            f"Selected **{len(self.selected_users)}** users.",
            ephemeral=True
        )

    # Kick selected users
    @discord.ui.button(label="Kick Selected Users", style=discord.ButtonStyle.danger)
    async def kick_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.kick_members:
            await interaction.response.send_message(
                "❌ You don't have permission to kick members.\n*Created by Rawrage.dxf*",
                ephemeral=True
            )
            return

        kicked = []
        failed = []

        for user in self.selected_users:
            member = interaction.guild.get_member(user.id)
            if member:
                try:
                    await member.kick(reason=f"Mass kick by {interaction.user}")
                    kicked.append(member.name)
                except Exception:
                    failed.append(member.name)

        embed = discord.Embed(
            title="Mass Kick Result",
            color=discord.Color.red(),
            description="Created by Rawrage.dxf"
        )
        embed.add_field(name="✅ Kicked Users", value="\n".join(kicked) if kicked else "None", inline=False)
        embed.add_field(name="❌ Failed", value="\n".join(failed) if failed else "None", inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)
        self.stop()

# ---------------- SLASH COMMAND ----------------
@bot.tree.command(
    name="masskick",
    description="Kick multiple users using a scrollable selector"
)
@app_commands.checks.has_permissions(kick_members=True)
async def masskick(interaction: discord.Interaction):
    embed = discord.Embed(
        title="Mass Kick Panel",
        description="Select users from the list below and click **Kick Selected Users**.\n*Created by Rawrage.dxf*",
        color=discord.Color.orange()
    )
    await interaction.response.send_message(embed=embed, view=MassKickView(), ephemeral=True)

# ---------------- ERROR HANDLING ----------------
@masskick.error
async def masskick_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.MissingPermissions):
        await interaction.response.send_message(
            "❌ You need **Kick Members** permission.\n*Created by Rawrage.dxf*",
            ephemeral=True
        )

# ---------------- RUN BOT ----------------
bot.run("YOUR_BOT_TOKEN_HERE")  # <-- Paste your token here
