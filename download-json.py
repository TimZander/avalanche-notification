from requests import request
import json
from shapely.geometry import Point, Polygon
import datetime
import tkinter as tk
from tkinter import scrolledtext

def load_json_from_url(url, method):
    return json.loads(request(method=method,url=url).text)

def get_json_for_areaId(areaId, url_datetime):
    products = load_json_from_url(url = "https://avalanche.state.co.us/api-proxy/avid?_api_proxy_uri=/products/all?datetime="+url_datetime+"&includeExpired=true", method="GET")
    for product in products:
        #print(product["areaId"])
        if product["areaId"] == areaId:
            #print(product)
            return product

def get_areaId_from_lat_long(lat, long, url_datetime):
    regional_discussions = load_json_from_url(url="https://avalanche.state.co.us/api-proxy/avid?_api_proxy_uri=/products/all/area?productType=regionaldiscussion&datetime="+url_datetime+"&includeExpired=true", method="GET")
    avalanche_forecasts = load_json_from_url(url="https://avalanche.state.co.us/api-proxy/avid?_api_proxy_uri=/products/all/area?productType=avalancheforecast&datetime="+url_datetime+"&includeExpired=true", method="GET")
    areas = []
    for avalanche_forecast in avalanche_forecasts["features"]:
        polygon_coordinates = avalanche_forecast["geometry"]["coordinates"]
        poly = Polygon(polygon_coordinates[0][0])
        point = Point(long, lat)
        if point.within(poly):
            areas.append(avalanche_forecast["id"])
    for regional_discussion in regional_discussions["features"]:
        polygon_coordinates = regional_discussion["geometry"]["coordinates"]
        for coordinate_set in polygon_coordinates:
            poly = Polygon(coordinate_set[0])
            point = Point(long, lat)
            if point.within(poly):
                areas.append(regional_discussion["id"])
    return areas

def format_avalancheforecast(product):
    output = product["forecaster"] + "\n"
    for summary in product["avalancheSummary"]["days"]:
        output += "date: " + summary["date"] + "\n"
        output += "summary: " + summary["content"] + "\n"
    return output

def format_regionaldiscussion(product):
    output = product["forecaster"] + "\n"
    output += product["message"] + "\n"
    return output

def format_product(product):
    output = product["title"] + "\n"
    output += product["type"] + "\n"
    output += 'Expires: ' + product["expiryDateTime"] + "\n"
    if product["type"] == "avalancheforecast":
        output += format_avalancheforecast(product)
    if product["type"] == "regionaldiscussion":
        output += format_regionaldiscussion(product)
    return output

class AvalancheForecastApp:
    def __init__(self, master):
        self.master = master
        master.title("Avalanche Forecast")
        master.geometry("800x600")

        # Default coordinates (can be modified)
        self.lat = 39.49460789109591
        self.long = -106.04589843749999

        # Create button
        self.fetch_button = tk.Button(
            master,
            text="Get Avalanche Forecasts",
            command=self.fetch_forecasts,
            font=("Arial", 14),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=10
        )
        self.fetch_button.pack(pady=20)

        # Create text area with scrollbar
        self.text_area = scrolledtext.ScrolledText(
            master,
            wrap=tk.WORD,
            width=90,
            height=30,
            font=("Arial", 10)
        )
        self.text_area.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)

        # Status label
        self.status_label = tk.Label(master, text="Click the button to fetch forecasts", font=("Arial", 10))
        self.status_label.pack(pady=5)

    def fetch_forecasts(self):
        # Clear previous text
        self.text_area.delete(1.0, tk.END)
        self.status_label.config(text="Fetching forecasts...")
        self.master.update()

        try:
            # Get current datetime for API call
            url_datetime = datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S.000Z')

            # Fetch area IDs
            areaIds = get_areaId_from_lat_long(
                lat=self.lat,
                long=self.long,
                url_datetime=url_datetime
            )

            # Fetch and display products
            output = f"Fetched at: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            output += f"Location: Lat {self.lat}, Long {self.long}\n"
            output += "="*80 + "\n\n"

            for areaId in areaIds:
                product = get_json_for_areaId(areaId=areaId, url_datetime=url_datetime)
                if product:
                    output += format_product(product=product)
                    output += "\n" + "="*80 + "\n\n"

            self.text_area.insert(1.0, output)
            self.status_label.config(text=f"Successfully fetched {len(areaIds)} forecast(s)")
        except Exception as e:
            self.text_area.insert(1.0, f"Error: {str(e)}")
            self.status_label.config(text="Error fetching forecasts")

# Create and run the GUI
if __name__ == "__main__":
    root = tk.Tk()
    app = AvalancheForecastApp(root)
    root.mainloop()