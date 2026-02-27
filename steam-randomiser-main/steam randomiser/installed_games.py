import os
import re
import random
import sys
import tkinter as tk

def installed_games_button(parent, command_function):
    button = tk.Button(parent, text="Installed Games", command=command_function)
    button.pack(pady=10, padx=10)
    return button

def get_steam_library_folders():
    library_folders = []

    if sys.platform == "win32":
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
            steam_path, _ = winreg.QueryValueEx(key, "SteamPath")
            winreg.CloseKey(key)
            steamapps_path = os.path.join(steam_path, "steamapps")
            library_folders.append(steamapps_path)
        except Exception as e:
            print("Could not read Steam path from registry:", e)
            # fallback default
            steamapps_path = r"C:\Program Files (x86)\Steam\steamapps"
            library_folders.append(steamapps_path)

    elif sys.platform == "darwin":
        steamapps_path = os.path.expanduser("~/Library/Application Support/Steam/steamapps")
        library_folders.append(steamapps_path)

    else:
        steamapps_path = os.path.expanduser("~/.local/share/Steam/steamapps")
        library_folders.append(steamapps_path)

    # Now check for additional library folders
    all_libraries = []

    for steamapps in library_folders:
        if os.path.exists(steamapps):
            all_libraries.append(steamapps)

            libraryfolders_vdf = os.path.join(steamapps, "libraryfolders.vdf")
            if os.path.exists(libraryfolders_vdf):
                with open(libraryfolders_vdf, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    paths = re.findall(r'"path"\s+"([^"]+)"', content)
                    for path in paths:
                        path = path.replace("\\\\", "\\")
                        new_path = os.path.join(path, "steamapps")
                        if os.path.exists(new_path) and new_path not in all_libraries:
                            all_libraries.append(new_path)

    print("Detected Steam libraries:", all_libraries)  # DEBUG
    return all_libraries

def get_installed_games():
    library_folders = get_steam_library_folders()
    installed_games = []

    for lib in library_folders:
        # Look for appmanifest_*.acf files (they indicate installed games)
        for file in os.listdir(lib):
            if file.startswith("appmanifest_") and file.endswith(".acf"):
                with open(os.path.join(lib, file), 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Extract Name and AppID
                    name_match = re.search(r'"name"\s+"([^"]+)"', content)
                    if name_match:
                        installed_games.append(name_match.group(1))

    return installed_games

def main():
    print("Scanning for installed Steam games...")
    games = get_installed_games()
    
    if not games:
        print("No installed games found. Is Steam installed?")
        return

    print(f"Found {len(games)} installed games.")
    print("-" * 30)
    print("Randomly selected game:", random.choice(games))
    print("-" * 30)

if __name__ == "__main__":
    main()
