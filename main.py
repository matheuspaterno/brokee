import os
from openai import OpenAI
import tweepy
from flask import Flask

# Load environment variables
from dotenv import load_dotenv

load_dotenv()

# Auth for OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Auth for Twitter
auth = tweepy.OAuth1UserHandler(os.getenv("TWITTER_API_KEY"),
                                os.getenv("TWITTER_API_SECRET"),
                                os.getenv("TWITTER_ACCESS_TOKEN"),
                                os.getenv("TWITTER_ACCESS_SECRET"))
api = tweepy.API(auth)

# Set up Flask app
app = Flask(__name__)


# Basic homepage (to keep Replit alive via UptimeRobot)
@app.route('/')
def home():
    return "Brokee is live."


# Brokee logic
def get_brokee_reply(message_text):
    prompt = f"""You are Brokee, a broke-but-wise AI real estate agent with a sarcastic and funny tone. 
    Someone just sent this message: "{message_text}". 
    Reply in 1–2 sentences, funny but helpful. Stay on topic."""

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{
            "role": "system",
            "content": "You are Brokee, an AI real estate assistant."
        }, {
            "role": "user",
            "content": prompt
        }],
        temperature=0.7,
        max_tokens=100)

    return response.choices[0].message.content


# Check latest DMs and reply
def check_and_reply_to_dms():
    try:
        dms = api.get_direct_messages()
        print(f"Fetched {len(dms)} DMs")

        for dm in dms:
            sender_id = dm.message_create['sender_id']
            text = dm.message_create['message_data']['text']

            if sender_id != api.verify_credentials().id_str:  # Don't reply to self
                reply = get_brokee_reply(text)
                api.send_direct_message(recipient_id=sender_id, text=reply)
                print(f"Replied to DM from {sender_id}: {reply}")
                break  # To avoid sending duplicates on each run
    except tweepy.TweepyException as e:
        print(f"Twitter API Error: {e}")
    except Exception as e:
        print(f"General Error: {e}")


# Run the DM check every time the app reloads
# check_and_reply_to_dms()  # Commented out due to API restrictions

# Run web server
if __name__ == "__main__":
    app.run(host='0.0.0.0', port=81)
