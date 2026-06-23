# core/fit_interval_editor.py

import os
import pandas as pd

def edit_fit_intervals_cli(filepath: str) -> None:
    """
    Command-line editor for kinetic fit intervals.
    Lets user modify Start1, End1, Start2, Midpoint2, End2 for any Title.
    """
    if not os.path.exists(filepath):
        print(f"[ERROR] File not found: {filepath}")
        return

    df = pd.read_csv(filepath)

    # Ensure required columns exist
    required_columns = ['Start1', 'End1', 'Start2', 'Midpoint2', 'End2']
    for col in required_columns:
        if col not in df.columns:
            df[col] = float('nan')

    while True:
        print("\n=== Available Entries ===")
        for idx, title in enumerate(df['Title']):
            print(f"{idx:>3}: {title}")

        idx_input = input("\nEnter the index to edit (or 'q' to quit): ")
        if idx_input.lower() == 'q':
            break
        if not idx_input.isdigit() or int(idx_input) >= len(df):
            print("⚠️ Invalid index.")
            continue

        idx = int(idx_input)
        print(f"\nEditing row {idx}: {df.loc[idx, 'Title']}")

        for col in required_columns:
            current = df.loc[idx, col]
            new_val = input(f"{col} (current = {current}): ")
            if new_val.strip():  # Non-empty input
                try:
                    df.loc[idx, col] = float(new_val)
                except ValueError:
                    print("⚠️ Invalid number. Skipping update.")

        print("✅ Row updated.\n")

    df.to_csv(filepath, index=False)
    print(f"\n✅ Changes saved to: {filepath}")








# def edit_fit_intervals_for_title(title: str, filepath: str) -> None:
#     """
#     Command-line editor for a single experiment's fit intervals.
#     Skips the title-selection menu and edits only the matching row.
#     """
#     if not os.path.exists(filepath):
#         print(f"[ERROR] File not found: {filepath}")
#         return

#     df = pd.read_csv(filepath)

#     if title not in df['Title'].values:
#         print(f"[ERROR] Title '{title}' not found in {filepath}")
#         return

#     required_columns = ['Start1', 'End1', 'Start2', 'Midpoint2', 'End2']
#     for col in required_columns:
#         if col not in df.columns:
#             df[col] = float('nan')

#     idx = df.index[df['Title'] == title][0]

#     print(f"\nEditing fit intervals for: {title}")
#     for col in required_columns:
#         current = df.loc[idx, col]
#         new_val = input(f"{col} (current = {current}): ")
#         if new_val.strip():
#             try:
#                 df.loc[idx, col] = float(new_val)
#             except ValueError:
#                 print("⚠️ Invalid number. Skipping update.")

#     df.to_csv(filepath, index=False)
#     print(f"\n✅ Changes saved to: {filepath}")








def edit_fit_intervals_for_title(title: str, filepath: str) -> None:
    """
    Command-line editor for a single experiment's fit intervals.
    Adds 'Start3' and 'fit_method' columns if missing.
    Supports 'linear_k1', 'fit_k1_kmod', and 'first_order_k1'.
    """
    import pandas as pd
    import os

    if not os.path.exists(filepath):
        print(f"[ERROR] File not found: {filepath}")
        return

    df = pd.read_csv(filepath)

    if title not in df['Title'].values:
        print(f"[ERROR] Title '{title}' not found in {filepath}")
        return

    required_columns = ['Start1', 'End1', 'Start2', 'Start3', 'End2', 'fit_method']
    #required_columns = ['Start1', 'End1', 'Start2', 'Midpoint2', 'End2', 'Start3', 'fit_method']

    for col in required_columns:
        if col not in df.columns:
            if col == "fit_method":
                df[col] = "linear_k1"
            else:
                df[col] = float('nan')

    idx = df.index[df['Title'] == title][0]

    print(f"\nEditing fit intervals for: {title}")
    for col in required_columns:
        current = df.loc[idx, col]
        if col == "fit_method":
            print(f"{col} (current = {current})")
            print("   1 = linear_k1 (default)")
            print("   2 = fit_k1_kmod")
            print("   3 = first_order_k1")
            choice = input("Select method [1/2/3, leave blank to keep current]: ").strip()
            if choice == "1":
                df.loc[idx, col] = "linear_k1"
            elif choice == "2":
                df.loc[idx, col] = "fit_k1_kmod"
            elif choice == "3":
                df.loc[idx, col] = "first_order_k1"
        else:
            new_val = input(f"{col} (current = {current}): ")
            if new_val.strip():
                try:
                    df.loc[idx, col] = float(new_val)
                except ValueError:
                    print("⚠️ Invalid number. Skipping update.")

    df.to_csv(filepath, index=False)
    print(f"\n✅ Changes saved to: {filepath}")
