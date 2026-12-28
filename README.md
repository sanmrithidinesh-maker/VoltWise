# Voltwise

An EV battery intelligence dashboard with vehicle profiles, health trends, charging history, temperature and energy charts, risk indicators, and a battery assistant.

## Run locally

Install Python 3.10 or newer. In this folder run:

    python server.py

Open http://127.0.0.1:8000 in your browser. No third-party packages are required. You can also open index.html directly for the offline demo.

## Enable the AI assistant

Set OPENAI_API_KEY in your environment before starting the server. In PowerShell:

    $env:OPENAI_API_KEY = "your-api-key"
    python server.py

Optionally set OPENAI_MODEL to an available model ID. The default is gpt-4.1-mini. The server sends the question and selected vehicle data to OpenAI when you ask a question. API usage may incur charges. Without a key, the assistant uses local predefined responses.

## Import data

Select Vehicle settings, set the nominal battery capacity, then import a CSV. Download the template on that page for the required columns. Supply 2–500 observations with ISO dates, measured capacity in kWh, temperature in Celsius, energy used in kWh, distance in km, charge type (AC or DC fast), charging energy in kWh, and starting and ending charge percentages.

Health is the latest measured capacity divided by nominal capacity. Temperature is the mean of readings, consumption is total energy divided by total distance, and DC share is the proportion of DC sessions. The dashboard stores profiles in browser storage. Saving a manually edited profile replaces its imported telemetry with simulated trends. Export charging sessions from the Charging page.

The Issue predictions page includes a 30-day linear health projection when readings span at least seven days. The downloadable template contains example observations spanning eleven days.

## Checks

Run `node test_analytics.js` to check the core calculations. Run `python verify.py` to check JavaScript syntax and the local HTTP server. Node is optional for running the website itself.

## Limitations

Default vehicle data is simulated. Risk indicators use illustrative thresholds and do not provide validated failure predictions. Battery condition and safe charging practices depend on the vehicle and manufacturer guidance. The local server is intended for demonstration and development.
