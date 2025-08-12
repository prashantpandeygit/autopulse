# car_status_path_map.py
import pandas as pd
import folium
from folium.plugins import AntPath
from datetime import datetime

CSV_FILE = "car_status_data.csv"
OUTPUT_HTML = "car_status_path_map.html"

def create_path_map(csv_file=CSV_FILE, output_html=OUTPUT_HTML):
    df = pd.read_csv(csv_file)
    if df.empty:
        print("No data in CSV.")
        return

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["lat", "lng"])
    df = df.sort_values(by=["car_id", "timestamp"] if "car_id" in df.columns else ["timestamp"])

    car_ids = df["car_id"].unique() if "car_id" in df.columns else [None]

    map_center = [df["lat"].mean(), df["lng"].mean()]
    m = folium.Map(location=map_center, zoom_start=13, control_scale=True)

    for car_id in car_ids:
        if car_id is None:
            group = df.copy()
            label = "car"
        else:
            group = df[df["car_id"] == car_id].sort_values("timestamp")
            label = str(car_id)

        if group.empty:
            continue

        path = list(zip(group["lat"].astype(float), group["lng"].astype(float)))

        AntPath(
            locations=path,
            delay=200,
            dash_array=[10, 20],
            pulse_color="#3b83bd",
            color="#2a9d8f",
            weight=5,
            opacity=0.8
        ).add_to(m)

        start = group.iloc[0]
        folium.Marker(
            location=[float(start["lat"]), float(start["lng"])],
            popup=folium.Popup(f"<b>Start</b><br>Car: {label}<br>{start.get('timestamp', '')}", max_width=300),
            icon=folium.Icon(color="green", icon="play")
        ).add_to(m)

        end = group.iloc[-1]
        folium.Marker(
            location=[float(end["lat"]), float(end["lng"])],
            popup=folium.Popup(f"<b>Latest</b><br>Car: {label}<br>{end.get('timestamp', '')}<br>Status: {end.get('status','')}", max_width=300),
            icon=folium.Icon(color="red", icon="stop")
        ).add_to(m)

        for _, row in group.iterrows():
            status_color = "green" if str(row.get("status", "")).lower() == "moving" else "red"
            folium.CircleMarker(
                location=[float(row["lat"]), float(row["lng"])],
                radius=4,
                fill=True,
                fill_opacity=0.7,
                color=status_color,
                fill_color=status_color,
                popup=f"Car: {label}<br>Time: {row.get('timestamp','')}<br>Status: {row.get('status','')}"
            ).add_to(m)

    folium.LayerControl().add_to(m)
    m.save(output_html)
    print(f"Map saved to {output_html}")

if __name__ == "__main__":
    create_path_map()
