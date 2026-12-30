# Chromance for Home Assistant
A Chromance LED wall that follows music, as a Home Assistant device: the wall as a light (on, brightness,
effect), mode, palette, Kick mode, what is showing and the tempo.

It works with Pulsewire, a service on a Windows PC that hears the music and drives the wall. Pulsewire is
not public, so the integration is of little use without it.

## Install
1. In HACS, add this repository as a custom repository of the type Integration, download it and restart
   Home Assistant.
2. Settings, Devices & services, Add integration, Chromance. Enter the code that Pulsewire shows.
3. In Pulsewire, enter Home Assistant's address and connect.

## What can reach what
Pulsewire connects to Home Assistant; it listens for nothing on the network. Both sides prove they know the
code without sending it. Home Assistant can only change mode, on/off, brightness, effect, palette and Kick
mode. Connections that come through a proxy or a web page are refused.
