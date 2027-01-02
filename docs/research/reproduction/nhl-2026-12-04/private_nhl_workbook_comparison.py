"""Compare archived page controls to workbook quote cells without assuming capture time."""
import argparse
import csv
import hashlib
import io
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import openpyxl
from bs4 import BeautifulSoup

HERE = Path(__file__).resolve().parent
PIN = {"NHL_DB_Gamble91.xlsx": "4a3373161a80740f350b020ad3bf970b63025d9fa4e7e05452a94da161696159",
       "NHL_DB_Gamble_Excel.xlsx": "45bc1d96c10951493c0f2c221720e2009a1f801dd62720d18882c69313760526"}
FIELDS = "pl_line pl_away_price pl_home_price ml_away ml_home total over_price under_price".split()
ODDS = r"(?:[+-]?\d+|EVEN)"


def num(value, price=False):
    if str(value).strip().upper() == "EVEN" and price:
        return 100
    try:
        value = float(value)
    except (ValueError, TypeError):
        return None
    if price and (not value.is_integer() or abs(value) < 100):
        return None
    return value


def workbook(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != PIN[path.name]:
        raise ValueError("workbook digest mismatch")
    book = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    index = defaultdict(list)
    try:
        values = book.worksheets[0].values
        h = next(values)
        team, ml, total = map(h.index, ("Away", "Away Odds", "Over Under"))
        for number, r in enumerate(values, 2):
            if not isinstance(r[2], datetime):
                continue
            key = (r[2].date().isoformat(), r[team], r[team+1])
            pair = re.fullmatch(rf"\s*({ODDS})\s*/\s*({ODDS})\s*", str(r[total+1]), re.I)
            prices = (num(r[ml-1]),num(r[ml-3],True),num(r[ml-2],True),num(r[ml],True),num(r[ml+1],True),
                      num(r[total]),num(pair[1],True) if pair else None,num(pair[2],True) if pair else None)
            index[key].append((number, prices))
    finally:
        book.close()
    return index


def parse_controls(el):
    texts = [n.get_text(" ",strip=True).upper() for n in el.select("button.bet-btn") if n.select_one(".bet-price")]
    if len(texts) != 6:
        return None
    pl = [re.fullmatch(rf"([+-]\d+(?:\.\d+)?)\s*\(({ODDS})\)", t) for t in texts[:2]]
    ou = [re.fullmatch(rf"{side}\s+(\d+(?:\.\d+)?)\s*\(({ODDS})\)",t) for side,t in zip("OU",texts[4:])]
    if not all(pl+ou) or float(pl[0][1]) != -float(pl[1][1]) or float(ou[0][1]) != float(ou[1][1]):
        return None
    values = (num(pl[0][1]),num(pl[0][2],True),num(pl[1][2],True),num(texts[2],True),num(texts[3],True),
              num(ou[0][1]),num(ou[0][2],True),num(ou[1][2],True))
    return values if None not in values else None


def audit(data_root, workbook_dir):
    books = {name: workbook(workbook_dir/name) for name in PIN}
    with (HERE/"private_nhl_html_inventory.csv").open(newline="") as f:
        sources = list(csv.DictReader(f))
    seen = set()
    for src in sources:
        sha = src["sha256"]
        if sha in seen:
            continue
        seen.add(sha)
        body = (data_root/src["collection"]/src["source_file"]).read_bytes()
        if hashlib.sha256(body).hexdigest() != sha:
            raise ValueError("page digest mismatch")
        for i,el in enumerate(BeautifulSoup(body,"html.parser").select("sp-coupon"),1):
            teams = tuple(n.get_text(" ",strip=True) for n in el.select("span.name"))
            links = {a["href"] for a in el.select("a[href]") if re.search(r"/hockey/nhl/[^/?]+-20\d{10}$",a["href"])}
            if len(teams)!=2 or len(links)!=1 or teams==("Away Goals","Home Goals"):
                yield (sha,i,"","","","excluded_identity_or_aggregate","","","","","")
                continue
            day = datetime.strptime(links.pop()[-12:],"%Y%m%d%H%M").date().isoformat()
            key = (day,*teams)
            page = parse_controls(el)
            for name,index in books.items():
                matches = index.get(key,[])
                prefix = (sha,i,*key)
                if not matches:
                    yield (*prefix,"no_workbook_row",name,"","","","")
                    continue
                for n, book in matches:
                    if page is None:
                        yield (*prefix,"incomplete_or_unparsed_page",name,n,"","","")
                        continue
                    same = [k for k,a,b in zip(FIELDS,page,book) if a==b]
                    diff = [k for k,a,b in zip(FIELDS,page,book) if b is not None and a!=b]
                    absent = [k for k,b in zip(FIELDS,book) if b is None]
                    status = "compared_unique" if len(matches)==1 else "compared_multiple"
                    yield (*prefix,status,name,n,"|".join(same),"|".join(diff),"|".join(absent))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data_root",type=Path)
    p.add_argument("workbook_dir",type=Path)
    args=p.parse_args()
    writer=csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow("page_sha256,coupon,game_date,away,home,status,workbook,row,matching_fields,differing_fields,unusable_workbook_fields".split(","))
    writer.writerows(audit(args.data_root,args.workbook_dir))
