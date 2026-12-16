from urllib.parse import urlparse
import re

def nb_com_feature(u):
    if ".com" in u:
        i = u.rfind(".com")
        u = u[:i] + u[i + 4:]
    return u.count("com")

def extract_features(url):
    host = urlparse(url).hostname or ""   # the domain part, e.g. www.bbc.co.uk
    path = urlparse(url).path

    try:
        has_port = 1 if urlparse(url).port else 0
    except ValueError:
        has_port = 0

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
    }


if __name__ == "__main__":
    print(extract_features("http://paypal-secure.login.verify.com/account"))