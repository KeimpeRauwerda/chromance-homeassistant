# Chromance for Home Assistant
A Chromance LED wall that follows music, as a Home Assistant device: the wall as a light (on, brightness,
effect), music effect, following the music, palette, Kick mode, what is showing and the tempo.

It works with Pulsewire, a service on a Windows PC that hears the music and drives the wall. Pulsewire is
not public, so the integration is of little use without it.

## With the board
A board that runs the Chromance firmware (not WLED) can also be controlled directly. Enter its address and
password under Settings, Devices & services, Chromance, Configure. These then go to the board, with or
without the PC:

- **Wall**: on/off, brightness, and the effect that shows without music (with a plain warm white)
- **Music effect**: what shows while music plays
- **Follow the music**: on swaps between the two by itself, off stays calm
- Kick mode and the microphone sensitivity

A running Pulsewire takes these over. Palette, what is showing and the tempo come from Pulsewire. Choose
your Spotify media player too, and without the PC the wall only follows the music while Spotify plays.
Home Assistant has to be on the same network as the board. The connection to the board is plain HTTP, so
its password crosses your home network unencrypted.

## Install
1. In HACS, add this repository as a custom repository of the type Integration, download it and restart
   Home Assistant.
2. Settings, Devices & services, Add integration, Chromance. Enter the code that Pulsewire shows.
3. In Pulsewire, enter Home Assistant's address and connect.

## What can reach what
Pulsewire connects to Home Assistant; it listens for nothing on the network. Both sides prove they know the
code without sending it. Through Pulsewire, Home Assistant can only change mode, on/off, brightness, effect,
palette and Kick mode. Connections that come through a proxy or a web page are refused.

With a board set up, Home Assistant also connects to it and changes only what is listed above, and tells
it whether Spotify plays. The password is sent only when changing something, and only after the address
has answered as the Chromance firmware.
