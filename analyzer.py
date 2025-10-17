import os
import pwd
import grp
from datetime import datetime
import mimetypes

def get_file_type(filepath):
    """Guess the file type based on its extension."""
    mimetypes.init()
    type, encoding = mimetypes.guess_type(filepath)
    if type:
        return type
    else:
        return "Unknown"

def analyze_directory(directory, name_starts_with=None, owner=None, modified_after=None, modified_before=None):
    """
    Analyzes files in a directory based on specified criteria.

    Args:
        directory (str): The path to the directory to analyze.
        name_starts_with (str, optional): Filters files whose names start with this string.
        owner (str, optional): Filters files by this owner name.
        modified_after (datetime, optional): Filters files modified after this date.
        modified_before (datetime, optional): Filters files modified before this date.

    Returns:
        list: A list of tuples, where each tuple contains information
              about a file that matches the criteria.
              (name, path, size_kb, owner_name, mod_time_str, file_type)
    """
    results = []
    for root, _, files in os.walk(directory):
        for filename in files:
            filepath = os.path.join(root, filename)
            try:
                stat_info = os.stat(filepath)
            except (FileNotFoundError, PermissionError):
                continue

            # --- Filtering ---
            # Name filter
            if name_starts_with and not filename.startswith(name_starts_with):
                continue

            # Owner filter
            file_owner_uid = stat_info.st_uid
            try:
                file_owner_name = pwd.getpwuid(file_owner_uid).pw_name
            except KeyError:
                file_owner_name = str(file_owner_uid) # Fallback to UID if name not found

            if owner and file_owner_name != owner:
                continue

            # Date filter
            mod_time = datetime.fromtimestamp(stat_info.st_mtime)
            if modified_after and mod_time < modified_after:
                continue
            if modified_before and mod_time > modified_before:
                continue

            # --- Data Collection ---
            size_kb = round(stat_info.st_size / 1024, 2)
            mod_time_str = mod_time.strftime("%Y-%m-%d %H:%M:%S")
            file_type = get_file_type(filepath)

            results.append((filename, filepath, size_kb, file_owner_name, mod_time_str, file_type))

    return results