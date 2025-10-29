from fastmcp import FastMCP
from gmail_service import create_service
from email.utils import parsedate_to_datetime
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
from dateutil import parser
import html
import json


client_secret_file = r"C:\Users\abhra\OneDrive\Desktop\MCP\Email-helper_MCPV0.1\credentials.json"
api_name = 'gmail'
api_version = 'v1'
scopes = ['https://mail.google.com/']


mcp = FastMCP(name="Email Helper")

@mcp.tool
def greet_user(name:str="Bablu")->str:
    return f"hello woelcome to the mcp server {name}"

@mcp.tool
def get_email_snippet_for_a_date(date:str=date.today().strftime("%d-%m-%Y"))->json:
    """Fetch email snippets,send by and subject from Gmail received on a specific date.
    return a json object containing all this field
    Args:
        date (str): The target date in 'DD-MM-YYYY' format.if no date is given use the current date
    """
    service = create_service(client_secret_file, api_name, api_version, scopes)
    if not service:
        return "Service not created successfully."
    try:
        all_the_mail = []
        user_given_date = parser.parse(date)
        prev_day = (user_given_date-timedelta(days=1)).strftime("%Y/%m/%d")
        next_day = (user_given_date+timedelta(days=1)).strftime("%Y/%m/%d")
        results = service.users().messages().list(userId='me',q=f"after:{prev_day} before:{next_day}").execute()
        messages = results.get('messages', [])
        for message in messages:
            mail_detail = {}
            mail = (
                        service.users().messages().get(userId="me", id=message['id']).execute()
                    )
            snippet = mail['snippet']
            mail_detail['snippet'] = snippet.strip()
            headers = mail['payload']['headers']
            for h in headers:
                if(h['name'].lower()=="from"):
                    mail_detail['sentBy']=h['value']
                elif(h['name'].lower()=="subject"):
                    mail_detail['subject']=h['value']
            all_the_mail.append(mail_detail)
        return {"date": date, "emails": all_the_mail}
    except Exception as e:
        return f"An error occurred: {e}"





if __name__ == "__main__":
    mcp.run()

