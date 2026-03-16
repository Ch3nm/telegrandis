# telegrandis
a lightweight telegram bot api tool built with python. fun to mess with phishers who directly call to telegram api (hello danny.)

### features
- tab 1: redirect
  - redirect messages
  - sequential forwarding with adjustable rate limiting
- tab 2: get info
  - retrieve and format bot details
  - fetch updates
  - webhook management, set a new webhook or delete the existing one
- tab 3: send messages
  - send messages to channel id.
  - listening, see what people are telling the bot

### installation
- download as zip, extract
- install dependencies:
  -   `pip install requests`
- run:
  -   `python telegrandis.py`

### usage
- setup: enter your bot token in the global configuration frame.
- redirecting: enter the source channel id, destination channel id, and the range of message ids you wish to read/redirect. adjust the rate limit slider, anything from 0.3-1 is pretty safe.
- if the listener or update check fails due to an active webhook, go to tab 2 and click "set / remove webhook"
- monitoring: use the "start listening to chat" button in tab 3

### telegram limitations
- bot cannot delete any messages sent 48 hours ago
- will stop working if bot token revoked / bot kicked out of input channel

### disclaimer
- this tool is for educational purposes. ensure you comply with the telegram TOS before doing anything, it is not my responsibility if anything happens to you.
