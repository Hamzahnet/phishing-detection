from urllib.parse import urlparse
import re

def nb_com_feature(u):
    if ".com" in u:
        i = u.rfind(".com")
        u = u[:i] + u[i + 4:]
    return u.count("com")

HINTS = ["wp", "login", "includes", "admin", "content", "site", "images",
         "js", "alibaba", "css", "myaccount", "dropbox", "themes",
         "plugins", "signin", "view"]




SEP = r"[-./?=@&%:_]"


def split_words(text):
    return [w for w in re.split(SEP, text.lower()) if w]


def host_without_suffix(host):
    m = re.search(r"\.(?:com|co|org|net|ac|gov|edu)\.[a-z]{2}$", host)
    if m:
        return host[:m.start()]
    return host.rsplit(".", 1)[0] if "." in host else host



SEP = r"[-./?=@&%:_]"


def split_words(text):
    return [w for w in re.split(SEP, text.lower()) if w]


def host_without_suffix(host):
    m = re.search(r"\.(?:com|co|org|net|ac|gov|edu)\.[a-z]{2}$", host)
    if m:
        return host[:m.start()]
    return host.rsplit(".", 1)[0] if "." in host else host


def word_lengths(words):
    return [len(w) for w in words]


def stats(lengths):
    if not lengths:
        return 0, 0, 0, 0
    return len(lengths), min(lengths), max(lengths), sum(lengths) / len(lengths)


def extract_features(url):
    host = urlparse(url).hostname or ""   # the domain part, e.g. www.bbc.co.uk
    path = urlparse(url).path

    try:
        has_port = 1 if urlparse(url).port else 0
    except ValueError:
        has_port = 0

    p = urlparse(url)
    path_words = split_words(p.path + ("?" + p.query if p.query else ""))
    host_words = split_words(host_without_suffix(host))
    raw = word_lengths(host_words + path_words)
    hw = word_lengths(host_words)
    pw = word_lengths(path_words)


    return {
        "length_url": len(url),
        "nb_dots": url.count("."),
        "nb_hyphens": url.count("-"),
        "nb_at": url.count("@"),
        "nb_qm": url.count("?"),
        "nb_and": url.count("&"),
        "nb_or": url.count("|"),
        "nb_eq": url.count("="),
        "nb_underscore": url.count("_"),
        "nb_tilde": url.count("~"),
        "nb_percent": url.count("%"),
        "nb_slash": url.count("/"),
        "nb_star": url.count("*"),
        "nb_colon": url.count(":"),
        "nb_comma": url.count(","),
        "nb_semicolumn": url.count(";"),
        "nb_dollar": url.count("$"),
        "nb_space": url.count(" ") + url.count("%20"),

        # the six new ones
        "length_hostname": len(host),
        "ratio_digits_url": sum(c.isdigit() for c in url) / len(url),
        "ratio_digits_host": (sum(c.isdigit() for c in host) / len(host)) if len(host) > 0 else 0,
        "nb_www": url.count("www"),
        "nb_com": nb_com_feature(url),
        "punycode": 1 if "xn--" in url else 0,
        "ip": 1 if re.search(r"[0-9a-fA-F]{7,}", url) or re.search(r"\d{1,3}(\.\d{1,3}){3}", url) else 0,
        "nb_dslash": max(url.count("//") - 1, 0),
        "http_in_path": 1 if "http" in path.lower() else 0,
        "https_token": 0 if url.lower().startswith("https") else 1,
        "port": has_port,
        "prefix_suffix": 1 if re.search(r"https?://[^\-]+-[^\-]+/", url) else 0,
        "nb_subdomains": 1 if url.count(".") == 1 else (2 if url.count(".") == 2 else 3),
        "path_extension": 1 if re.search(r"\.(txt|exe|js)$", path.lower()) else 0,
        "length_words_raw": stats(raw)[0],
        "shortest_words_raw": stats(raw)[1],
        "longest_words_raw": stats(raw)[2],
        "avg_words_raw": stats(raw)[3],
        "shortest_word_host": stats(hw)[1],
        "longest_word_host": stats(hw)[2],
        "avg_word_host": stats(hw)[3],
        "shortest_word_path": stats(pw)[1],
        "longest_word_path": stats(pw)[2],
        "avg_word_path": stats(pw)[3],
        "phish_hints": sum(url.lower().count(h) for h in HINTS),
    }


if __name__ == "__main__":
    print(extract_features("http://paypal-secure.login.verify.com/account"))