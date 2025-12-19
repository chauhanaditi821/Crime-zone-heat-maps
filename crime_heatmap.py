"""
Crime Heatmap Visualization for Delhi
Author: Aditi
Date: 2025
"""

import pandas as pd
import folium
from folium.plugins import HeatMap
import os

print("=" * 50)
print("DELHI CRIME HEATMAP GENERATOR")
print("=" * 50)

if not os.path.exists("delhi.csv"):
    print(" ERROR: delhi.csv not found!")
    print("Please make sure delhi.csv is in the same folder as this script.")
    exit()

print("\n Loading data from delhi.csv...")
try:
    data = pd.read_csv("delhi.csv")
    print("✓ Data loaded successfully!")
except Exception as e:
    print(f" Error loading data: {e}")
    exit()

print("\n📊 Initial Data Preview:")
print(data.head())
print(f"\nTotal records: {len(data)}")

print("\n Cleaning data...")
print("\nMissing values per column:")
print(data.isnull().sum())

initial_count = len(data)
data = data.drop_duplicates()
print(f"✓ Removed {initial_count - len(data)} duplicate records")

initial_count = len(data)
data = data.dropna()
print(f"✓ Removed {initial_count - len(data)} records with missing values")

print(f"\nFinal dataset size: {len(data)} records")

region_coords = {
    'South Delhi': [
        [28.5535, 77.2501],
        [28.5435, 77.2601],
        [28.5635, 77.2401],
        [28.5535, 77.2701],
        [28.5735, 77.2501]
    ],
    'North Delhi': [
        [28.7041, 77.1400],
        [28.7141, 77.1500],
        [28.6941, 77.1300],
        [28.7041, 77.1600],
        [28.7241, 77.1400]
    ],
    'West Delhi': [
        [28.6294, 77.0850],
        [28.6394, 77.0950],
        [28.6194, 77.0750],
        [28.6294, 77.1050],
        [28.6494, 77.0850]
    ],
    'East Delhi': [
        [28.6448, 77.2930],
        [28.6548, 77.3030],
        [28.6348, 77.2830],
        [28.6448, 77.3130],
        [28.6648, 77.2930]
    ],
    'Central Delhi': [
        [28.6692, 77.2157],
        [28.6592, 77.2257],
        [28.6792, 77.2057],
        [28.6692, 77.2357],
        [28.6892, 77.2157]
    ],
    'South West Delhi': [
        [28.6061, 77.0394],
        [28.5961, 77.0494],
        [28.6161, 77.0294],
        [28.6061, 77.0594],
        [28.6261, 77.0394]
    ],
    'North West Delhi': [
        [28.7248, 77.1008],
        [28.7148, 77.1108],
        [28.7348, 77.0908],
        [28.7248, 77.1208],
        [28.7448, 77.1008]
    ],
    'North East Delhi': [
        [28.7127, 77.2773],
        [28.7027, 77.2873],
        [28.7227, 77.2673],
        [28.7127, 77.2973],
        [28.7327, 77.2773]
    ],
    'New Delhi': [
        [28.6139, 77.2090],
        [28.6039, 77.2190],
        [28.6239, 77.1990],
        [28.6139, 77.2290],
        [28.6339, 77.2090]
    ],
    'Shahdara': [
        [28.6794, 77.2847],
        [28.6694, 77.2947],
        [28.6894, 77.2747],
        [28.6794, 77.3047],
        [28.6994, 77.2847]
    ]
}


print("\n  Creating enhanced visualization data...")
expanded_data = []

for idx, row in data.iterrows():
    region = row['region'].strip().title()
    if region in region_coords:
        
        coords = region_coords[region]
        cases_per_point = row['cases'] / len(coords)
        
        for coord in coords:
            expanded_data.append({
                'region': region,
                'Latitude': coord[0],
                'Longitude': coord[1],
                'cases': cases_per_point,
                'crime_type': row['crime_type'],
                'year': row['year']
            })

viz_data = pd.DataFrame(expanded_data)
print(f"✓ Created {len(viz_data)} visualization points from {len(data)} records")

print("\n" + "=" * 50)
print("CRIME STATISTICS")
print("=" * 50)

print(f"\n Regions analyzed: {data['region'].nunique()}")
print(f" Total crime cases: {data['cases'].sum()}")

print("\n Cases by Region:")
region_summary = data.groupby('region')['cases'].sum().sort_values(ascending=False)
for region, cases in region_summary.items():
    print(f"  • {region}: {cases} cases")

print("\n Cases by Crime Type:")
crime_summary = data.groupby('crime_type')['cases'].sum().sort_values(ascending=False)
for crime, cases in crime_summary.items():
    print(f"  • {crime}: {cases} cases")

print("\n" + "=" * 50)
print("GENERATING HEATMAP")
print("=" * 50)

delhi_map = folium.Map(
    location=[28.6139, 77.2090],
    zoom_start=11,
    tiles='OpenStreetMap'
)

heat_data = viz_data[['Latitude', 'Longitude', 'cases']].values.tolist()
HeatMap(
    heat_data,
    radius=25,           
    blur=30,            
    max_zoom=15,
    min_opacity=0.3,    
    gradient={
        0.0: '#0000ff',   
        0.3: '#00ffff', 
        0.5: '#00ff00',   
        0.7: '#ffff00',   
        0.85: '#ff8800',  
        1.0: '#ff0000'    
    }
).add_to(delhi_map)

marker_data = data.groupby('region').agg({
    'cases': 'sum',
    'crime_type': lambda x: '<br>• '.join(x.value_counts().head(3).index)
}).reset_index()
region_main_coords = {
    'South Delhi': [28.5535, 77.2501],
    'North Delhi': [28.7041, 77.1400],
    'West Delhi': [28.6294, 77.0850],
    'East Delhi': [28.6448, 77.2930],
    'Central Delhi': [28.6692, 77.2157],
    'South West Delhi': [28.6061, 77.0394],
    'North West Delhi': [28.7248, 77.1008],
    'North East Delhi': [28.7127, 77.2773],
    'New Delhi': [28.6139, 77.2090],
    'Shahdara': [28.6794, 77.2847]
}

for idx, row in marker_data.iterrows():
    region = row['region']
    coord = region_main_coords.get(region)
    
    if coord:
        cases = row['cases']
        if cases > 800:
            color = 'red'
            radius = 15
        elif cases > 600:
            color = 'orange'
            radius = 12
        elif cases > 400:
            color = 'yellow'
            radius = 10
        else:
            color = 'lightblue'
            radius = 8
        
        folium.CircleMarker(
            location=coord,
            radius=radius,
            popup=folium.Popup(
                f"<div style='font-family: Arial; font-size: 14px;'>"
                f"<b style='font-size: 16px; color: #d32f2f;'>{region}</b><br><br>"
                f"<b>Total Cases:</b> {int(cases)}<br><br>"
                f"<b>Top Crime Types:</b><br>• {row['crime_type']}"
                f"</div>",
                max_width=300
            ),
            color='darkred',
            fill=True,
            fillColor=color,
            fillOpacity=0.7,
            weight=3
        ).add_to(delhi_map)

legend_html = '''
<div style="position: fixed; 
            bottom: 50px; left: 50px; width: 250px; 
            background-color: white; 
            border: 3px solid #333; 
            border-radius: 10px;
            z-index: 9999; 
            font-size: 14px; 
            padding: 15px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.3);
            font-family: Arial, sans-serif;">
<p style="margin: 0 0 15px 0; font-size: 16px; font-weight: bold; color: #333;">
Crime Heatmap Legend</p>

<div style="margin: 8px 0;">
    <span style="display: inline-block; width: 30px; height: 15px; 
                 background: linear-gradient(to right, #ff0000, #ff4444); 
                 border: 1px solid #000; margin-right: 10px;"></span>
    <b>High Crime</b> (Dark Red)
</div>

<div style="margin: 8px 0;">
    <span style="display: inline-block; width: 30px; height: 15px; 
                 background: linear-gradient(to right, #ffff00, #ffaa00); 
                 border: 1px solid #000; margin-right: 10px;"></span>
    <b>Medium Crime</b> (Yellow-Orange)
</div>

<div style="margin: 8px 0;">
    <span style="display: inline-block; width: 30px; height: 15px; 
                 background: linear-gradient(to right, #0000ff, #00ffff); 
                 border: 1px solid #000; margin-right: 10px;"></span>
    <b>Low Crime</b> (Blue-Cyan)
</div>

<hr style="margin: 12px 0; border: none; border-top: 1px solid #ccc;">

<p style="margin: 8px 0; font-size: 12px; color: #666;">
 <b>Tip:</b> Click on markers for details<br>
 Zoom in/out to see more areas
</p>
</div>
'''
delhi_map.get_root().html.add_child(folium.Element(legend_html))

title_html = '''
<div style="position: fixed; 
            top: 10px; left: 50%; transform: translateX(-50%);
            background-color: rgba(255, 255, 255, 0.95);
            border: 3px solid #d32f2f;
            border-radius: 10px;
            z-index: 9999;
            padding: 15px 30px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.3);
            font-family: Arial, sans-serif;">
<h2 style="margin: 0; color: #d32f2f; font-size: 24px;">
 Delhi Crime Heatmap Analysis 2023-2025
</h2>
</div>
'''
delhi_map.get_root().html.add_child(folium.Element(title_html))

# Save the map
output_file = "crime_heatmap.html"
delhi_map.save(output_file)

print(f"\n Heatmap created successfully!")
print(f"Saved as: {output_file}")
print(f" Location: {os.path.abspath(output_file)}")

print("\n" + "=" * 50)
print(" To view the map:")
print("   1. Open 'crime_heatmap.html' in your browser")
print("   2. Or run this command: start crime_heatmap.html")
print("=" * 50)

print("\n Process completed successfully!")
print("\n Enhanced Features:")
print("   • Multiple visualization points per region")
print("   • Color-coded gradient (Blue → Yellow → Red)")
print("   • Larger heat radius for better visibility")
print("   • Interactive legend with color bars")
print("   • Region markers with detailed crime info")
print("=" * 50) 