@echo off
echo Membuka FSM Simulator di Browser...
start "" "http://localhost:8090"
python -m http.server 8090 --bind 127.0.0.1
