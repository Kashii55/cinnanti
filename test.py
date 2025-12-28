import requests

proxy = "Enter Your Proxy Here with Port and Premium and Custom Headers"
url = "https://www.superpages.com/cincinnati-oh/bpp/legend-community-church-578412473"

r = requests.get(url, proxies={"http": proxy, "https": proxy}, timeout=30, verify=False)
print(r.status_code)
print(r.headers)
print(r.text[:2000])
