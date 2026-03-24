from dataclasses import dataclass


@dataclass
class KnowledgeDocument:
    id: str
    title: str
    category: str
    content: str


knowledge_base: list[KnowledgeDocument] = [
    KnowledgeDocument(
        id="calibrating-setting-clearing",
        title="Calibrating, Setting, and Clearing Variables",
        category="calibration",
        content="""Calibrating, Setting, and Clearing Variables

To fine-tune your station, you can calibrate most of the weather variables. For example, if your outside temperature seems consistently too high or too low, you can enter an offset to correct the deviation.

Calibrating Temperature And Humidity

You can calibrate inside & outside temperature, inside & outside humidity, as well as any extra temperature/humidity sensor readings you have transmitting to your Vantage Pro2.

1. Select a variable to be calibrated. See "Selecting Weather Variables" on page 20.
2. Press and release 2ND, then press and hold SET.
   After a moment, the variable you've selected begins to blink. Keep holding SET until the Calibration Offset message displays in the ticker.
   The ticker displays the current calibration offset.
3. Press the + and - keys to add or subtract from the temperature offset value.
   Inside and outside temperature are calibrated in 0.1° F or 0.1° C increments, up to a maximum offset of +12.7 (°F or °C) and a minimum offset of -12.8 (°F or °C). The variable will change value and the ticker will show the offset you've entered.
4. Press DONE to exit calibration.""",
    ),
    KnowledgeDocument(
        id="calibrate-wind-direction",
        title="Calibrate Wind Direction Reading",
        category="calibration",
        content="""Calibrate Wind Direction Reading

If the anemometer arm cannot be mounted pointing to true north, use this procedure to correct the wind direction console reading.

1. Check the current direction of the wind vane on the anemometer. Compare it to the wind direction reading on the console.
2. Press WIND as necessary to display the wind direction in degrees.
3. Press and release 2ND, then press and hold SET.
4. The wind direction variable will begin to blink.
5. Continue holding the key until the CAL message appears in the ticker. The ticker displays the current wind direction calibration value.
6. Press the < and > keys to select digits in the anemometer's current reading.
7. Press the + and - keys to add/subtract from the anemometer reading.
8. Repeat steps 6 and 7 until you have entered the offset value from Step 1.
9. Press DONE to exit calibration.""",
    ),
    KnowledgeDocument(
        id="calibrate-barometric-pressure",
        title="Calibrating Barometric Pressure",
        category="calibration",
        content="""Calibrating Barometric Pressure

Before calibrating the barometric pressure, be sure the station is set to the correct elevation. See "Screen 10: Elevation" on page 16 for more information.

1. Press BAR to select barometric pressure.
2. Press and release 2ND, then press and hold SET.
   The pressure variable blinks.
3. Continue holding the key until the ticker reads "set barometer...".
4. Press the < and > keys to select digits in the variable.
5. Press + and - keys to add to or subtract from the digit's value.
6. Press DONE to exit calibration.""",
    ),
    KnowledgeDocument(
        id="setting-weather-variables",
        title="Setting Weather Variables",
        category="settings",
        content="""Setting Weather Variables

You can set values for the following weather variables:

Daily Rain — Sets the daily rain total. Monthly and yearly rain totals are updated.
Monthly Rain — Sets the current months total rain. Does not affect yearly rain total.
Yearly Rain — Sets the current year's rain total.
Daily ET (Evapotranspiration) — Sets the daily ET total. Monthly and yearly ET totals are updated.
Monthly ET — Sets the current month's ET. Does not affect yearly total.
Yearly ET — Sets the current year's total ET.

To set a weather variable's value:

1. Select the variable you wish to change.
2. Press and release 2ND, then press and hold SET. The variable blinks.
3. Keep holding SET until all digits are lit and only one digit is blinking.
4. Press the < or > keys to select digits in the value.
5. Press the + and - keys to add to or subtract from the selected digit.
6. When you are finished, press DONE to exit.""",
    ),
    KnowledgeDocument(
        id="clearing-weather-variables",
        title="Clearing Weather Variables",
        category="settings",
        content="""Clearing Weather Variables

The following weather variables can be cleared:

Barometer — Clears any pressure offset used to calibrate the station, and the elevation entry.
Wind — Clears the wind direction calibration.
Daily rain — Clearing the daily rain value is reflected in the daily rain total, the last 15 minutes of rain, the last three hours of rain sent to the forecast algorithm, the umbrella icon, and the monthly and yearly rain totals. Clear the daily rain total if the station accidentally recorded rain when the ISS was installed.
Monthly rain — Clears the monthly rain total. Does not affect the yearly rain total.
Yearly rain — Clears the yearly rain total.
Daily ET — Clears daily ET and subtracts the old daily ET total from the monthly and yearly ET totals.
Monthly ET — Clears the current monthly ET total. Does not affect the yearly ET total.
Yearly ET — Clears the current yearly ET total.

To clear a single weather variable:

1. Select the weather variable. See "Selecting Weather Variables" on page 20.
2. Press and release 2ND, then press and hold CLEAR.
   The variable you've chosen blinks. Keep holding the key until the value changes to zero or, in the case of the barometer, the raw barometer value. Clearing the barometer value also clears the elevation setting.""",
    ),
    KnowledgeDocument(
        id="clear-all-command",
        title="Clear All Command",
        category="settings",
        content="""Clear All Command

This command clears all stored high and low weather data including monthly and yearly highs and lows and clears alarm settings all at once.

1. Make sure wind speed is showing in the wind compass. If wind direction is showing, press WIND on the console until wind speed appears.
2. Press 2ND then press and hold CLEAR for at least six seconds.
3. Release CLEAR when "CLEARING NOW" displays at the bottom of the console's screen.""",
    ),
]
