"""Build data/network.json: Tube, DLR, East London line and Elizabeth line
as station-to-station segments with the years each segment was open.

Years are inclusive of the year a section opened or closed
(for example the Circle line Hammersmith extension opened Dec 2009 -> 2009+).
Usage: python3 -I network.py STATIONS_CSV STOPS_CSV OUT_JSON
"""
import sys, json, csv

ST_CSV, STOPS_CSV, OUT = sys.argv[1:4]
OX, OY = 530000, 180000
Y0, Y1 = 2000, 2026

# ---- coordinates -------------------------------------------------------
xy = {}
names = {}
with open(ST_CSV, newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        c = r["STN_CODE"]
        xy[c] = (float(r["Easting"]), float(r["Northing"]))
        names[c] = r["NAME"]
EXTRA = {"9100RDNGSTN", "9100TWYFORD", "9100MDNHEAD", "9400ZZBPSUST", "9400ZZNEUGST"}
with open(STOPS_CSV, newline="", encoding="utf-8", errors="replace") as f:
    for r in csv.DictReader(f):
        if r["ATCOCode"] in EXTRA:
            xy[r["ATCOCode"]] = (float(r["Easting"]), float(r["Northing"]))
            names[r["ATCOCode"]] = r["CommonName"]


def code(s):
    """'XYZ' -> tube 9400ZZLUXYZ; 'dl:XYZ' -> DLR; 'r:CODE' -> 9100CODE; full codes pass through."""
    if s.startswith("dl:"):
        return "9400ZZDL" + s[3:]
    if s.startswith("r:"):
        return "9100" + s[2:]
    if s.startswith("9"):
        return s
    return "9400ZZLU" + s


ALL = (Y0, Y1)
# Each branch: (station list, (first year, last year)).
# A station written "CODE@2008" only appears from that year on (the line runs straight past it before).
LINES = [
 ("bakerloo", "Bakerloo", "#B36305", [
   ("HAW KEN SKT NWY WYC SGP HSN WJN KSL QPS KPK MVL WKA PAC ERB MYB BST RGP OXC PCC CHX EMB WLO LBN EAC", ALL)]),
 ("central", "Central", "#E32017", [
   ("WRP RSG SRP NHT GFD PVL HGR NAN", ALL),
   ("EBY WTA NAN EAN WCY SBC HPK NHG QWY LGT MBA BND OXC TCR HBN CHL SPU BNK LVT BLG MED STD LYN LYS SNB SWF WOF BKH LGN DBN THB EPG", ALL),
   ("LYS WSD RBG GTH NBP BKE FLP HLT GGH CWL RVY WOF", ALL)]),
 ("circle", "Circle", "#FFD300", [
   ("ERC PAC BWT NHG HSK GTR SKS SSQ VIC SJP WSM EMB TMP BKF MSH CST MMT TWH ALD LVT MGT BBN FCN KSX ESQ GPS BST ERC", ALL),
   ("HSC GHK SBM WLA LRD LAD WSP RYO PAH ERC", (2009, Y1))]),
 ("district", "District", "#00782A", [
   ("UPM UPB HCH EPK DGE DGY BEC UPY BKG EHM UPK PLW WHM BBB BWR MED SGN WPL ADE TWH MMT CST MSH BKF TMP EMB WSM SJP VIC SSQ SKS GTR ECT WKN BSC HSD RVP SFB TNG CWP ACT ECM EBY", ALL),
   ("TNG GBY KWG RMD", ALL),
   ("ECT WBN FBY PSG PYB EPY SFS WIP WIM", ALL),
   ("ECT HSK NHG BWT PAC ERC", ALL),
   ("ECT KOY", ALL)]),
 ("hammersmith-city", "Hammersmith & City", "#F3A9BB", [
   ("HSC GHK SBM WLA@2008 LRD LAD WSP RYO PAH ERC BST GPS ESQ KSX FCN BBN MGT LVT ADE WPL SGN MED BWR BBB WHM PLW UPK EHM BKG", ALL)]),
 ("jubilee", "Jubilee", "#A0A5A9", [
   ("STM CPK QBY KBY WYP NDN DOH WIG KBN WHP FYR SWC SJW BST BND GPK WSM WLO SWK LNB BMY CWR CYF NGW CGT WHM STD", ALL)]),
 ("metropolitan", "Metropolitan", "#9B0056", [
   ("ALD LVT MGT BBN FCN KSX ESQ GPS BST FYR WYP PRD NKP HOH NHA PNR NWH NOW MPK RKW CYD CAL AMS", ALL),
   ("CAL CSM", ALL),
   ("MPK CXY WAF", ALL),
   ("HOH WHW RYL EAE RSM RSP ICK HGD UXB", ALL)]),
 ("northern", "Northern", "#000000", [
   ("EGW BTK CND HCL BTX GGN HTD BZP CFM CTN", ALL),
   ("HBT TAW WOP WFN FYC EFY HGT ACY TFP KSH CTN", ALL),
   ("FYC MHL", ALL),
   ("CTN MTC EUS WRR GDG TCR LSQ CHX EMB WLO KNG", ALL),
   ("CTN EUS KSX AGL ODS MGT BNK LNB BOR EAC KNG", ALL),
   ("KNG OVL SKW CPN CPC CPS BLM TBC TBY CSD SWN MDN", ALL),
   ("KNG 9400ZZNEUGST 9400ZZBPSUST", (2021, Y1))]),
 ("piccadilly", "Piccadilly", "#003688", [
   ("CKS OAK SGT ASG BDS WOG TPN MRH FPK ASL HWY CAR KSX RSQ HBN CGN LSQ PCC GPK HPC KNB SKS GTR ECT BSC HSD TNG ACT", ALL),
   ("ACT ECM NEN PKR ALP SUT SUH SHH RYL EAE RSM RSP ICK HGD UXB", ALL),
   ("ACT SEA NFD BOS OSY HWE HWC HWT HNX HR4 HRC HNX", ALL),
   ("HRC HR5", (2008, Y1))]),
 ("victoria", "Victoria", "#0098D4", [
   ("BXN SKW VXL PCO VIC GPK OXC WRR EUS KSX HAI FPK SVS TMH BLR WWL", ALL)]),
 ("waterloo-city", "Waterloo & City", "#95CDBA", [
   ("WLO BNK", ALL)]),
 ("east-london", "East London", "#EE7C0E", [
   ("WPL r:SHADWEL r:WAPPING r:RTHERHI CWR r:SURREYQ r:NWCRELL", (Y0, 2007)),
   ("r:SURREYQ r:NEWXGEL", (Y0, 2007))]),
 ("dlr", "DLR", "#00A4A7", [
   ("dl:BNK dl:SHA dl:LIM dl:WFE dl:WIQ dl:CAN dl:HEQ dl:SOQ dl:CLA dl:MUD dl:ISL dl:CUT dl:GRE dl:DEP dl:ELV dl:LEW", ALL),
   ("dl:TWG dl:SHA", ALL),
   ("dl:WFE dl:POP dl:WIQ", ALL),
   ("dl:POP dl:ALL dl:LDP@2007 dl:DEV dl:BOW dl:PUD dl:STD", ALL),
   ("dl:POP dl:BLA dl:EIN dl:CGT dl:RVC dl:CUS dl:PRE dl:RAL dl:BPK dl:CYP dl:GAL dl:BEC", ALL),
   ("dl:CGT dl:WSV dl:PDK dl:LCA dl:KGV", (2005, Y1)),
   ("dl:KGV dl:WLA", (2009, Y1)),
   ("dl:CGT dl:STL dl:WHM dl:ABR dl:SHS dl:STD dl:SIT", (2011, Y1))]),
 ("elizabeth", "Elizabeth", "#6950A1", [
   ("r:LIVSTLL r:STFD", (2015, 2021)),
   ("r:STFD r:MRYLAND r:FRSTGT r:MANRPK r:ILFORD r:SVNKNGS r:GODMAYS r:CHDWLHT r:ROMFORD r:GIDEAPK r:HRLDWOD r:BRTWOOD r:SHENFLD", (2015, Y1)),
   ("r:PADTLL r:ACTONML r:EALINGB r:WEALING r:HANWELL r:STHALL r:HAYESAH", (2018, Y1)),
   ("r:HAYESAH r:HTRWAPT r:HTRWTM4", (2018, Y1)),
   ("r:HTRWAPT r:HTRWTM5", (2022, Y1)),
   ("r:HAYESAH r:WDRYTON r:IVER r:LANGLEY r:SLOUGH r:BNHAM r:TAPLOW 9100MDNHEAD 9100TWYFORD 9100RDNGSTN", (2019, Y1)),
   ("r:PADTLL r:BONDST r:TOTCTRD r:FRNDXR r:LIVSTLL r:WCHAPXR r:CANWHRF r:CUSTMHS r:WOLWXR r:ABWDXR", (2022, Y1)),
   ("r:WCHAPXR r:STFD", (2022, Y1))]),
]

# ---- expand to per-year segments, then compress to year ranges ----------
missing = set()
out_lines = []
used = set()
for lid, lname, col, branches in LINES:
    segyears = {}  # (a,b) -> set of years
    for seq, (b0, b1) in branches:
        toks = seq.split()
        for y in range(b0, b1 + 1):
            stops = []
            for t in toks:
                c, _, since = t.partition("@")
                if since and y < int(since):
                    continue
                stops.append(code(c))
            for a, b in zip(stops, stops[1:]):
                k = (a, b) if a < b else (b, a)
                segyears.setdefault(k, set()).add(y)
    segs = []
    for (a, b), ys in sorted(segyears.items()):
        for c in (a, b):
            if c not in xy:
                missing.add(c)
            used.add(c)
        ys = sorted(ys)
        s = ys[0]
        for i in range(1, len(ys) + 1):
            if i == len(ys) or ys[i] != ys[i - 1] + 1:
                segs.append([a, b, s, ys[i - 1]])
                if i < len(ys):
                    s = ys[i]
    out_lines.append({"id": lid, "name": lname, "color": col, "segs": segs})

if missing:
    sys.exit("missing coordinates: " + ", ".join(sorted(missing)))

stations = {c: [round(xy[c][0] - OX), round(xy[c][1] - OY)] for c in sorted(used)}
json.dump({"years": [Y0, Y1], "origin": [OX, OY], "stations": stations, "lines": out_lines,
           "note": "Straight lines between stations. A year includes sections that opened or closed during it."},
          open(OUT, "w"), separators=(",", ":"))

# ---- report ------------------------------------------------------------
import math
for L in out_lines:
    longest = max(L["segs"], key=lambda s: math.dist(xy[s[0]], xy[s[1]]))
    d = math.dist(xy[longest[0]], xy[longest[1]])
    print(f'{L["name"]:36s} segs={len(L["segs"]):3d} longest={d/1000:5.1f} km  {names[longest[0]][:28]} - {names[longest[1]][:28]}')
for y in (2000, 2007, 2008, 2011, 2017, 2026):
    n = sum(1 for L in out_lines for s in L["segs"] if s[2] <= y <= s[3])
    print(y, "segments", n)
print("stations", len(stations))
