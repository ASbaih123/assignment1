# Game Deal Hunter
## Group Members
- Ahmad Sbaih - 1230008
- Ziad Ikhraiwesh - 1222671
- Yousef Zahran - 1230251

## Description
A small web app that consumes the two free REST APIs:
- **cheapshark Api** (https://apidocs.cheapshark.com/) for pc game deals
- **gamerPower API** (https://www.gamerpower.com/api-read)
  
Both APIs were taken from the public-apic list (https://github.com/public-apis/public-apis).

The user choose a store, a maximum price, a minimum Metacritic score and optionally a game title, and the app shows the matching deals in a table (image, price, discount, metacritic socre, Steam rating and a link to buy) .
The user can also choose a platform and a type, and the app shows the free giveaways in a second table.

The cheapShark deals can be requested in two reoresentations:
- **JSON** (default)
- **RSS-XML**, using the `output=rss` query parameter
Giveaway data provided by [GamerPower.com](https://www.gamerpower.com).

## Endpoints used
- `GET https://www.cheapshark.com/api/1.0/store`
- `GET https://www.cheapshark.com/api/1.0/deals`
- `GET https://www.gamerpower.com/api/giveaways`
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
4. Choose the filters and press **search** Use the **Format** menu to switch between Json and RSS (xml)
   
