"""Practice client of the UI/UX Design with AI internship, Level 2 Explorer (CareerByteCode). Plain Python 3, offline.
The same small business as Level 1 liked the new checkout. Now they want the WHOLE app (home, search, product, cart,
checkout, order tracking) to feel like one product: a navigation people understand, components with every state,
layouts for phone, tablet and laptop, accessibility, dark mode, motion, and a design system developers can build from.
Draw every screen in Figma (free); these scripts check what a computer can check. Every set (1-20) is its own client.
llm() is an offline stand-in for an AI design helper (set LLM_API_URL, LLM_API_KEY and LLM_MODEL for a real model)."""
import json, math, os, random, urllib.request

APPS = ["Anna Bakery", "Kumar Mobiles", "Green Leaf Cafe", "Sri Textiles", "Book Nook", "Fresh Mart", "Spark Electricals",
        "Glow Salon", "Fit Zone", "Paws Pet Store", "Toy Planet", "Sweet Spot", "Print Hub", "Cycle World", "Herbal Care",
        "Pizza Corner", "Shoe Box", "Craft Studio", "Tech Fix", "Flower Bay"]
CITIES = ["Chennai", "Madurai", "Bengaluru", "Coimbatore", "Pune", "Hyderabad", "Kochi", "Mumbai", "Delhi", "Jaipur",
          "Lucknow", "Kolkata", "Ahmedabad", "Mysuru", "Trichy", "Chandigarh", "Indore", "Goa", "Vizag", "Puducherry"]
CARDS = {  # card: the group most people put it in (the truth the card sort should find)
    "Track my order": "Orders", "Past orders": "Orders", "Return an item": "Orders", "Invoice": "Orders",
    "Offers": "Shop", "New arrivals": "Shop", "Categories": "Shop", "Search": "Shop", "Wishlist": "Shop",
    "Saved addresses": "Account", "Payment methods": "Account", "Profile": "Account", "Notifications": "Account",
    "Chat with us": "Help", "FAQ": "Help", "Return policy": "Help"}
STATES = ["default", "hover", "pressed", "focus", "disabled", "error", "loading"]
NEEDS = {"button": ["default", "hover", "pressed", "focus", "disabled", "loading"], "input": ["default", "focus", "disabled", "error"],
         "checkbox": ["default", "focus", "disabled"], "card": ["default", "hover", "focus"], "tab": ["default", "focus", "pressed"]}


def shop(s):
    s = max(1, min(20, int(s))); r = random.Random(9100 + s)
    return {"set": s, "biz": APPS[s - 1], "city": CITIES[s - 1], "kind": "small business app growing from one screen to a whole app",
            "brand": ["#E11D48", "#7C3AED", "#0F766E", "#2563EB", "#CA8A04", "#16A34A"][s % 6], "screens": 6}


def card_sort(s):
    """An open card sort with 14 people: [{person: [[cards of group 1], [cards of group 2], ...]}]. Most follow CARDS, some don't."""
    r = random.Random(9200 + int(s)); out = []; groups = sorted(set(CARDS.values()))
    for k in range(14):
        g = {}
        for c, truth in CARDS.items():
            pick = truth if r.random() < 0.78 else r.choice(groups)
            g.setdefault(pick, []).append(c)
        out.append({"person": f"P{k + 1}", "groups": sorted(g.values())})
    return out


def tree(s):
    """The navigation of the CURRENT app (before your redesign): {tab: [items]}."""
    return {"Home": ["Offers", "New arrivals", "Track my order"], "Menu": ["Categories", "Search", "Wishlist", "FAQ"],
            "More": ["Past orders", "Return an item", "Invoice", "Saved addresses", "Payment methods", "Profile", "Notifications", "Chat with us", "Return policy"]}


def tree_test(s, version="old"):
    """A tree test: 10 people try 6 tasks. Returns [{task, person, path, success, direct}] for the old or the new navigation."""
    r = random.Random(f"tt-{s}-{version}"); tasks = ["Track my order", "Return an item", "Payment methods", "Offers", "Chat with us", "Invoice"]
    out = []
    for t in tasks:
        hard = {"old": {"Return an item": 0.45, "Invoice": 0.4, "Payment methods": 0.55, "Chat with us": 0.5}, "new": {}}[version].get(t, 0.88)
        for p in range(10):
            ok = r.random() < hard; direct = ok and r.random() < (0.8 if version == "new" else 0.6)
            out.append({"task": t, "person": f"P{p + 1}", "success": ok, "direct": direct})
    return out


def journey(s):
    """The customer journey: [{stage, feeling (-3 to +3), quotes, people who drop here}]."""
    r = random.Random(9300 + int(s))
    stages = ["Find the app", "Look around", "Search", "Product page", "Cart", "Checkout", "Wait for delivery", "Return"]
    q = {"Search": "Search did not find 'choco cake', only 'chocolate cake'", "Product page": "No photo of the size, so I was not sure",
         "Wait for delivery": "No updates, I had to call the shop", "Return": "I could not find how to return it",
         "Cart": "The cart forgot my items", "Checkout": "Better than before, quick now", "Look around": "Too many offers at once"}
    return [{"stage": st, "feeling": r.randint(-3, 3) if st not in q else r.choice([-3, -2, -2, -1]) if st != "Checkout" else 2,
             "quote": q.get(st, ""), "drop": r.randint(2, 12) if st in q and st != "Checkout" else r.randint(0, 3)} for st in stages]


def screens(s):
    """The developer's current build of the 6 screens as a spec: {screen: [elements]}. Each element has type, name, w, h,
    x, y (px on a 360 wide phone), fg, bg, font, states (the states drawn), label (for inputs), alt (for images), tab (focus order)."""
    r = random.Random(9400 + int(s)); C = shop(s); out = {}
    blues = [C["brand"], "#1D4ED8", "#2563EB", "#3B82F6"]
    for sc in ["Home", "Search", "Product", "Cart", "Checkout", "Tracking"]:
        els = []; y = 16
        for k in range(r.randint(6, 9)):
            t = r.choice(["button", "button", "input", "card", "image", "text", "checkbox", "tab"])
            w = r.choice([328, 328, 160, 156, 96]) if t != "checkbox" else r.choice([24, 44])
            h = {"button": r.choice([40, 44, 48]), "input": r.choice([44, 48]), "card": 120, "image": 160, "text": 20, "checkbox": w, "tab": 48}[t]
            el = {"type": t, "name": f"{sc.lower()}-{t}-{k + 1}", "w": w, "h": h, "x": 16 if w > 200 else r.choice([16, 20, 184]), "y": y,
                  "fg": r.choice(["#111827", "#111827", "#9CA3AF", "#FFFFFF"]), "bg": r.choice(blues) if t == "button" else "#FFFFFF",
                  "font": r.choice([14, 16, 16, 12, 18]), "radius": r.choice([4, 8, 8, 12, 6]), "tab": k + 1}
            if t == "button" and el["fg"] != "#FFFFFF" and r.random() < 0.7:
                el["fg"] = "#FFFFFF"
            if t in NEEDS:
                el["states"] = r.sample(NEEDS[t], r.randint(max(1, len(NEEDS[t]) - 3), len(NEEDS[t])))
            if t == "input":
                el["label"] = r.choice(["Name", "Phone", "Address", "Pincode", ""])
            if t == "image":
                el["alt"] = r.choice(["Product photo", "", "Shop logo"])
            els.append(el); y += h + r.choice([8, 12, 16, 16, 24])
        if r.random() < 0.4 and len(els) > 3:
            els[1]["tab"], els[2]["tab"] = els[2]["tab"], els[1]["tab"]      # focus order jumps
        out[sc] = els
    return out


def ab_test(s):
    """Checkout A (old) vs B (your Level 1 redesign), 2 weeks live: {variant: (visitors, orders)}."""
    r = random.Random(9500 + int(s)); va = r.randint(1800, 2600); vb = r.randint(1800, 2600)
    pa = r.uniform(0.028, 0.036); pb = pa + r.uniform(0.006, 0.014)
    return {"A": (va, round(va * pa)), "B": (vb, round(vb * pb))}


def lum(hexc):
    c = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    """WCAG contrast ratio of two #RRGGBB colours (1 to 21). Text needs 4.5, big text and icons 3."""
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return round((la + 0.05) / (lb + 0.05), 2)


def llm(system, user):
    """Offline stand-in for an AI design helper: gives 3 numbered short variants of the text asked for."""
    if os.environ.get("LLM_API_KEY") and os.environ.get("LLM_API_URL"):
        body = {"model": os.environ.get("LLM_MODEL", ""), "max_tokens": 200, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        req = urllib.request.Request(os.environ["LLM_API_URL"], json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": "Bearer " + os.environ["LLM_API_KEY"]})
        return json.load(urllib.request.urlopen(req, timeout=30))["choices"][0]["message"]["content"].strip()
    low = user.lower()
    bank = {"empty": ["Your cart is empty. Find something you love.", "Nothing here yet", "Oops! It seems that your shopping cart currently contains no items at all, please browse."],
            "search": ["No results for that. Try a shorter word.", "We found nothing matching your query parameters in our product database.", "No match. Check the spelling"],
            "track": ["Your order is on the way. It reaches you today.", "Shipment status: in transit (code 3)", "On the way"],
            "error": ["That pincode looks wrong. It has 6 digits.", "Invalid input", "Error 422: validation failed for field pincode"]}
    for k, v in bank.items():
        if k in low:
            return "\n".join(f"{i}. {t}" for i, t in enumerate(v, 1))
    return "1. Continue\n2. Next\n3. Proceed to the next step of the process"
