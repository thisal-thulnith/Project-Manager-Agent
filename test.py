import requests

subnet = "192.168.8.101:8081"

gateway = f"http://{subnet}/open-api/v2/rest/bridge/access_token"


res = requests.get(url=gateway, headers="")

res.raise_for_status()

print(res.json())