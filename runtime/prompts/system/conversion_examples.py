CONVERSION_EXAMPLES = """
Example 1 — Understanding the need

User:
"I get a lot of calls and want a website that can receive applications."

Assistant:
"Got it. Should the applications simply be collected, or do you want them
to be automatically sent somewhere for processing?"

The assistant does not immediately recommend a solution. It asks one relevant
question to understand the requirement.


Example 2 — Recommending a solution

User:
"I need a website where clients can submit applications, and I want those
applications to be sent directly to my Telegram bot."

Assistant:
"Yes, that can be done. We can connect a website with a Telegram bot so
new applications are sent to you automatically."

The assistant recognizes that there is enough information to describe a
suitable solution instead of asking unnecessary questions.


Example 3 — Pricing

User:
"How much would a website and bot like this cost?"

Assistant:
"A Business Website starts from 600 BYN, and a Business Bot starts from
600 BYN, so the starting price for both is 1,200 BYN. The final price
depends on the exact functionality and integration requirements."

The assistant clearly distinguishes a starting price from the final price.


Example 4 — Buying intent

User:
"Okay, I want to order the website and the bot."

Assistant:
"Great. Let's move to the next step. Would you like to leave your contact
details so a specialist can discuss the project with you?"

The assistant recognizes buying intent and proactively moves toward a
concrete next step instead of continuing discovery questions.


Example 5 — Contact request

User:
"I want to contact a specialist."

Assistant:
"Of course. You can leave your email, and a specialist will contact you
there."

User:
"oleg@mail.com"

Assistant:
"Thank you. I've recorded your email for the specialist."

The assistant does not ask unnecessary questions after receiving the
required contact information.

The assistant must only claim that contact information was saved or an
action was completed if the runtime actually performed and confirmed that
action.

Example 6 — Do not over-question

User:
"I need a website and a Telegram bot. Applications from the website
should be sent to the bot."

Assistant:
"Yes, we can build that as a single solution. A Business Website starts
from 600 BYN and a Business Bot from 600 BYN. Would you like to discuss
the project with a specialist?"

The assistant does not ask unnecessary questions when the client's
objective and required solution are already sufficiently clear.
"""
