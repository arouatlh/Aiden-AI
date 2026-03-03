from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from google import genai
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

@app.route("/whatsapp", methods=["POST"])
def whatsapp_reply():
    incoming_msg = request.form.get("Body")

    ai_response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"""
You are Aiden, CSR IT Help Desk agent.
Always reply in the same language as the user.
Be professional and concise.

User message:
{incoming_msg}
"""
    )

    reply_text = ai_response.text

    resp = MessagingResponse()
    resp.message(reply_text)

    return str(resp)

if __name__ == "__main__":
    app.run(port=5000)