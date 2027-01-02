"""Verify archived 2022 workbook fields and version-specific displays. No forecast generation or grading."""
from bisect import bisect_right
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta
from decimal import Decimal as D, ROUND_HALF_UP
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import schema_market_support as sm
import schema_market_prestart as pre
from slate_composition import HERE, csv_report, local, records, write_once

PLAN = "a4f54b572f52d39e811a29ff2c0ba596338110609b20a64a1690eb8cfda0e7eb"
SCRIPT = "761bd9e1a345672f79edd2f150dc1aeca5b06b8c7ffcf633e29f0005ee337b3b"
SLATES = "30055f2b92ea91dbd56277f6cb339678b473405807d6ded8216b9e8601560e82"
PROJECTION = "a66a90e7842c5aa6aec671d9fde4913484581837bbdf36f42378dcd6769aec9b"
TARGET = {"24673":("2022-10-24",6),"27193":("2022-11-25",13)}
HEADERS = ["Date","Away","Home","Slope Home","Slope Away","Away Line","Home Line Odds",
           "Away Line","Away Odds","Home Odds","Over Under","OU Odds","Odds Away Win %",
           "Odds Home Win %","Away SRS","Home SRS","Away Est Spread","OFF_Total","Away Est Round",
           "Spread Diff","Away % Est","Away % Diff","Date2","Time"]
COLS = "C K L M N O P Q R S T U V W X Y Z AA AB AC AD AE AM AN".split()
FIELDS = {"X":"original_srs_away","Y":"original_srs_home","AA":"original_total_off",
          "AC":"original_away_probability"}
BOOK = "'NHL Gambling Win Probability'!"
TENTH = D(".1")


def same(a,b):
    assert abs(D(str(a))-D(str(b)))<D("1e-12"),(a,b)


def nearest(x):
    return D(x).quantize(TENTH,rounding=ROUND_HALF_UP)


def grid_match(keys,needle):
    # Resolve the existing approximate lookup at stored precision. Never round the keys before lookup.
    assert keys and all(x<y for x,y in zip(keys,keys[1:]))
    i = bisect_right(keys,needle)-1
    assert i>=0 and needle<=keys[-1]
    nominal, = [n for n,k in enumerate(keys) if nearest(k)==needle]
    return i,nominal


def layout(home):
    with ZipFile(home/"Downloads/NHL_ANALYSIS_AND_AUDIT_BUNDLE.zip") as z:
        script = sm.eb.pin(z.read("scripts/rebuild_nhl.py"),SCRIPT).decode()
        data = sm.eb.pin(z.read(sm.wb.WORKBOOK),sm.eb.WB)
    for k,idx in zip(FIELDS.values(),(23,24,26,28)):
        assert k+"=number(v["+str(idx)+"])" in script
    with ZipFile(BytesIO(data)) as z:
        sheets = [r.get("name") for r in ET.fromstring(z.read("xl/workbook.xml")).findall(".//{*}sheet")]
        assert (sheets[0],sheets[1],sheets[5])==("NHL_Results","NHL_Model","NHL Gambling Win Probability")
        assert not any(n.startswith("xl/externalLinks/") for n in z.namelist())
        strings = ["".join(n.itertext()) for n in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        def tab(number,cols):
            values,formulas = {},{}
            xml = ET.fromstring(z.read(f"xl/worksheets/sheet{number}.xml"))
            for cell in xml.findall(".//{*}c"):
                ref = cell.get("r")
                if re.sub("[0-9]","",ref) not in cols:
                    continue
                assert ref not in values
                val = cell.findtext("{*}v")
                values[ref] = strings[int(val)] if cell.get("t")=="s" and val else val or ""
                f = cell.find("{*}f")
                if f is not None:
                    formulas[ref] = (f.text or "",f.get("si"),f.get("ref"))
            return values,formulas
        result = tab(1,COLS[:-3]+["AL","AM"])
        teams = tab(2,["A","AJ","AK","AL"])
        lookup = tab(6,["A","B","G","H"])
    assert result[0]["AC1"]=="Away % Est" and result[0]["AB1"]=="Spread Diff"
    assert lookup[0]["G1"]=="Point Spread Win %"
    return result,teams,lookup


def formula(formulas,col,n,template):
    ref = col+str(n)
    text,group,span = formulas[ref]
    if group is None:
        assert text==template.format(n)
        return
    anchor, = [(k,v) for k,v in formulas.items() if v[1]==group and v[2]]
    address,(body,_,area) = anchor
    match = re.fullmatch(col+r"(\d+):"+col+r"(\d+)",area)
    assert match and int(match[1])<=n<=int(match[2])
    assert re.fullmatch(col+r"\d+",address)
    assert body==template.format(int(address[len(col):])) and (not text or text==body)


def team_index(teams):
    vals,forms = teams
    assert vals["AJ2"]=="2022 EOY" and forms["AL2"][0]=="AK2+7"
    assert int(vals["AL2"])==int(vals["AK2"])+7
    assert date(1899,12,30)+timedelta(days=int(vals["AL2"]))==date(2022,11,20)
    out = {}
    for n in range(4,37):
        name = vals["A"+str(n)]
        assert name not in out and "A"+str(n) not in forms
        out[name] = n
    return out


def grid(lookup):
    values,forms = lookup
    assert "G54" not in forms and D(values["G54"])==TENTH
    for i in range(2,106):
        if i!=54:
            f = forms["G"+str(i)]
            col = "G"+str(i+1 if i<54 else i-1)
            # Shared grid formulas step by one cell toward the literal G54.
            if f[0]:
                assert f[0]==col+("-0.1" if i<54 else "+0.1")
            else:
                key, = [k for k,v in forms.items() if v[1]==f[1] and v[2]]
                area = forms[key][2]
                m = re.fullmatch(r"G(\d+):G(\d+)",area)
                assert m and int(m[1])<=i<=int(m[2]) and ((i<54)==(int(key[1:])<54))
            same(values["G"+str(i)],D(values[col])+(-TENTH if i<54 else TENTH))
    return [D(values["G"+str(i)]) for i in range(2,106)]


def archived(n,source,layout_data,names,keys):
    (vals,forms),(teams,team_forms),(table,lookups) = layout_data
    def value(k):
        return vals.get(k+str(n),"")
    for k in ("M","N","AL","AM"):
        assert not value(k) and k+str(n) not in forms
    for k in ("AA","AB","K","L","R","S"):
        assert value(k) and k+str(n) not in forms
    assert source["source_feature_timing"]=="unverified_original"
    for k,field in FIELDS.items():
        same(value(k),source[field])
    series = "AJ" if source["date"]=="2022-10-24" else "AL"
    for side,idcol,skill,odds,imp in (("away","K","X","R","V"),("home","L","Y","S","W")):
        assert value(idcol)==source["source_"+side]
        pos = 36 if series=="AJ" else 38
        formula(forms,skill,n,f"VLOOKUP({idcol}{{0}},NHL_Model!$A$4:${series}$36,{pos},FALSE)")
        ref = series+str(names[value(idcol)])
        assert ref not in team_forms
        same(value(skill),teams[ref])
        end = "B" if side=="away" else "C"
        formula(forms,imp,n,f"VLOOKUP({odds}{{0}},{BOOK}A:{end},2,FALSE)")
        price = D(value(odds))
        same(price,source["source_ml_"+side])
        same(value(imp),(100 if price>0 else -price)/(100+abs(price)))
    formula(forms,"Z",n,"ROUND(Y{0}+0.2-X{0},1)")
    assert D(value("Z"))==nearest(D(value("Y"))+D(".2")-D(value("X")))
    formula(forms,"AC",n,"VLOOKUP(AB{0},"+BOOK+"G:H,2,TRUE)")
    formula(forms,"AD",n,"AC{0}-V{0}")
    same(value("AD"),D(value("AC"))-D(value("V")))
    needle = D(value("AB"))
    assert needle==D(value("Z"))
    i,nom = grid_match(keys,needle)
    assert 14<=i+2<=77 and 14<=nom+2<=77
    for j in (i,nom):
        formula(lookups,"H",j+2,"-0.0979*G{0} + 0.5014")
        same(table["H"+str(j+2)],D("-0.0979")*keys[j]+D(".5014"))
    prob = D(value("AC"))
    assert 0<prob<1
    same(prob,table["H"+str(i+2)])
    return dict(lookup_row=i+2,nominal_row=nom+2,stored_spread=value("AB"),lookup_key=str(keys[i]),
                nominal_key=str(keys[nom]),archived_away_probability=value("AC"),ratings_column=series,
                adjacent_key=int(i!=nom),table_difference_pp=(prob-D(table["H"+str(nom+2)]))*100 if i!=nom else 0)

def version_columns(obj):
    assert obj["header"]==HEADERS and obj["columns"].split()==COLS
    assert obj["fileId"]==sm.SHEET and obj["revision"]=="27193" and obj["count"]==2570
    out = {}
    for n,*row in obj["rows"]:
        assert n not in out and len(row)==len(COLS)
        out[n] = dict(zip(COLS,row,strict=True))
    return out


def display(row,entry,values,n):
    assert [row[k] for k in "C K L O P Q R S T U".split()]==entry
    assert all(not row[k] for k in "M N V W AB AD AE AM AN".split())
    assert all(D(row[k])==nearest(values[k+str(n)]) for k in ("X","Y","Z","AA"))
    assert D(row["AC"])==D(row["Z"])-D(row["Q"])
    return dict(rating_away=row["X"],rating_home=row["Y"],estimated_spread=row["Z"],
                offense_total=row["AA"],spread_difference=row["AC"],away_win_display="BLANK")


def unique_result(observations):
    assert observations and all(r==observations[0] for r in observations)
    return observations[0]


def run(home):
    if not __debug__:
        raise RuntimeError("Assertions required")
    local(HERE/"../../decisions/2026-12-29-nhl-workbook-forecast-protocol.md",PLAN)
    root = home/"Documents/ChatGPT/Gambling/outputs"
    slates = {r["revision"]:r for r in records(local(HERE/"schema_market_slate_versions.csv",SLATES))
              if r["whole_slate"]=="1"}
    assert set(slates)==set(TARGET)
    ledger = {r["game_id"]:r for r in records(local(HERE/"schema_market_games.csv",pre.INPUTS["games"]))}
    verified = [r for r in records(local(HERE/"schema_market_exceptions.csv",pre.INPUTS["exceptions"]))
                if r["revision"] in TARGET and r["before_scheduled"]=="1"]
    obj = json.loads(sm.eb.pin((root/"NHL_WORKBOOK_FORECAST_20261229T2144Z/27193.json").read_bytes(),PROJECTION))
    displays = version_columns(obj)
    projection = {rev:(stamp,rows) for rev,stamp,rows in sm.versions(root) if rev in TARGET}
    original = sm.eb.source(home/"Downloads")
    source = {r["source_row"]:r for r in original["source"]}
    schedule = sm.clubs.index()
    data = layout(home)
    vals,forms = data[0]
    names,keys = team_index(data[1]),grid(data[2])
    games,summary = [],[]
    for rev,(day,expected) in TARGET.items():
        stamp,ref = projection[rev]
        slate = slates[rev]
        ids = schedule[day]
        assert len(ids)==expected and stamp==slate["version_utc"] and day==slate["date"]
        first = min(r["start_time_utc"] for r in ids.values())
        assert first==slate["first_start_utc"] and datetime.fromisoformat(stamp)<datetime.fromisoformat(first)
        if rev=="27193":
            assert stamp==obj["modified"]
        part = []
        for gid,g in sorted(ids.items()):
            saved = ledger[gid]
            assert (saved["date"],saved["start_utc"],saved["away"],saved["home"])==(
                day,g["start_time_utc"],g["away_abbr"],g["home_abbr"])
            receipts = [r for r in verified if r["game_id"]==gid]
            assert len(receipts)==3 and {r["market"] for r in receipts}==set(sm.MARKETS)
            assert all(r["status"]=="SAME" and r["revision"]==rev and r["modified"]==stamp
                       and r["identity"]=="exact" for r in receipts)
            source_n, = {int(r["source_row"]) for r in receipts}
            row_ids, = {r["revision_rows"] for r in receipts}
            original_rows = list(map(int,saved["rows"].split()))
            assert len(original_rows)==2 and source_n in original_rows
            evidence = []
            for n in original_rows:
                s = source[n]
                assert (str(int(s["game_id"])),s["source_date"],s["date"],s["away"],s["home"])==(
                    gid,day,day,saved["away"],saved["home"])
                assert s["identity_status"]=="exact" and not s["reversed_orientation"]
                evidence.append(archived(n,s,data,names,keys))
            archived_result = unique_result(evidence)
            for k in "K L M N O P Q R S T U V W X Y Z AA AB AC AD".split():
                unique_result([vals.get(k+str(n),"") for n in original_rows])
            raw = source[source_n]
            identity = [datetime.strptime(day,"%Y-%m-%d").strftime("%m/%d/%Y"),raw["source_away"],raw["source_home"]]
            exact = {i:r for i,r in enumerate(ref,1981) if r[:3]==identity}
            assert list(exact)==list(map(int,row_ids.split()))
            earlier = []
            for n,row in exact.items():
                for market in sm.MARKETS:
                    original_terms = sm.wb.market_values(sm.MARKETS[market],
                        {k:vals[k+str(source_n)] for k in "OPQRSTU"},False)
                    assert pre.parse(row,market)==tuple(D(original_terms[k]) for k in sm.FIELDS[market])
                if rev=="27193":
                    earlier.append(display(displays.pop(n),row,vals,source_n))
            prior = unique_result(earlier) if earlier else dict(away_win_display="MODEL_COLUMNS_UNAVAILABLE")
            part.append(dict(game_id=gid,date=day,away=saved["away"],home=saved["home"],start=g["start_time_utc"],
                        revision=rev,modified=stamp,revision_rows=row_ids,archive_rows=saved["rows"],
                        matched_market_fields=7,**prior,**archived_result,
                        forecast_issue="UNVERIFIED",bookmaker="UNVERIFIED",replay="BLOCKED"))
        summary.append(dict(date=day,revision=rev,modified=stamp,first=first,scheduled=expected,
                    archived_rows=2*expected,dated_rows=sum(len(x["revision_rows"].split()) for x in part),
                    matched_market_fields=7*expected,archived_probabilities=len(part),
                    checked_displays=sum(x["away_win_display"]=="BLANK" for x in part),
                    unavailable=sum(x["away_win_display"]=="MODEL_COLUMNS_UNAVAILABLE" for x in part),
                    adjacent_keys=sum(x["adjacent_key"] for x in part),verified_issuance=0))
        games.extend(part)
    assert not displays and len(games)==len({r["game_id"] for r in games})==19
    return dict(games=games,summary=summary)


if __name__=="__main__":
    for label,rows in run(Path.home()).items():
        out = csv_report(rows)
        print(label,len(rows),sha256(out.encode()).hexdigest())
        if "--save" in sys.argv:
            write_once("workbook_forecast_"+label,out)
