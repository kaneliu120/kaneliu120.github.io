"""Columns the shop removes from every delivered file: keys that start with "_" and leadAbsences (shop repo,
fulfillment/internal/flatten.js, shouldStripKey), with its text form leadAbsencesSummary. The catalog does not
list or explain them. FIX holds the sentences that need new words once the column is gone."""
import re

COL = "leadAbsences"
TOK = r"`?(?:row\.)?leadAbsences(?:\.[\w.]+)?`?"
HAS = re.compile(COL)


FIX = [
    (" `leadAbsences` gives a reason, `not_on_list_page` (a search card; the agent or listing page carries it) or `not_verified` (often with a note), for each empty contact field except `web.website`, which Booli rows never fill.", ""),
    ("Check `leadAbsences` and run warnings. Since 13 November 2026, unconfirmable absences (`org` on agentless listings and `address` on agency/BRF pages) report `not_verified (...)` rather than `Not on source`.", "Check the run warnings."),
    ("Empty attributes and `leadAbsences` distinguish missing extraction from a verified absence on the site.", "Attributes that could not be extracted stay empty or are left out."),
    ("Inspect `detailSucceeded`, `detailErrorCode`, and `leadAbsences` (`gated` for rental-platform leads, `not_verified` when unconfirmed).", "Inspect `detailSucceeded` and `detailErrorCode`."),
    ("`emails` is `[]`, `web` has empty socials, and `leadAbsences` explains missing contacts (output values only).", "`emails` is `[]` and `web` has empty socials (output values only)."),
    ("`leadReveal`/`leadAbsences` distinguish established", "`leadReveal` distinguishes established"),
    ("### Management, verified contacts and `leadAbsences`", "### Management and verified contacts"),
    ("| `leadSource`, `leadAbsences`, `scrapedAt` | Contact provenance, absence codes and UTC collection timestamp. |", "| `leadSource`, `scrapedAt` | Contact provenance and UTC collection timestamp. |"),
    ("; `leadAbsences` explains whether each missing field is unpublished on the inspected page or unverified. Neither proves that", ". An empty field does not prove that"),
    ("Contact information is often empty; absence reasons distinguish unavailable, restricted and unverified.", "Contact information is often empty."),
    ("| `leadAbsences`, `quality` | Why fields are empty | `{\"emails\": \"not_collected (…)\"}` |", "| `quality` | Which fields are empty | `{\"missingFields\": {\"emails\": \"unavailable_in_surface\"}}` |"),
    ("`leadAbsences` says why a contact or location field is empty: `not_collected` (no such column), `not_verified` (this record did not return it) or `Not on source` (empty or a placeholder such as `N/A`). `quality.missingFields` holds `unavailable_in_surface` for `not_collected` and `not_present` for `Not on source`; `not_verified` has no entry there.", "`quality.missingFields` holds `unavailable_in_surface` when the source has no such column and `not_present` when the source value is empty or a placeholder such as `N/A`. A column that this record did not return has no entry there."),
    ("**No made-up data.** A field the source does not show stays empty, and `leadAbsences` says why.", "**No made-up data.** A field the source does not show stays empty."),
    ("Null when either coordinate is missing, with an absence reason in leadAbsences.geo.", "Null when either coordinate is missing."),
    ("Illustrative restaurant row (`phones` and `emails` are optional and typically empty on public surfaces, with reasons in `leadAbsences`):", "Illustrative restaurant row (`phones` and `emails` are optional and typically empty on public surfaces):"),
    ("Teléfonos y correos suelen venir vacíos: revisa `leadAbsences`.", "Teléfonos y correos suelen venir vacíos."),
    ("Failures or limits leave gaps in `leadAbsences`.", "Failures or limits leave gaps."),
    (", with `absenceReasons.emails = \"absent_on_site\"` (or `\"not_requested\"` when excluded via `fields`), and `leadAbsences` gives the readable reason.", ", with `absenceReasons.emails = \"absent_on_site\"` (or `\"not_requested\"` when excluded via `fields`)."),
    (" <code>leadAbsences</code> says why a contact field is empty.", ""),
    ("<code>leadAbsences</code> 写明联系方式为什么为空。", ""),
    ("<code>url</code>, and <code>leadAbsences</code>, which says why a contact field is empty.", "and <code>url</code>."),
    ("<code>url</code>，以及说明联系字段为何为空的 <code>leadAbsences</code>。", "<code>url</code>。"),
    # other wordings that promise the same column
    ("`not_on_platform` means unavailable publicly; `not_extracted` means a checked page lacked the field; `not_verified` means it was not checked successfully.", "An empty field does not prove that the listing has no such detail."),
    ("- Public agent contacts when available, with reasons for missing fields.", "- Public agent contacts when available."),
    ("unavailable contact details stay empty, with reasons where supplied.", "unavailable contact details stay empty."),
    ("### Contact and absence fields", "### Contact fields"),
    ("- Read attributable public contact clues, with reasons for missing values.", "- Read attributable public contact clues."),
    ("Missing fields stay empty, with contact absence reasons where available.", "Missing fields stay empty."),
    ("unavailable contact fields stay empty with absence reasons, rather than invented details.", "unavailable contact fields stay empty; no details are invented."),
    ("`not_verified` means not checked on this row; `Not on source: <evidence>` means the payload carried the key with an empty value. Email fields remain empty.", "Email fields remain empty."),
    ("absent source fields stay empty, with contact absence reasons where available.", "absent source fields stay empty."),
    ("Absence reasons indicate when a contact or location field is not available on this site. `phones` is empty", "`phones` is empty"),
    ("- Merchant addresses and coordinates when available, with reasons for missing contact fields.", "- Merchant addresses and coordinates when available."),
    ("named contacts or websites; inspect missing-field reasons.", "named contacts or websites."),
    ("Unavailable contact information stays empty with absence reasons rather than invented details.", "Unavailable contact information stays empty; no details are invented."),
    ("Absence reasons say why a contact field is empty. Destination deal cards", "Destination deal cards"),
    ("Unavailable values remain empty or absent, and contact fields can include absence reasons.", "Unavailable values remain empty or absent."),
    ("Unavailable fields remain empty; contact fields include absence reasons.", "Unavailable fields remain empty."),
    ("Missing phones and emails remain empty; available absence reasons help explain gaps.", "Missing phones and emails remain empty."),
    ("Absence reasons indicate when a contact field is unavailable on the site or remains unverified. Empty contact fields", "Empty contact fields"),
    ("; `not_extracted` does not prove the site lacks the information.", "; a missing value does not prove the site lacks the information."),
]


def reword(t):
    for a, b in FIX: t = t.replace(a, b)
    return t


def stripped(k):
    return isinstance(k, str) and (k.startswith("_") or k in (COL, COL + "Summary"))


def drop_keys(o):
    if isinstance(o, dict): return {k: drop_keys(v) for k, v in o.items() if not stripped(k)}
    if isinstance(o, list): return [drop_keys(v) for v in o]
    return o


CODE = r"`[^`\n]+`(?: \([^()\n]*\))?"
LIST = [
    (re.compile(rf"({CODE}), {TOK},? and ({CODE})"), r"\1 and \2"),
    (re.compile(rf"({CODE}), ({CODE}),? and {TOK}(?= (?:describe|distinguish)|[.;,]? ?(?:\n|$|[A-Z]))"), r"\1 and \2"),
    (re.compile(rf"({CODE}),? and {TOK}(?=\.|,| \()"), r"\1"),
    (re.compile(rf"{TOK} and (?={CODE})"), ""),
    (re.compile(rf"({CODE})/{TOK}"), r"\1"),
    (re.compile(rf"({CODE}), {TOK}(?=, )"), r"\1"),
    (re.compile(rf"{TOK}, (?={CODE})"), ""),
]
CLAUSE = [
    re.compile(rf"\s*\([^()\n]*{TOK}[^()\n]*\)"),
    re.compile(rf",? with [^,.;|\n]*\b(?:in|by) {TOK}(?=[.;)]|\s*$)"),
    re.compile(rf",? and (?:the reason is recorded in|check|read|see) {TOK}[^.;|\n]*(?=[.;]|\s*$)"),
    re.compile(rf",? and {TOK} (?:explain|give|mark|record|distinguish)s?[^.;|\n]*(?=[.;]|\s*$)"),
    re.compile(rf",? with an? [^,.;|\n]*in {TOK}(?=[.;]|\s*$)"),
]


def sentence_parts(t):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z`\"*¿¡])", t)


def clean_text(t):
    """The text without its mentions of the column: list items first, then clauses, then whole sentences."""
    t = reword(t)
    if not HAS.search(t): return t
    for rx, to in LIST: t = rx.sub(to, t)
    for rx in CLAUSE: t = rx.sub("", t)
    if not HAS.search(t): return t.strip() if not t.startswith((" ", "\t")) else t.rstrip()
    out = []
    for s in sentence_parts(t):
        if HAS.search(s):
            keep = [c for c in re.split(r";\s+(?![^()]*\))", s) if not HAS.search(c)]
            s = "; ".join(keep)
            if s and not re.search(r"[.!?:]$", s): s = s.rstrip(",") + "."
            if s and re.match(r"[a-z]", s): s = s[0].upper() + s[1:]
        if s.strip(): out.append(s)
    return " ".join(out)


def clean_md(md):
    out, skip, depth = [], None, 0
    for l in reword(md).split("\n"):
        h = re.match(r"(#+)\s", l)
        if depth:
            depth += l.count("{") - l.count("}")
            if not depth and not l.rstrip().endswith(",") and out: out[-1] = re.sub(r",\s*$", "", out[-1])
            continue
        if skip is not None:
            if not (h and len(h.group(1)) <= skip): continue
            skip = None
        if not HAS.search(l): out.append(l); continue
        if h:
            if re.search(r"^#+\s+(Why|What|How)\b", l): skip = len(h.group(1)); continue
            out.append(re.sub(rf"(?:,? and )?{TOK}", "", l).replace("()", "").rstrip()); continue
        if re.match(rf'\s*"{COL}":', l):
            depth = max(0, l.count("{") - l.count("}"))
            if not l.rstrip().endswith(",") and depth == 0 and out: out[-1] = re.sub(r",\s*$", "", out[-1])
            continue
        if l.lstrip().startswith("|"):
            c = l.strip().strip("|").split("|")
            if re.fullmatch(TOK, c[0].strip()): continue
            if HAS.search(c[0]): c[0] = " " + re.sub(rf",?\s*{TOK}", "", c[0]).strip().lstrip(", ") + " "
            c = [" " + clean_text(x.strip()) + " " if HAS.search(x) else x for x in c]
            if any(not x.strip() for x in c[:2]): continue
            out.append("|" + "|".join(c) + "|"); continue
        b = re.match(r"(\s*(?:[-*]|\d+\.)\s+)(.*)", l)
        pre, body = (b.group(1), b.group(2)) if b else ("", l)
        t = clean_text(body)
        if not t.strip() or re.fullmatch(r"\*\*[^*]+\*\*[.:]?", t.strip()): continue
        out.append(pre + t)
    return "\n".join(out)


def clean_schema(o):
    """dataset schema or gateway row fields: without the columns, their mentions in the descriptions removed"""
    if isinstance(o, dict):
        r = {}
        for k, v in o.items():
            if stripped(k): continue
            r[k] = clean_text(v) if k in ("description", "title") and isinstance(v, str) else clean_schema(v)
        return r
    if isinstance(o, list): return [clean_schema(v) for v in o if not stripped(v)]
    return o


def clean_record(r):
    for k in ("datasetFields", "openapi", "input"):
        if r.get(k): r[k] = clean_schema(r[k])
    if r.get("preview"): r["preview"] = drop_keys(r["preview"])
    if r.get("readme"): r["readme"] = clean_md(r["readme"])


def clean_product(q):
    """texts and field list the shop wrote for a product"""
    fl = q.get("fleet") or {}
    for c in (fl.get("copies") or {}).values():
        if c.get("descriptionHtml"): c["descriptionHtml"] = reword(c["descriptionHtml"])
    fa = fl.get("facts") or {}
    if fa.get("outputFields"): fa["outputFields"] = [f for f in fa["outputFields"] if not stripped(f)]
