import requests

CHANNEL_ACCESS_TOKEN = "BOcdsuUjhVh4u+p7rzJdm4W7KmehRQU09Ly4wGINJqnqvNoYu59e+rZ5ITfpDRzqQDMhiBH8GSJ6QFLdCdBExKsyzMK8lgW6gNQRmV9dzE7JqsOFH4Pp+c0QYsw8L7ZTZwZxTsX0eYf4J9nagnh1YAdB04t89/1O/w1cDnyilFU="

def send_line_message(text):
    url = "https://api.line.me/v2/bot/message/broadcast"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {CHANNEL_ACCESS_TOKEN}"
    }
    
    data = {
        "messages": [
            {
                "type": "text",
                "text": text
            }
        ]
    }
    
    requests.post(url, headers=headers, json=data)