import html
import xml.etree.ElementTree as ET

import requests
from fastapi import FastAPI, Response

app = FastAPI()

BASE = "https://www.cheapshark.com/api/1.0"
HEADERS = {"User-Agent": "WebServicesProject/1.0 (student project)"}


def call_api(path, params=None):
    r = requests.get(f"{BASE}/{path}", params=params, headers=HEADERS, timeout=5)
    r.raise_for_status()
    return r


def esc(value):
    return html.escape(str(value))

@app.get("/")
def home(store: str = "1", max_price: str = "10", min_metacritic: str = "80",
         title: str = "", fmt: str = "json"):
    message =""
    ctype= ""
    stores= []
    deals=[] 
    feed =[]
    try:
        stores = call_api("stores").json()
        params = {"upperPrice": max_price, "metacritic": min_metacritic, "onSale": 1}
        if store != "all":
            params["storeID"]= store
        if title:
            params["title"]=title
        if fmt == "rss":
            params["output"]="rss"
        else:
            params["sortBy"] = "Metacritic"
            params["pageSize"] = 20

        resp = call_api("deals", params)
        ctype = resp.headers.get("Content-Type", "")

        if fmt == "rss":
            root = ET.fromstring(resp.content)
            for item in root.findall("./channel/item")[:20]:
                feed.append({
                    "title": item.find("title").text,
                    "link": item.find("link").text,
                    "date": item.find("pubDate").text,
                })
        else:
            deals = resp.json()
    except (requests.RequestException, ET.ParseError) as e:
        message = f"Could not get data from CheapShark: {e}"

    options = '<option value="all">All stores</option>'
    for s in stores:
        if s["isActive"] == 1:
            selected = " selected" if s["storeID"] == store else ""
            options += (f'<option value="{esc(s["storeID"])}"{selected}>'f'{esc(s["storeName"])}</option>')

    if fmt == "rss":
        rows = ""
        for entry in feed:
            rows += (
                "<tr>"
                f'<td>{esc(entry["title"])}</td>'
                f'<td>{esc(entry["date"])}</td>'
                f'<td><a href="{esc(entry["link"])}" target="_blank">Buy</a></td>'
                "</tr>"
            )
        table= ("<table><tr><th>Deal (from RSS)</th><th>Published</th>"
                 "<th>Link</th></tr>" + rows + "</table>")
        count = len(feed)
    else:
        rows = ""
        for d in deals:
            meta = d["metacriticScore"] if d["metacriticScore"] != "0" else "-"
            rating = d.get("steamRatingText") or "-"
            rows += (
                "<tr>"
                f'<td><img src="{esc(d["thumb"])}" width="120"></td>'
                f'<td>{esc(d["title"])}</td>'
                f'<td><b>${esc(d["salePrice"])}</b></td>'
                f'<td><s>${esc(d["normalPrice"])}</s></td>'
                f'<td>{float(d["savings"]):.0f}%</td>'
                f"<td>{esc(meta)}</td>"
                f"<td>{esc(rating)}</td>"
                f'<td><a href="https://www.cheapshark.com/redirect?dealID={d["dealID"]}"'
                ' target="_blank">Buy</a></td>'
                "</tr>"
            )
        table =("<table><tr><th>Image</th><th>Title</th><th>Price</th><th>Normal</th>"
                 "<th>Savings</th><th>Metacritic</th><th>Steam rating</th>"
                 "<th>Link</th></tr>" + rows + "</table>")
        count= len(deals)

    json_sel= "" if fmt == "rss" else " selected"
    rss_sel = " selected" if fmt == "rss" else ""

    page = f"""<!DOCTYPE html>
<html>
    <head>
    <meta charset="utf-8">
    <title>Game Deal Hunter</title>
        <style>
        body {{ font-family: Arial, sans-serif; margin: 30px; background: #f4f6f8; }}
        form {{ background: white; padding: 15px; border-radius: 8px; }}
        label {{ margin-right: 15px; }}
        table {{ border-collapse: collapse; background: white; margin-top: 20px; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background: #1f2937; color: white; }}
        </style>
    </head>
    <body>
        <h1>Game Deal Hunter</h1>
        <p>Powered by the CheapShark API</p>
        <form method="get" action="/">

        <label>Store <select name="store">{options}</select></label>
        <label>Max price ($) <input name="max_price" value="{esc(max_price)}" size="4"></label>
        <label>Min Metacritic <input name="min_metacritic" value="{esc(min_metacritic)}" size="4"></label>
        <label>Title <input name="title" value="{esc(title)}"></label>
        
        <label>Format <select name="fmt">
            <option value="json"{json_sel}>JSON</option>
            <option value="rss"{rss_sel}>RSS (XML)</option>
        </select></label>
        
        <button type="submit">Search</button>
        </form>
        <p style="color:red">{esc(message)}</p>
        <p>Found {count} deals &middot; Response Content-Type: <b>{esc(ctype)}</b></p>
        {table}
    </body>
</html>"""
    return Response(page, media_type="text/html")