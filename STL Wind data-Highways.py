#!/usr/bin/env python
# coding: utf-8

# In[1]:

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Load data
df = pd.read_csv(r"C:\Users\sathw\OneDrive\Documents\Projects Sathwika\merged_wind_data.csv")

# Quick check
print(df.head())
print(df.info())


# In[2]:


# Keep only required columns
df = df[["STATION", "NAME", "LATITUDE", "LONGITUDE", "DATE", "AWND", "WDF2"]].copy()

# Convert types
df["DATE"] = pd.to_datetime(df["DATE"])
df["AWND"] = pd.to_numeric(df["AWND"], errors="coerce")
df["WDF2"] = pd.to_numeric(df["WDF2"], errors="coerce")

# Remove missing values
df = df.dropna(subset=["AWND", "WDF2"])

# Keep valid wind direction
df = df[(df["WDF2"] >= 0) & (df["WDF2"] <= 360)]

print("Cleaned Shape:", df.shape)
print(df.head())


# In[3]:


station_summary = df.groupby("NAME").agg(
    avg_wind_speed=("AWND", "mean"),
    max_wind_speed=("AWND", "max"),
    min_wind_speed=("AWND", "min"),
    std_wind_speed=("AWND", "std"),
    avg_wind_direction=("WDF2", "mean"),
    records=("AWND", "count")
).reset_index()

print(station_summary)


# In[8]:


# Create short station names
name_map = {
    "CAHOKIA ST LOUIS DOWNTOWN AIRPORT, IL US": "Cahokia",
    "ST LOUIS LAMBERT INTERNATIONAL AIRPORT, MO US": "Lambert",
    "ST LOUIS SPIRIT OF ST LOUIS AIRPORT, MO US": "Spirit"
}

station_summary["short_name"] = station_summary["NAME"].map(name_map)


# In[19]:


# Comparison of Average vs Maximum Wind Speed Across Stations

import matplotlib.pyplot as plt

x = np.arange(len(station_summary))
w = 0.35

fig, ax = plt.subplots(figsize=(6,3.5))

b1 = ax.bar(x - w/2, station_summary["avg_wind_speed"], w, label="Avg")
b2 = ax.bar(x + w/2, station_summary["max_wind_speed"], w, label="Max")

ax.set_xticks(x)
ax.set_xticklabels(station_summary["short_name"])
ax.set_title("Avg vs Max Wind Speed by Station")
ax.set_ylabel("Wind Speed (knots)")
ax.spines[['top','right']].set_visible(False)

# Add values
for bars in (b1, b2):
    ax.bar_label(bars, fmt='%.1f', fontsize=8)

# legend outside
ax.legend(loc='center left', bbox_to_anchor=(1, 0.5), frameon=False)

plt.tight_layout()
plt.show()


# In[22]:


df["month"] = df["DATE"].dt.to_period("M").astype(str)

monthly_summary = df.groupby(["month", "NAME"])["AWND"].mean().reset_index()
monthly_summary["short_name"] = monthly_summary["NAME"].map(name_map)

plt.figure(figsize=(7,5))

for station in monthly_summary["short_name"].unique():
    subset = monthly_summary[monthly_summary["short_name"] == station]
    plt.plot(subset["month"], subset["AWND"], marker="o", label=station)

plt.xticks(rotation=45)
plt.xlabel("Month")
plt.ylabel("Avg Wind Speed")
plt.title("Monthly Average Wind Speed by Station")
plt.legend()
plt.tight_layout()
plt.show()


# In[25]:


def direction_bin(deg):
    if deg >= 337.5 or deg < 22.5:
        return "N"
    elif deg < 67.5:
        return "NE"
    elif deg < 112.5:
        return "E"
    elif deg < 157.5:
        return "SE"
    elif deg < 202.5:
        return "S"
    elif deg < 247.5:
        return "SW"
    elif deg < 292.5:
        return "W"
    else:
        return "NW"

df["dir_bin"] = df["WDF2"].apply(direction_bin)

dir_summary = df.groupby(["NAME", "dir_bin"]).size().reset_index(name="count")
dir_summary["short_name"] = dir_summary["NAME"].map(name_map)

import pandas as pd

dir_pivot = dir_summary.pivot(index="dir_bin", columns="short_name", values="count").fillna(0)

dir_pivot.plot(kind="bar", figsize=(7,4))
plt.xlabel("Wind Direction")
plt.ylabel("Count")
plt.title("Wind Direction Distribution by Station")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()


# In[ ]:




