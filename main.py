# Module Imports
import os
import tomllib
import shutil
import subprocess
import sys
import glob


def main():
    if not os.path.exists("discordmimic/data"):
        os.makedirs("discordmimic/data")

    if not os.path.exists("discordmimic/data/config.toml"):
        shutil.copy(
            "discordmimic/defaults/config.toml", "discordmimic/data/config.toml"
        )

    if not os.path.exists("discordmimic/data/extensions"):
        os.makedirs("discordmimic/data/extensions")

    if not os.path.exists("discordmimic/data/storage"):
        os.makedirs("discordmimic/data/storage")

    with open("discordmimic/data/config.toml", "rb") as config_file:
        config = tomllib.load(config_file)

    extension_requirements = glob.glob("discordmimic/data/extensions/**/*.txt")
    print("Files Found: ", extension_requirements)
    for requirement in extension_requirements:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", requirement]
        )

    # Import the bot only after the extension requirements are installed.
    # Python keeps the first copy of a module it loads, so importing
    # discordmimic earlier would lock in the image's older shared packages
    # (e.g. typing_extensions) and extensions needing the newer versions
    # would fail to import on a freshly created container.
    from discordmimic import DiscordMimic

    bot = DiscordMimic(config)

    bot.start(os.getenv("DISCORD_TOKEN"))

    # interactions.py logs gateway crashes and returns normally, so the process
    # would exit 0. The bot is never meant to stop, so report it as a failure.
    # os._exit skips waiting on leftover non-daemon threads (e.g. unclosed
    # aiosqlite connections in extensions), which would otherwise hang forever.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(1)


if __name__ == "__main__":
    main()
