# notify

Sends the notifications for account and order events: email, push, SMS,
and webhooks for partners.

- `notify/events/`: one module per event, with the context it needs
- `notify/templates/`: the text of each event: `<event>.long.txt` for
  email, `<event>.short.txt` for push and SMS, `<event>.hook.txt` for
  webhooks
- `notify/channels/<channel>/`: how a channel composes and sends a message
- `notify/dispatch.py`: sends an event on the channels a user has chosen

Tests: `python3 -m unittest`
