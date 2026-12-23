"""What may be copied from a shop sample onto a public catalog page: no contact details, no private people."""
import json, re

# columns that name or contact a person, or hold ids and links that lead to one
DENY = re.compile(
    r"e-?mail|phone|telephone|(^|_)tel(s|$|_)|mobile(?!(product|currency))|cell_?no|whats_?app|(^|[^a-z])fax|wechat|line_?id|telegram"
    r"|contact|byline|agent(?!s?count)|broker(?!age)|realtor(?!s?count)|lister|author|creator|reviewer|user(?!rating|view|score)|nick|login|avatar"
    r"|^owner(?!ship|count)|owners$|^(co)?hosts?$|^(co)?host(_?name|_?id|_?url|_?about|_?profile|_?picture)|(?<!best)(?<!best_)sell(er|ers)(?!type|rating|country|state|city|tier|level|count|positive|is)|^seller$"
    r"|^member(?!_?price|_?discount)|person(?!al_?use|capacity)|personnel|staff|first_?name|last_?name|full_?name|customer|consumer|recruit|poster(?!url|image)|winner"
    r"|^org$|^web$|^lead(?!_?time|_?price)|founder|director(?!y|ies|der)|officer|executives?|social|instagram|facebookurl|linkedin(url|company)|twitter|feedbackurl|raw$|rawjson|_raw|payload|^data$|metadata",
    re.I)
JSON_DENY = re.compile(r'"[^"]*(e-?mail|phone|whats|contact|agent|broker|author|user_?name|nick|avatar|owner|reviewer|first_?name|last_?name|seller|person|host)[^"]*"\s*:\s*(?!null|false|""|\[\]|\{\})', re.I)
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+\s?(?:@|\[at\]|\(at\))\s?[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
PHONE = re.compile(r"(?<![\w/.,:=&?%-])(?:\+|00)?\(?\d{1,4}\)?(?:[\s.-]\(?\d{2,5}\)?){2,5}(?![\w/.-]*\w)|(?<![\w/.,:=&?%-])\+\d{9,14}(?!\w)")
NOT_EMAIL = re.compile(r"^git@|@\d+x\.|\.(png|jpe?g|webp|gif|svg)$", re.I)
HIDDEN = {"(hidden in sample)", "[hidden in preview]", "[REDACTED]"}  # what the shop and the gateways write in place of a value
DATEISH = re.compile(r"^\d{4}[-./ ]\d{1,2}[-./ ]\d{1,2}|^\d{1,2}[-./ ]\d{1,2}[-./ ]\d{4}")

# products whose rows describe individual people: the page links to the shop file and copies no rows
PEOPLE = {"realtor-agents", "taskrabbit-taskers", "allovoisins-providers", "propwire-property-records"}


def denied(col):
    return bool(DENY.search(col))


def _phone(m):
    v, digits = m.group(0), re.sub(r"\D", "", m.group(0))
    before = m.string[max(0, m.start() - 18):m.start()]
    if len(digits) < 8 or DATEISH.match(v): return v
    likely = v[0] in "+0(" or re.fullmatch(r"\d{3}[-. ]\d{3}[-. ]\d{4}", v) or re.search(r"\btel|(?<!i)phone|call|whats|mobile|fax|contact", before, re.I)
    return "[number removed]" if likely else v


def mask(text):
    t = EMAIL.sub(lambda m: m.group(0) if NOT_EMAIL.search(m.group(0)) else "[email removed]", text)
    if re.search(r"[^\W\d_]", t) and not t.startswith(("http://", "https://")):
        t = PHONE.sub(_phone, t)
    return t


def blank(v):
    if v in ("", "[]", "{}", "null"): return True
    if v[:1] not in "[{": return False
    try: o = json.loads(v)
    except ValueError: return False
    def filled(x):
        if isinstance(x, dict): return any(filled(y) for y in x.values())
        if isinstance(x, list): return any(filled(y) for y in x)
        return x not in (None, "", False)
    return not filled(o)


def clean(headers, rows):
    """-> (headers, rows, n_hidden, n_empty): columns that are safe to show and have a value in the shown rows."""
    keep, hidden, empty = [], 0, 0
    for i, h in enumerate(headers):
        vals = [(r[i] if i < len(r) else "").strip() for r in rows]
        if denied(h) or any(v[:1] in "[{" and JSON_DENY.search(v) for v in vals if v):
            hidden += 1
        elif all(blank(v) for v in vals):
            empty += 1
        elif all(blank(v) or v in HIDDEN for v in vals):
            hidden += 1
        else:
            keep.append(i)
    return [headers[i] for i in keep], [[mask(r[i] if i < len(r) else "") for i in keep] for r in rows], hidden, empty
