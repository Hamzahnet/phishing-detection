| # | feature | group | plain-English meaning |
|---|---|---|---|
| 1 | length_url | URL | total number of characters in the address |
length_url: my extractor matches 99.9% (6 of 11,430 rows differ). In the differing rows the dataset's value is larger than the stored URL's length, and at least one stored URL is visibly truncated, so the dataset appears to have measured the full original URL.
| 2 | length_hostname | URL | number of characters in the domain part (e.g. www.bbc.co.uk) |
| 3 | ip | URL | 1 if the host is a raw IP address instead of a name |
| 4 | nb_dots | URL | number of "." characters |
| 5 | nb_hyphens | URL | number of "-" characters |
| 6 | nb_at | URL | number of "@" characters |
| 7 | nb_qm | URL | number of "?" characters |
| 8 | nb_and | URL | number of "&" characters |
| 9 | nb_or | URL | number of "\|" characters |
| 10 | nb_eq | URL | number of "=" characters |
| 11 | nb_underscore | URL | number of "_" characters |
| 12 | nb_tilde | URL | number of "~" characters |
| 13 | nb_percent | URL | number of "%" characters |
| 14 | nb_slash | URL | number of "/" characters |
| 15 | nb_star | URL | number of "*" characters |
| 16 | nb_colon | URL | number of ":" characters |
| 17 | nb_comma | URL | number of "," characters |
| 18 | nb_semicolumn | URL | number of ";" characters |
| 19 | nb_dollar | URL | number of "$" characters |
| 20 | nb_space | URL | number of spaces (or %20) |
| 21 | nb_www | URL | how many times "www" appears |
| 22 | nb_com | URL | how many times "com" appears |
| 23 | nb_dslash | URL | number of "//" sequences after the start (a redirect trick) |
| 24 | http_in_path | URL | 1 if "http" appears in the path part |
| 25 | https_token | URL | 1 if "https" appears somewhere other than the start (a fake "secure" cue) |
| 26 | ratio_digits_url | URL | digits divided by total length of the address |
| 27 | ratio_digits_host | URL | digits divided by length of the domain |
| 28 | punycode | URL | 1 if the domain uses punycode ("xn--", look-alike characters) |
| 29 | port | URL | 1 if an unusual port number is used |
| 30 | tld_in_path | URL | 1 if a domain ending like ".com" appears in the path |
| 31 | tld_in_subdomain | URL | 1 if a domain ending like ".com" appears in the subdomain |
| 32 | abnormal_subdomain | URL | 1 if the subdomain looks odd (like "w3" or "wwww") |
| 33 | nb_subdomains | URL | number of subdomains |
| 34 | prefix_suffix | URL | 1 if the domain contains a hyphen |
| 35 | random_domain | URL | 1 if the domain name looks randomly generated |
| 36 | shortening_service | URL* | 1 if the link uses a shortener (needs a list of shorteners) |
| 37 | path_extension | URL | 1 if the path ends in a file type like .exe or .txt |
| 38 | nb_redirection | PAGE? | number of redirects (may need following the link) |
| 39 | nb_external_redirection | PAGE? | number of redirects to other domains (same question) |
| 40 | length_words_raw | URL | number of words when the address is split on symbols |
| 41 | char_repeat | URL | longest run of a repeated character |
| 42 | shortest_words_raw | URL | length of the shortest word in the address |
| 43 | shortest_word_host | URL | length of the shortest word in the domain |
| 44 | shortest_word_path | URL | length of the shortest word in the path |
| 45 | longest_words_raw | URL | length of the longest word in the address |
| 46 | longest_word_host | URL | length of the longest word in the domain |
| 47 | longest_word_path | URL | length of the longest word in the path |
| 48 | avg_words_raw | URL | average word length in the address |
| 49 | avg_word_host | URL | average word length in the domain |
| 50 | avg_word_path | URL | average word length in the path |
| 51 | phish_hints | URL* | count of suspicious words (login, admin, etc.; needs a word list) |
| 52 | domain_in_brand | URL* | 1 if the domain is a known brand name (needs a brand list) |
| 53 | brand_in_subdomain | URL* | 1 if a brand name appears in the subdomain |
| 54 | brand_in_path | URL* | 1 if a brand name appears in the path |
| 55 | suspecious_tld | URL* | 1 if the domain ending is on a suspicious list |
| 56 | statistical_report | LOOKUP | checks the host or IP against published phishing statistics (the paper counts it as URL-based) |
| 57 | nb_hyperlinks | PAGE | number of links on the page |
| 58 | ratio_intHyperlinks | PAGE | share of links pointing to the same site |
| 59 | ratio_extHyperlinks | PAGE | share of links pointing to other sites |
| 60 | ratio_nullHyperlinks | PAGE | share of empty links (like "#") |
| 61 | nb_extCSS | PAGE | number of style files loaded from other sites |
| 62 | ratio_intRedirection | PAGE | share of internal links that redirect |
| 63 | ratio_extRedirection | PAGE | share of external links that redirect |
| 64 | ratio_intErrors | PAGE | share of internal links that return errors |
| 65 | ratio_extErrors | PAGE | share of external links that return errors |
| 66 | login_form | PAGE | 1 if the page has a login form |
| 67 | external_favicon | PAGE | 1 if the tab icon comes from another site |
| 68 | links_in_tags | PAGE | share of links inside meta, script and link tags |
| 69 | submit_email | PAGE | 1 if the form sends to an email address |
| 70 | ratio_intMedia | PAGE | share of images or media from the same site |
| 71 | ratio_extMedia | PAGE | share of images or media from other sites |
| 72 | sfh | PAGE | server form handler: 1 if the form submits to an empty or different place |
| 73 | iframe | PAGE | 1 if there's a hidden frame embedding another page |
| 74 | popup_window | PAGE | 1 if a popup asks for text input |
| 75 | safe_anchor | PAGE | share of anchor links that are unsafe (#, javascript) |
| 76 | onmouseover | PAGE | 1 if hovering changes the status bar (hides the real link) |
| 77 | right_clic | PAGE | 1 if right-click is disabled |
| 78 | empty_title | PAGE | 1 if the page has no title |
| 79 | domain_in_title | PAGE | 1 if the domain name appears in the page title |
| 80 | domain_with_copyright | PAGE | 1 if the domain appears with the copyright text |
| 81 | whois_registered_domain | LOOKUP | 1 if the domain has a public registration record |
| 82 | domain_registration_length | LOOKUP | days until the domain registration expires |
| 83 | domain_age | LOOKUP | how many days old the domain is |
| 84 | web_traffic | LOOKUP | popularity rank of the site |
| 85 | dns_record | LOOKUP | 1 if a DNS record exists for the domain |
| 86 | google_index | LOOKUP | 1 if Google has indexed the site |
| 87 | page_rank | LOOKUP | a page-importance score from an outside service |