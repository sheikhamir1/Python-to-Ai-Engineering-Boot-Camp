import http.client
import json
conn = http.client.HTTPConnection("localhost", 8000)
token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhN2JkZThiOS05OTU5LTQwNDctOTkyNC1lMDc1ZDcyZTk5NTMiLCJleHAiOjE3ODk0ODkwMTEsInR5cGUiOiJhY2Nlc3MifQ.DdmtXGmEvmb32EdOP0YSnrIYK9RmNp2ZqRrvrJn3E9I"
payload = json.dumps({
    "url": "https://github.com/sheikhamir1/HTML-Complete-Course",
    "branch": "main"
})
headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {token}"
}
conn.request("POST", "/api/v1/projects/10566003-7a46-45f0-b421-e958a496013d/repository/connect", payload, headers)
response = conn.getresponse()
print(f"Status: {response.status}")
print(f"Headers: {dict(response.getheaders())}")
print(f"Body: {response.read().decode()}")
conn.close()