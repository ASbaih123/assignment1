import xml.etree.ElementTree as ET

import requests
from fastapi import FastAPI, Response

app = FastAPI()

BASE = "https://www.cheapshark.com/api/1.0"
GP_BASE = "https://www.gamerpower.com/api"
HEADERS = {"User-Agent": "WebServicesProject/1.0 (student project)"}


# this function runs when the user opens the page
@app.get("/")
def home(store: str = "1", max_price: str = "10", min_metacritic: str = "80",
         title: str = "", fmt: str = "json",
         gp_platform: str = "steam", gp_type: str = "game"):
    message = ""
    stores = []
    deals = [] # for JSON mode
    feed = [] #fpr RSS mode

    # Here First API (CheapShark)
    try:
        # request 1: the list of stores
        r = requests.get(BASE + "/stores", headers=HEADERS, timeout=5)
        r.raise_for_status()
        stores = r.json()

        # request 2: the deals, we send the filters as query parameters
        params = {"upperPrice": max_price, "metacritic": min_metacritic, "onSale": 1}
        if store != "all":
            params["storeID"] = store
        if title != "":
            params["title"] = title
        if fmt =="rss":
            params["output"] = "rss"  # this asks the API for XML (RSS)
        else:
            params["sortBy"] ="Metacritic"
            params["pageSize"]= 20

        r = requests.get(BASE + "/deals", params=params, headers=HEADERS, timeout=5)
        r.raise_for_status()

        if fmt == "rss":
            # every item inside channel is one deal
            root = ET.fromstring(r.content)
            for item in root.findall("./channel/item")[:20]:
                feed.append({
                    "title": item.find("title").text,
                    "link": item.find("link").text,
                    "date": item.find("pubDate").text,
                })
        else:
            deals = r.json()
    except Exception as e:
        message = "Could not get data from CheapShark: " + str(e)

    # second API (GamerPower)
    gp_message = ""
    giveaways= []
    try:
        params = {"platform": gp_platform, "type": gp_type, "sort-by": "value"}
        r = requests.get(GP_BASE + "/giveaways", params=params, headers=HEADERS, timeout=5)
        r.raise_for_status()
        data = r.json()

        if isinstance(data, list):
            giveaways = data[:10]
    except Exception as e:
        gp_message = "Could not get data from GamerPower: " + str(e)

    # dropdown of the stores
    options = "<option value='all'>All stores</option>"
    for s in stores:
        if s["isActive"] == 1:
            selected = ""
            if s["storeID"] == store:
                selected = " selected"
            options += ("<option value='" + s["storeID"] + "'" + selected + ">"
                        + s["storeName"] + "</option>")

    # dropdown of the giveaway platforms 
    platform_options = ""
    for p in ["steam", "epic-games-store", "gog", "pc", "itchio", "android", "ios"]:
        selected = ""
        if p == gp_platform:
            selected = " selected"
        platform_options += "<option value='" + p + "'" + selected + ">" + p + "</option>"

    # dropdown of the giveaway types 
    type_options = ""
    for t in ["game", "loot", "beta"]:
        selected = ""
        if t== gp_type:
            selected = " selected"
        type_options+= "<option value='" + t + "'" + selected + ">" + t + "</option>"

    # table of the deal
    rows = ""
    if fmt == "rss":
        for entry in feed:
            rows += "<tr>"
            rows += "<td>" + entry["title"] + "</td>"
            rows += "<td>" + entry["date"] + "</td>"
            rows += "<td><a href='" + entry["link"] + "' target='_blank'>Buy</a></td>"
            rows += "</tr>"
        table = ("<table><tr><th>Deal (from RSS)</th><th>Published</th>"
                 "<th>Link</th></tr>" + rows + "</table>")
        count = len(feed)
    else:
        for d in deals:
            # here the API sends "0" when there is no Metacritic score
            meta = d["metacriticScore"]
            if meta == "0":
                meta = "-"
            rating = d.get("steamRatingText")
            if not rating:
                rating = "-"
            rows+= "<tr>"
            rows += "<td><img src='" + d["thumb"] + "' width='120'></td>"
            rows+= "<td>" + d["title"] + "</td>"
            rows += "<td><b>$" + d["salePrice"] + "</b></td>"
            rows+= "<td><s>$" + d["normalPrice"] + "</s></td>"
            rows +="<td>" + str(round(float(d["savings"]))) + "%</td>"
            rows +="<td>" + meta + "</td>"
            rows += "<td>" + rating + "</td>"
            rows+= ("<td><a href='https://www.cheapshark.com/redirect?dealID="
                     + d["dealID"] + "' target='_blank'>Buy</a></td>")
            rows += "</tr>"
        table =("<table><tr><th>Image</th><th>Title</th><th>Price</th><th>Normal</th>"
                 "<th>Savings</th><th>Metacritic</th><th>Steam rating</th>"
                 "<th>Link</th></tr>" + rows + "</table>")
        count = len(deals)

    # table of the giveaways
    gp_rows = ""
    for g in giveaways:
        gp_rows += "<tr>"
        gp_rows += "<td><img src='" + g["thumbnail"] + "' width='120'></td>"
        gp_rows += "<td>" + g["title"] + "</td>"
        gp_rows += "<td><s>" + g["worth"] + "</s> <b>FREE</b></td>"
        gp_rows += "<td>" + g["platforms"] + "</td>"
        gp_rows += "<td>" + g["end_date"] + "</td>"
        gp_rows += "<td><a href='" + g["open_giveaway_url"] + "' target='_blank'>Claim</a></td>"
        gp_rows += "</tr>"
    gp_table = ("<table><tr><th>Image</th><th>Title</th><th>Worth</th>"
                "<th>Platforms</th><th>Ends</th><th>Link</th></tr>"+ gp_rows + "</table>")

    # here which option of the Format menu is selected
    json_sel = " selected"
    rss_sel = ""
    if fmt == "rss":
        json_sel = ""
        rss_sel = " selected"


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
        <p>Powered by the CheapShark API and the GamerPower API</p>
        <form method="get" action="/">
            <label>Store <select name="store">{options}</select></label>
            <label>Max price ($) <input name="max_price" value="{max_price}" size="4"></label>
            <label>Min Metacritic <input name="min_metacritic" value="{min_metacritic}" size="4"></label>
            <label>Title <input name="title" value="{title}"></label>

            <label>Format <select name="fmt">
                <option value="json"{json_sel}>JSON</option>
                <option value="rss"{rss_sel}>RSS (XML)</option>
            </select></label>
            <br><br>

            <label>Giveaway platform <select name="gp_platform">{platform_options}</select></label>
            <label>Giveaway type <select name="gp_type">{type_options}</select></label>
            <button type="submit">Search</button>
        </form>

        <h2>Game deals (CheapShark)</h2>
        <p style="color:red">{message}</p>
        <p>Found {count} deals</p>
        {table}

        <h2>Free giveaways (GamerPower)</h2>
        <p style="color:red">{gp_message}</p>
        <p>Found {len(giveaways)} giveaways </p>
        {gp_table}
        <p>Giveaway data provided by <a href="https://www.gamerpower.com" target="_blank">GamerPower.com</a></p>
    </body>
</html>"""
    return Response(page, media_type="text/html")
