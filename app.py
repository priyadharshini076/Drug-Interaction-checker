# import pandas as pd

# # Load dataset
# df = pd.read_csv('medicine_dataset.csv')

# # # Display first 5 rows - for debugging, remove or comment out in app.py
# # print(df.head())

# # # Check columns and data types (optional)
# # print(df.info())

# # # Check for missing values (optional)
# # print(df.isnull().sum())

# # # Get basic stats (optional)
# # print(df.describe())

# # Function to gather substitutes from columns substitute0 to substitute4
# def gather_substitutes(row):
#     substitutes = []
#     for i in range(5):  # substitute0 to substitute4
#         val = row.get(f'substitute{i}')
#         if pd.notna(val):
#             substitutes.append(val.lower().strip())
#     return substitutes

# df['all_substitutes'] = df.apply(gather_substitutes, axis=1)

# # Normalize drug names for consistent searching
# df['name'] = df['name'].str.lower().str.strip()

# # Function to gather side effects from sideEffect0 to sideEffect41
# def gather_side_effects(row):
#     effects = []
#     for i in range(42):  # sideEffect0 to sideEffect41
#         val = row.get(f'sideEffect{i}')
#         if pd.notna(val):
#             effects.append(val.lower().strip())
#     return effects

# df['all_side_effects'] = df.apply(gather_side_effects, axis=1)

# # Create dict for fast lookup: drug name -> side effects
# side_effects_dict = pd.Series(df.all_side_effects.values, index=df.name).to_dict()

# # Function to gather uses from use0 to use4
# def gather_uses(row):
#     uses = []
#     for i in range(5):  # use0 to use4
#         val = row.get(f'use{i}')
#         if pd.notna(val):
#             uses.append(val.lower().strip())
#     return uses

# df['all_uses'] = df.apply(gather_uses, axis=1)

# # Create dict for fast lookup: drug name -> uses
# use_dict = pd.Series(df.all_uses.values, index=df.name).to_dict()

# # Create dict for substitutes if not already created
# substitute_dict = pd.Series(df.all_substitutes.values, index=df.name).to_dict()

# from difflib import get_close_matches
# from collections import Counter

# # Assuming these dictionaries exist from your previous steps:
# # substitute_dict, side_effects_dict, use_dict

# # 1. Fuzzy match drug names to dataset keys
# def match_drug_name(drug_name, all_drugs):
#     drug_name = drug_name.lower().strip()
#     if drug_name in all_drugs:
#         return drug_name
#     matches = get_close_matches(drug_name, all_drugs, n=1, cutoff=0.6)
#     return matches[0] if matches else None

# # 2. Search drugs by use case or symptom keyword (from use_dict and side_effects_dict)
# def search_drugs_by_keyword(keyword):
#     keyword = keyword.lower().strip()
#     matched_drugs = []
#     for drug, uses in use_dict.items():
#         if any(keyword in use for use in uses):
#             matched_drugs.append(drug)
#     for drug, effects in side_effects_dict.items():
#         if any(keyword in effect for effect in effects) and drug not in matched_drugs:
#             matched_drugs.append(drug)
#     return matched_drugs

# # 3. Personalized profile: input drug list, get combined info and risk scoring
# def get_personalized_profile(user_drugs):
#     all_drugs = set(use_dict.keys())
#     matched_drugs = []
#     for d in user_drugs:
#         matched = match_drug_name(d, all_drugs)
#         if matched:
#             matched_drugs.append(matched)
    
#     # Gather combined substitutes, side effects, uses
#     combined_substitutes = set()
#     combined_side_effects = []
#     combined_uses = set()
#     for d in matched_drugs:
#         combined_substitutes.update(substitute_dict.get(d, []))
#         combined_side_effects.extend(side_effects_dict.get(d, []))
#         combined_uses.update(use_dict.get(d, []))
    
#     # Risk score: count overlapping side effects among drugs (the more overlap, higher risk)
#     side_effect_counts = Counter(combined_side_effects)
#     overlapping_side_effects = {se: count for se, count in side_effect_counts.items() if count > 1}
#     risk_score = sum(overlapping_side_effects.values())

#     return {
#         "matched_drugs": matched_drugs,
#         "combined_substitutes": list(combined_substitutes),
#         "combined_side_effects": list(set(combined_side_effects)),
#         "combined_uses": list(combined_uses),
#         "overlapping_side_effects": overlapping_side_effects,
#         "interaction_risk_score": risk_score
#     }

# # Example usage:

# # Searching drugs by keyword:
# keyword = "pain"
# drugs_for_pain = search_drugs_by_keyword(keyword)
# print(f"Drugs related to '{keyword}':", drugs_for_pain)

# # User profile drug list
# user_drugs = ["augmentin 625 duo tablet", "ibuprofen", "metformin"]
# profile = get_personalized_profile(user_drugs)
# print("Personalized Drug Profile:")
# for k, v in profile.items():
#     print(f"{k}: {v}")
import pandas as pd
from difflib import get_close_matches
from collections import Counter
import streamlit as st

# --- Load Dataset ---
@st.cache_data
def load_data():
    df = pd.read_csv('medicine_dataset.csv')
    df['name'] = df['name'].str.lower().str.strip()
    return df

df = load_data()

# --- Data Processing Functions ---

def gather_substitutes(row):
    substitutes = []
    for i in range(5):
        val = row.get(f'substitute{i}')
        if pd.notna(val):
            substitutes.append(val.lower().strip())
    return substitutes

def gather_side_effects(row):
    effects = []
    for i in range(42):
        val = row.get(f'sideEffect{i}')
        if pd.notna(val):
            effects.append(val.lower().strip())
    return effects

def gather_uses(row):
    uses = []
    for i in range(5):
        val = row.get(f'use{i}')
        if pd.notna(val):
            uses.append(val.lower().strip())
    return uses

# Apply gathering functions to df
df['all_substitutes'] = df.apply(gather_substitutes, axis=1)
df['all_side_effects'] = df.apply(gather_side_effects, axis=1)
df['all_uses'] = df.apply(gather_uses, axis=1)

# Create lookup dictionaries
substitute_dict = pd.Series(df.all_substitutes.values, index=df.name).to_dict()
side_effects_dict = pd.Series(df.all_side_effects.values, index=df.name).to_dict()
use_dict = pd.Series(df.all_uses.values, index=df.name).to_dict()

# --- Core Logic Functions ---

def match_drug_name(drug_name, all_drugs):
    drug_name = drug_name.lower().strip()
    if drug_name in all_drugs:
        return drug_name
    matches = get_close_matches(drug_name, all_drugs, n=1, cutoff=0.6)
    return matches[0] if matches else None

def search_drugs_by_keyword(keyword):
    keyword = keyword.lower().strip()
    matched_drugs = []
    for drug, uses in use_dict.items():
        if any(keyword in use for use in uses):
            matched_drugs.append(drug)
    for drug, effects in side_effects_dict.items():
        if any(keyword in effect for effect in effects) and drug not in matched_drugs:
            matched_drugs.append(drug)
    return matched_drugs

def get_personalized_profile(user_drugs):
    all_drugs = set(use_dict.keys())
    matched_drugs = []
    for d in user_drugs:
        matched = match_drug_name(d, all_drugs)
        if matched:
            matched_drugs.append(matched)

    combined_substitutes = set()
    combined_side_effects = []
    combined_uses = set()
    for d in matched_drugs:
        combined_substitutes.update(substitute_dict.get(d, []))
        combined_side_effects.extend(side_effects_dict.get(d, []))
        combined_uses.update(use_dict.get(d, []))

    side_effect_counts = Counter(combined_side_effects)
    overlapping_side_effects = {se: count for se, count in side_effect_counts.items() if count > 1}
    risk_score = sum(overlapping_side_effects.values())

    return {
        "matched_drugs": matched_drugs,
        "combined_substitutes": list(combined_substitutes),
        "combined_side_effects": list(set(combined_side_effects)),
        "combined_uses": list(combined_uses),
        "overlapping_side_effects": overlapping_side_effects,
        "interaction_risk_score": risk_score
    }

# --- Streamlit UI ---

st.title("Drug Interaction Checker Dashboard")

user_input = st.text_input("Enter drug names separated by commas:")

if user_input:
    user_drugs = [d.strip() for d in user_input.split(",") if d.strip()]
    profile = get_personalized_profile(user_drugs)

    st.subheader("Matched Drugs:")
    st.write(profile["matched_drugs"])

    st.subheader("Combined Uses:")
    st.write(profile["combined_uses"])

    st.subheader("Combined Side Effects:")
    st.write(profile["combined_side_effects"])

    st.subheader("Substitutes:")
    st.write(profile["combined_substitutes"])

    st.subheader("Overlapping Side Effects (Interaction Risk):")
    if profile["overlapping_side_effects"]:
        for se, count in profile["overlapping_side_effects"].items():
            st.write(f"{se} (shared by {count} drugs)")
    else:
        st.write("No overlapping side effects found.")

    st.subheader("Interaction Risk Score")
    st.write(profile["interaction_risk_score"])
else:
    st.info("Please enter one or more drug names to see the interaction profile.")
