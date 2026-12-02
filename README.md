# Game Deal Hunter
## Group Members
- Ahmad Sbaih - 1230008
- Ziad Ikhraiwesh - 1222671
- Yousef Zahran - 1230251

## Description
A small web app that consumes the **CheapShark API** (https://apidocs.cheapshark.com/),
a free REST API for PC game prices. The user picks a store, a maximum price , a minmum price
Metacritic score and optionally a title, and the app shows the matching deals in a table.
The data can be requested as JSON (deafault) or RSS/XML (`output=rss`)

## How to run 
1. Install Python 3 and the libraries:
   ```
   pip install fastapi uvicorn requests
   ```
2. from inside the `assignment1` folder, open terminal and start the app:
   ```
   python -m uvicorn cheapshark:app --reload
   ```
3. open http://172.0.0.1:8000 in the browser.
   
