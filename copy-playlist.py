#!/usr/bin/env python3
#
# Description:  Simple script to copy an existing Plex music playlist from a home user to the admin account.
# Author:       anon28410
# Requires:
#       - python >=3.9
#       - pip >=3.x
#       - plexapi >=4.x
#       - plex >=4.x
#
# Usage: python3 copy-playlist.py

import sys
from plexapi.server import PlexServer

baseurl = 'http://LOCALIP:32400'
plexAdminToken = 'ADMINTOKEN'

def prompt_selection(items, prompt_text, format_item):
    """Display a numbered list of items and return the user's chosen item."""
    for idx, item in enumerate(items, start=1):
        print(f"  {idx}. {format_item(item)}")

    while True:
        try:
            choice = input(f"\n{prompt_text} (1-{len(items)}, or 'q' to quit): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nCancelled.")
            sys.exit(0)

        if choice.lower() in ('q', 'quit', 'exit'):
            print("Cancelled.")
            sys.exit(0)

        if choice.isdigit():
            index = int(choice)
            if 1 <= index <= len(items):
                return items[index - 1]

        print(f"Invalid selection. Please enter a number between 1 and {len(items)}.")


def format_user(user):
    """Format a MyPlexUser entry for display."""
    label = user.title or user.username or str(user.id)
    details = []
    if user.username and user.username != label:
        details.append(user.username)
    if getattr(user, 'home', False):
        details.append("Home")
    return f"{label} ({', '.join(details)})" if details else label


def format_playlist(playlist):
    """Format a Playlist entry for display."""
    item_count = getattr(playlist, 'leafCount', None)
    playlist_type = getattr(playlist, 'playlistType', 'unknown')
    if item_count is not None:
        return f"{playlist.title} [{playlist_type}, {item_count} items]"
    return f"{playlist.title} [{playlist_type}]"


def main():
    print(f"Connecting to Plex server at {baseurl}...")
    plex_admin = PlexServer(baseurl, plexAdminToken)
    account = plex_admin.myPlexAccount()
    admin_name = account.title or account.username or "Admin"

    users = account.users()
    if not users:
        print("No other user profiles found on this Plex account.")
        return

    print(f"\nAvailable source user profiles (copying to admin: {admin_name}):")
    source_user = prompt_selection(
        users,
        "Select source user profile",
        format_user,
    )
    source_name = source_user.title or source_user.username or str(source_user.id)

    print(f"\nSwitching to user '{source_name}'...")
    source_plex = plex_admin.switchUser(source_user)

    playlists = source_plex.playlists()
    if not playlists:
        print(f"No playlists found for user '{source_name}'.")
        return

    print(f"\nPlaylists for '{source_name}':")
    selected_playlist = prompt_selection(
        playlists,
        "Select playlist to copy",
        format_playlist,
    )

    items = selected_playlist.items()
    if not items:
        print(f"Playlist '{selected_playlist.title}' is empty and cannot be copied.")
        return

    print(f"\nCopying '{selected_playlist.title}' ({len(items)} items) from '{source_name}' to '{admin_name}'...")
    plex_admin.createPlaylist(title=selected_playlist.title, items=items)
    print(f"Playlist '{selected_playlist.title}' copied to admin user '{admin_name}'.")


if __name__ == "__main__":
    main()
    print("Done")
