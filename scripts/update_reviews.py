#!/usr/bin/env python3
"""Atualiza as avaliações do Google na home (index.html).

Roda no GitHub Actions uma vez por dia (.github/workflows/reviews.yml).
Lê a chave em GOOGLE_PLACES_KEY e nunca a imprime.
Só mexe no bloco entre <!-- reviews:start --> e <!-- reviews:end -->,
na nota/contagem da seção, no número do topo e no aggregateRating do JSON-LD.
"""
import html, json, os, re, sys, urllib.request, urllib.parse

KEY = os.environ.get("GOOGLE_PLACES_KEY", "").strip()
PLACE_ID = os.environ.get("PLACE_ID", "").strip()
QUERY = "Agência Blueberry Growth and Performance Jundiaí"
FILE = "index.html"
MIN_STARS = 4      # só mostra avaliações com 4 ou 5 estrelas
MIN_SHOWN = 3      # com menos que isso, mantém os depoimentos atuais


def call(url, fields, body=None):
    req = urllib.request.Request(url, method="POST" if body else "GET",
        data=json.dumps(body).encode() if body else None,
        headers={"X-Goog-Api-Key": KEY, "X-Goog-FieldMask": fields,
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")
        sys.exit(f"Erro {e.code} da Places API: {msg[:500]}")


def num(x):
    return f"{x:.1f}".replace(".", ",")


def stars(n):
    n = max(0, min(5, int(round(n))))
    return "★" * n + "☆" * (5 - n)


def main():
    if not KEY:
        sys.exit("GOOGLE_PLACES_KEY não definida.")
    pid = PLACE_ID
    if not pid:
        # Text Search só com o ID: SKU "IDs Only", sem custo.
        r = call("https://places.googleapis.com/v1/places:searchText",
                 "places.id", {"textQuery": QUERY, "languageCode": "pt-BR"})
        places = r.get("places") or []
        if not places:
            sys.exit("Perfil não encontrado na busca.")
        pid = places[0]["id"]
    d = call(f"https://places.googleapis.com/v1/places/{urllib.parse.quote(pid)}?languageCode=pt-BR",
             "id,displayName,rating,userRatingCount,googleMapsUri,reviews")
    name = (d.get("displayName") or {}).get("text", "")
    print(f"Perfil: {name} | place_id {d.get('id')} | nota {d.get('rating')} | {d.get('userRatingCount')} avaliações")
    if "blueberry" not in name.lower():
        sys.exit("O perfil encontrado não é o da Blueberry; nada foi alterado.")

    rating = float(d.get("rating") or 0)
    count = int(d.get("userRatingCount") or 0)
    maps = d.get("googleMapsUri") or ""
    s = open(FILE, encoding="utf-8").read()
    orig = s

    if rating and count:
        s = re.sub(r'(<div class="rating"><span class="stars">)[^<]*(</span><span>)[^<]*(</span>)',
                   lambda m: f"{m[1]}{stars(rating)}{m[2]}{num(rating)} · {count} avaliações no Google{m[3]}", s, 1)
        s = re.sub(r'(<div class="stat"><b>)[\d,]+( <em>★</em></b><span>nota no Google, em )\d+( avaliações)',
                   lambda m: f"{m[1]}{num(rating)}{m[2]}{count}{m[3]}", s, 1)
        s = re.sub(r'("aggregateRating":\{"@type":"AggregateRating","ratingValue":")[^"]*(","reviewCount":")[^"]*(")',
                   lambda m: f"{m[1]}{rating:g}{m[2]}{count}{m[3]}", s, 1)

    revs = []
    for r in d.get("reviews") or []:
        text = ((r.get("text") or r.get("originalText") or {}).get("text") or "").strip()
        if not text or (r.get("rating") or 0) < MIN_STARS:
            continue
        a = r.get("authorAttribution") or {}
        revs.append((text, a.get("displayName") or "Cliente", a.get("uri") or "",
                     r.get("rating") or 5, r.get("relativePublishTimeDescription") or ""))

    if len(revs) >= MIN_SHOWN:
        out = []
        for text, author, uri, st, when in revs[:5]:
            t = html.escape(re.sub(r"\s+", " ", text))
            au = html.escape(author)
            who = f'<a href="{html.escape(uri)}" target="_blank" rel="noopener nofollow">{au}</a>' if uri else au
            small = "Avaliação no Google" + (f" · {html.escape(when)}" if when else "")
            out.append(f'      <figure class="rev reveal"><div class="stars">{stars(st)}</div><p>"{t}"</p>'
                       f'<figcaption class="who"><span class="av">{html.escape(author[:1].upper())}</span>'
                       f'<div><b>{who}</b><small>{small}</small></div></figcaption></figure>')
        block = "\n".join(out)
        s, n = re.subn(r"(<!-- reviews:start -->\n).*?(\n\s*<!-- reviews:end -->)",
                       lambda m: m[1] + block + m[2], s, 1, flags=re.S)
        if not n:
            sys.exit("Marcadores <!-- reviews:start/end --> não encontrados.")
    else:
        print(f"Só {len(revs)} avaliações com texto e {MIN_STARS}+ estrelas; depoimentos mantidos.")

    if maps:
        s = re.sub(r'(<a class="rev reveal" href=")[^"]*(")', lambda m: m[1] + html.escape(maps) + m[2], s, 1)

    if s != orig:
        open(FILE, "w", encoding="utf-8").write(s)
        print("index.html atualizado.")
    else:
        print("Nada mudou.")


if __name__ == "__main__":
    main()
