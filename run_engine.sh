#!/bin/bash
# Script to run the 3D game engine with virtual display

# Set up virtual display
export DISPLAY=:99
Xvfb :99 -screen 0 1024x768x24 &
XVFB_PID=$!

# Wait for X server to start
sleep 3

# Run the game engine
python main.py

# Clean up
kill $XVFB_PID 2>/dev/null