from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = PROJECT_ROOT / "dataset"

OLD_DATASET = (
    DATASET_DIR /
    "Viber_Scam_Dataset_Final_300_Ready_for_ML.csv"
)

NEW_DATASET = (
    DATASET_DIR /
    "Viber_Scam_Dataset_600_Final.csv"
)

OUTPUT_DATASET = (
    DATASET_DIR /
    "Viber_Scam_Dataset_Combined_Clean.csv"
)


# Load datasets
old_df = pd.read_csv(OLD_DATASET)
new_df = pd.read_csv(NEW_DATASET)

required_columns = {"text", "label", "category"}

for name, dataframe in [
    ("Old dataset", old_df),
    ("New dataset", new_df),
]:
    missing_columns = required_columns - set(dataframe.columns)

    if missing_columns:
        raise ValueError(
            f"{name} is missing columns: {missing_columns}"
        )


# Combine
df = pd.concat(
    [old_df, new_df],
    ignore_index=True
)


# Clean text and category
df["text"] = df["text"].astype(str).str.strip()
df["category"] = df["category"].astype(str).str.strip()
df["label"] = pd.to_numeric(df["label"], errors="raise").astype(int)


# Remove empty messages
df = df[df["text"] != ""].copy()


# Check valid labels
invalid_labels = df[~df["label"].isin([0, 1])]

if not invalid_labels.empty:
    raise ValueError(
        "Labels must contain only 0 and 1."
    )


# Check identical messages with conflicting labels
label_conflicts = (
    df.groupby("text")["label"].nunique()
)

label_conflicts = label_conflicts[
    label_conflicts > 1
]

if not label_conflicts.empty:
    raise ValueError(
        "Some identical messages have conflicting labels:\n"
        + "\n".join(label_conflicts.index.tolist())
    )


# Remove duplicated messages
rows_before = len(df)

df = df.drop_duplicates(
    subset=["text"],
    keep="first"
).reset_index(drop=True)

rows_after = len(df)


# Shuffle for storage only
df = df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)


# Save
df.to_csv(
    OUTPUT_DATASET,
    index=False,
    encoding="utf-8-sig"
)


print("Old rows:", len(old_df))
print("New rows:", len(new_df))
print("Combined rows before cleaning:", rows_before)
print("Duplicate messages removed:", rows_before - rows_after)
print("Final unique messages:", rows_after)

print("\nLabel distribution:")
print(df["label"].value_counts().sort_index())

print("\nCategory distribution:")
print(df["category"].value_counts())

print("\nSaved to:")
print(OUTPUT_DATASET)