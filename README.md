This is a multi-agent tourism chatbot used to get suggestions on tourist places that can be visited in a city , and to know current temperature and raining probability. 
The main logic is orchestrated by the TourismOrchestrator class (in parent_agent.py), which parses user queries to dtermine intent - weather the user wants weather info , places to visit , or both . It uses two specialized agents : 
(a) WeatherAgent (in weather_agent.py) for weather data 
(b) PlacesAgent (in places_agent.py) for tourist attractions .

Location queries are geocoded using open APIs ( OpenStreetMap , Photon ) via uitiliy functions in utils.py . Weather data is fetched from Overpass (OpenStreetMap) and Wikipedia APIs . The orchestrator combines these results and returns a summary to user .

The UI is built using gradio (python package) app.py , this is a chat interface that interacts with the orchestrator , showing a greeting on startup and handling user messages . The design is modular , stateless , and leverages open data sources for global coverage without API keys .

Key decisions made :
(a) Structuring the code base into modular codes for easier navigation and bug fixing
(b) Using gradio for interface , for an interactive experience and easy huggingface compatibility

