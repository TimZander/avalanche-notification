# avalanche-notification

Work on downloading and processing Avalanche Forecasts. Initial work with CAIC https://avalanche.state.co.us/ and may branch out later.

## Features

- GUI application with a button to fetch avalanche forecasts on demand
- Displays forecasts for a specific location (latitude/longitude)
- Shows both avalanche forecasts and regional discussions
- Automatically fetches the latest data when the button is clicked

## Requirements

- Python 3.x
- tkinter (usually comes with Python, but on some Linux systems needs: `sudo apt-get install python3-tk`)
- requests
- shapely

## Usage

Run the application:

```bash
python3 download-json.py
```

Click the "Get Avalanche Forecasts" button to fetch the latest forecasts for the configured location.

## Configuration

The default location is set to coordinates in Colorado (lat: 39.49460789109591, long: -106.04589843749999). You can modify these values in the `AvalancheForecastApp.__init__()` method.
