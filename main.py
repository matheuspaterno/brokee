import os
from openai import OpenAI
import tweepy
from flask import Flask
from dotenv import load_dotenv

load_dotenv()

# Set up Flask app
app = Flask(__name__)

# Auth for OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Auth for Twitter API v2
twitter_client = tweepy.Client(
    bearer_token=os.getenv("TWITTER_BEARER_TOKEN"),
    consumer_key=os.getenv("TWITTER_API_KEY"),
    consumer_secret=os.getenv("TWITTER_API_SECRET"),
    access_token=os.getenv("TWITTER_ACCESS_TOKEN"),
    access_token_secret=os.getenv("TWITTER_ACCESS_SECRET"),
    wait_on_rate_limit=True
)

# Twitter username of your bot (update if your handle is different)
BOT_USERNAME = "BrokeeAI"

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

# Check and reply to recent mention
def check_and_reply_to_mentions():
    try:
        # Get your bot user ID first
        bot_user = twitter_client.get_me()
        bot_id = bot_user.data.id

        # Fetch the most recent mentions
        mentions = twitter_client.get_users_mentions(
            id=bot_id, 
            max_results=5,
            tweet_fields=['author_id', 'text', 'created_at'],
            expansions=['author_id']
        )

        if mentions.data:
            print(f"Found {len(mentions.data)} mentions")
            
            # Get user data from expansions
            users_dict = {}
            if mentions.includes and 'users' in mentions.includes:
                for user in mentions.includes['users']:
                    users_dict[user.id] = user.username

            for mention in mentions.data:
                tweet_id = mention.id
                text = mention.text
                author_id = mention.author_id

                # Get username from expansions
                screen_name = users_dict.get(author_id, "unknown")

                # Get reply from Brokee
                reply = get_brokee_reply(text)

                # Post reply (truncate if too long)
                reply_text = f"@{screen_name} {reply}"
                if len(reply_text) > 280:
                    reply_text = reply_text[:276] + "..."

                twitter_client.create_tweet(
                    text=reply_text,
                    in_reply_to_tweet_id=tweet_id
                )
                print(f"Replied to @{screen_name}: {reply}")
                break  # Only reply to the most recent mention
        else:
            print("No mentions found.")
    except tweepy.TweepyException as e:
        print(f"Twitter API Error: {e}")
    except Exception as e:
        print(f"General Error: {e}")

# Keep Replit alive
@app.route('/')
def home():
    return "Brokee is live (v2)."

# Run on startup
check_and_reply_to_mentions()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=81)
