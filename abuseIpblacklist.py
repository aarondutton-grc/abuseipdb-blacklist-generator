"""
AbuseIPDB Blacklist Generator
---------------
Generates a plain-text or JSON IP address blacklist from the AbuseIPDB v2 API.
https://docs.abuseipdb.com/#plaintext-blacklist

Author: Aaron Dutton
License: MIT

Config:
Set ABUSEIPDB_API_KEY in your .env file.
Register at https://www.abuseipdb.com/register
Manage keys at https://www.abuseipdb.com/account/api/keys

Security:
AbuseIPDB support will never ask for your API key or account password.
They may ask for your user ID or email in support tickets.
View and download API request logs (CSV, gzipped if large) at:
https://www.abuseipdb.com/account/api/logs

Limits:
Free tier:         5 blacklist downloads/day, 10,000 IP hard cap
Basic:             100,000 IP hard cap
Premium:           500,000 IP hard cap
If limit exceeds your subscription cap, the list is silently truncated (no error).
This allows graceful degradation if your subscription lapses.
Daily limit resets at midnight UTC. HTTP 429 = limit reached (email notice may also be sent).
Check usage at: https://www.abuseipdb.com/account/api/usage

Query Parameters (querystring):
  limit                 Max IPs to return (default: 10,000; hard-capped by subscription tier)
  confidenceMinimum     Min abuse confidence score to include (default: 100; range: 25-100)
                        Subscriber feature. Lower values cast a wider net with more false positives.
  onlyCountries         Comma-delimited ISO 3166 alpha-2 codes. Return IPs ONLY from these countries.
                        Subscriber feature. Example: 'US,MX,CA'
  exceptCountries       Comma-delimited ISO 3166 alpha-2 codes. Return all IPs EXCEPT from these countries.
                        Subscriber feature. Example: 'US,MX,CA'

Output Format (Accept header):
  text/plain            Newline-delimited list of IP addresses (default, firewall-ready)
  application/json      Structured response with metadata per IP (confidence score, country,
                        last reported date). Use for logging, auditing, or downstream processing.

GRC / Security Ops Use Cases:
  - Firewall blocklist: plain-text output feeds directly into most firewall/SIEM ingestion pipelines
  - Regional threat blocking: combine onlyCountries + confidenceMinimum for a targeted blocklist
    tailored to your org's threat model (e.g. no international users = block all foreign high-confidence IPs)
  - Audit trail: JSON mode captures per-IP metadata for logging which IPs were blocked and why,
    supporting evidence collection for SOC 2, HIPAA, or internal security reviews
  - Tiered confidence: tune confidenceMinimum based on risk tolerance —
    100 = high precision (fewer blocks, fewer false positives)
    75-90 = broader coverage (more blocks, review flagged IPs periodically)

Requirements:
  pip install requests python-dotenv

requirements.txt:
  requests
  python-dotenv
"""


import requests
from dotenv import load_dotenv
import os

load_dotenv()  # Loads variables from .env into environment

url = 'https://api.abuseipdb.com/api/v2/blacklist'


querystring = {
    #filter by country -- accepts a comma delineated list of ISO 3166 alpha-2 codes.
    #subscriber feature
    #'exceptCountries':US,MX,CA',
    #retrieves all IPs except those that originate in the given country or countries.
    #'onlyCountries':'US,MX,CA',
    #retrieves IPs that only originate in the given country or countries.

    #'confidenceMinimum':'90',
    # #default is 100
    #subscriber feature

    'limit': '10000',
}

headers = {
    'Accept': 'text/plain',
    #'Accept': 'application/json',  #default
    'Key': os.getenv('ABUSEIPDB_API_KEY')
}

response = requests.request(method='GET', url=url, headers=headers, params=querystring)

print(response.text)