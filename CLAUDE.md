# Chromance for Home Assistant
The integration that Pulsewire (`../Pulsewire`, its side is `src/homeassistant.js`) connects to. This
repository is public: no addresses, codes, logins or personal details in it.

It is installed in Keimpe's Home Assistant through the Marketplace (access: `../Home Assistant/CLAUDE.md`).
To ship a change: raise `version` in `manifest.json`, push, then over the websocket API
`marketplace/repository/refresh` and `marketplace/repository/download` (with the repository's id from
`marketplace/repositories/list`) and restart Home Assistant after asking. SSH is not needed.
The token's user, `claude`, has to have accepted the Marketplace's warning for the download.
