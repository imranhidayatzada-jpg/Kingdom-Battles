# Biome Wars
pip install -r requirements.txt
python server.py          # http://localhost:8000  (PORT env var to change)
Player 1: Create room (choose grid size) and share the 4-letter code. Player 2: enter the code and Join.
For play across devices, run it on a host both can reach (same Wi-Fi: open http://<your-LAN-ip>:8000, or deploy to any host that supports WebSockets).
Art: static/img was sliced from your sheet with slice_assets.py (all tiles are perfect squares).
