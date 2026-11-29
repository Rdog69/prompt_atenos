"""The companies Rehearse knows about: one entry per company, so adding a company is data, not code.

Each entry points at the company's register (Atenos's seven CSV files), its economics config (parametric.Spec) and,
if one was run, a saved fresh-eyes AI read of the register. The profile text is written from the company's own files
(and says which), so nothing on the page is invented beyond what those files say.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


@dataclass
class Company:
    slug: str
    name: str
    tagline: str
    description: str
    case_date: str
    register_dir: str
    economics: str
    accent: str
    facts: list[tuple[str, str]]       # (label, value), from the company's own files
    money: str                         # how the company makes money, in plain words
    scarce: str                        # what is in short supply in this case
    on_the_table: str                  # the decisions leadership is about to take
    profile_source: str
    live_rehearsal: bool = False       # has hand-written AI actors and recorded live runs (Vireon only, so far)
    fresh_eyes: str = ""               # saved AI read of the register (JSON), if one was run
    extra: dict = field(default_factory=dict)

    @property
    def report_url(self) -> str:
        return f"/c/{self.slug}"


def _vireon_dir() -> str:
    return os.environ.get("VIREON_DATA", os.path.join(ROOT, "vireon_data", "vireon-data"))


COMPANIES: dict[str, Company] = {
    "vireon": Company(
        slug="vireon", name="Vireon",
        tagline="Industrial pumps, dosing equipment and separators",
        description=("Vireon makes pumping and dosing equipment and separators for water utilities and food processors, "
                     "and, in the US, lifecycle service contracts on what it installs. It is headquartered in Tampere, Finland, "
                     "operates in 11 countries and has set itself one strategy: grow internationally."),
        case_date="2026-11-23",
        register_dir=_vireon_dir(),
        economics=os.path.join(HERE, "companies", "vireon.json"),
        accent="#0b5e8e",
        facts=[("Revenue", "About €520M a year"),
               ("Customers", "Water utilities and food processors"),
               ("Footprint", "11 countries; engineering and final assembly in Tampere, Finland"),
               ("Plants", "Brno, Czechia assembles the separators for US orders (since Sep 2026)"),
               ("US route to market", "Distributor Harbor Ridge: 23% commission plus a 3% growth rebate"),
               ("People", "2,120 employees (end of Oct 2026)")],
        money=("In the US, Vireon earns twice on a customer: once on the equipment and again on the service contract that keeps it "
               "running. In the US it sells delivered duty paid through Harbor Ridge and is the importer of record, so "
               "any US tariff comes straight out of its own margin. Growth money is one 2027 spearhead budget of €6M, "
               "meant for one market."),
        scarce="Assembly hours at Brno, and the sales team's attention between the US and Southeast Asia.",
        on_the_table=("Whether to put the €6M 2027 spearhead budget into Southeast Asia, as the sales director "
                      "proposes, and how to answer a 15% US tariff on 11 open separator orders worth €6.2M."),
        profile_source="Atenos challenge case (fictional): company_profile.csv, sites.csv, people.csv",
        live_rehearsal=True,
        fresh_eyes=os.path.join(HERE, "companies", "fresh_eyes", "vireon.json"),
    ),
    "linden-quay": Company(
        slug="linden-quay", name="Linden Quay",
        tagline="Subscription software for small service businesses",
        description=("Linden Quay sells scheduling, billing and customer-records software to small service businesses "
                     "on subscription, and runs one-off implementation projects for its larger customers. It sells in "
                     "the United Kingdom, the home market in its plans, and is weighing how hard to push into the Nordics and Benelux."),
        case_date="2026-11-23",
        register_dir=os.path.join(HERE, "companies", "linden_quay"),
        economics=os.path.join(HERE, "companies", "linden_quay", "economics.json"),
        accent="#2f7d4f",
        facts=[("Product", "Scheduling, billing and customer records, sold as a subscription"),
               ("Customers", "Small service businesses; a few enterprise groups buy implementation projects"),
               ("Markets", "United Kingdom (home market in the plans), Nordics, Benelux"),
               ("Leadership", "7 people, led by CEO Mara Chen"),
               ("Running now", "Team plan price rise, accountant partner channel, annual prepayment offer"),
               ("Still open", "Wider automated support triage; a regional hosting option")],
        money=("Linden Quay's revenue recurs: a customer pays every month or year, at gross margins of 76-78% on new "
               "subscriptions in this model. The one-off implementation projects earn about 40% and are scheduled "
               "for 2027, separate from the December implementation pool. Growth money is a single €1.2M budget for 2027, "
               "split between the three markets."),
        scarce="Implementation hours: one December pool of 280 net hours serves both renewals and the partner launch.",
        on_the_table=("How to split the €1.2M 2027 growth budget between the UK, the Nordics and Benelux, whether to "
                      "pass a supplier cost rise on to its largest migration customer, and five decisions already in "
                      "the register (Team pricing, the partner channel, annual prepayment, support triage, regional "
                      "hosting)."),
        profile_source="Blind-test case written by Astra (fictional): README.md, economics.json, people.csv, decisions.csv",
        fresh_eyes=os.path.join(HERE, "companies", "fresh_eyes", "linden_quay.json"),
    ),
}


def get(slug: str) -> Company | None:
    return COMPANIES.get(slug)


# ---------------------------------------------------------------- logos (inline SVG, 32 x 32 grid)
# The film's mark (reel/film.js, sMeet): a gold replay ring with a play triangle, on navy. Same paths as media/brand/.
BRAND_MARK = "<path d='M27.86 -43.91A52 52 0 1 1 19.14 -48.35' fill='none' stroke='#d9b45b' stroke-width='9' stroke-linecap='round'/><path d='M40 -46L58 -30L34 -24' fill='none' stroke='#d9b45b' stroke-width='9' stroke-linecap='round' stroke-linejoin='round'/><path d='M-16 -24L26 0L-16 24z' fill='#d9b45b'/>"
BRAND_NAVY, BRAND_GOLD = "#0b1a33", "#d9b45b"
_FAVICON = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='-80 -80 160 160'><rect x='-80' y='-80' width='160' height='160' "
            f"rx='34' fill='{BRAND_NAVY}'/>{BRAND_MARK}</svg>")
SITE = "https://rehearse-ochre.vercel.app"


def head_meta(title: str, description: str = "AI plays the customers, rivals, partners and your own people. Code computes every euro.") -> str:
    """Favicon, theme colour and share preview (the film's end card) for every page's <head>."""
    from urllib.parse import quote
    import html as _h
    t, d = _h.escape(title, quote=True), _h.escape(description, quote=True)
    return (f"<link rel='icon' type='image/svg+xml' href=\"data:image/svg+xml,{quote(_FAVICON)}\">"
            f"<meta name='theme-color' content='{BRAND_NAVY}'><meta name='description' content='{d}'>"
            f"<meta property='og:title' content='{t}'><meta property='og:description' content='{d}'>"
            f"<meta property='og:image' content='{SITE}/media/cover-16x9.png'><meta property='og:type' content='website'>"
            "<meta name='twitter:card' content='summary_large_image'>")


def _tile(fill: str, inner: str, size: int, title: str) -> str:
    return (f"<svg class='logo' width='{size}' height='{size}' viewBox='0 0 32 32' role='img' aria-label='{title}'>"
            f"<rect width='32' height='32' rx='8' fill='{fill}'/>{inner}</svg>")


def logo(slug: str, size: int = 28) -> str:
    if slug == "vireon":   # a V that holds a drop: water through equipment
        inner = ("<path d='M8.5 9 L16 24 L23.5 9' fill='none' stroke='#fff' stroke-width='3.2' stroke-linecap='round' "
                 "stroke-linejoin='round'/><path d='M16 8.6c1.7 2.4 2.4 3.6 2.4 4.7a2.4 2.4 0 0 1-4.8 0c0-1.1.7-2.3 "
                 "2.4-4.7z' fill='#9fd8f5'/>")
        return _tile("#0b5e8e", inner, size, "Vireon")
    if slug == "linden-quay":  # a linden leaf: heart-shaped base, pointed tip, midrib and stem
        inner = ("<path d='M16 5.5C21.8 9 26.4 13.8 24.8 20.4c-1.2 4.6-5.6 4.6-8.8 2.1-3.2 2.5-7.6 2.5-8.8-2.1C5.6 13.8 "
                 "10.2 9 16 5.5z' fill='#fff'/><path d='M16 8v19.5M16 14.2l4.6-2.6M16 18l5.4-1.8M16 14.2l-4.6-2.6"
                 "M16 18l-5.4-1.8' stroke='#2f7d4f' stroke-width='1.3' fill='none' stroke-linecap='round'/>")
        return _tile("#2f7d4f", inner, size, "Linden Quay")
    # Rehearse: the film's gold replay ring and play mark on navy
    return _tile(BRAND_NAVY, f"<g transform='translate(16 16) scale(0.19)'>{BRAND_MARK}</g>", size, "Rehearse")
