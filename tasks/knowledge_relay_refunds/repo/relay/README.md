# relay 3.4

Client for Relay, the internal message bus. Installed from the internal
package index; do not edit it in a service's repository.

`relay.Broker` here is the in-process broker that tests use. The production
client has the same interface.

## Consuming

    broker.subscribe("orders.created", handle)

`handle(message)` is called once per delivery. Relay delivers **at least
once**: the same message may be delivered again, after a timeout, a
redeploy, or a network error, even when your handler finished. Handlers
must be safe to run twice for the same message.

A handler settles each message it receives, exactly once:

| Call | Meaning |
|---|---|
| `message.ack()` | Done. The message is removed. |
| `message.nack(delay=0)` | Not now. The message is delivered again after `delay` seconds. |
| `message.reject(reason)` | Never. The message goes to the topic's dead-letter queue, `<topic>.dead`, at once, with the reason, for a person to look at. |

A handler that returns **without settling** the message, or raises, is
taken as `nack()` with no delay: Relay assumes the handler crashed. Its
return value is ignored.

After `max_deliveries` deliveries (5 by default) a message that is still
being nacked goes to the dead-letter queue as well. So `nack` is for
failures that may go away (a timeout, a dependency that is down); a
message that can never succeed (it is malformed, or the request was
refused) should be rejected, not nacked or left to raise: it would be
retried four more times first, with every side effect of the handler run
each time.

`message.delivery` is the delivery count, from 1. `message.body` is bytes;
`message.json()` decodes it.

## Publishing

    broker.publish("orders.shipped", {"order": "ORD-1"}, dedupe_id="ORD-1")

A dict or list body is sent as JSON. Since delivery is at least once, a
handler that publishes may publish twice for one message. Pass a
`dedupe_id` that identifies the event, not the delivery, and Relay drops a
second publish with the same id on the same topic within an hour.
`publish` returns False when it dropped a duplicate.
