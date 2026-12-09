# Parts Finder

A search launcher for Toyota, Nissan and Mitsubishi 4x4 and classic car parts.

Pick the car, year, trim, chassis code (like FZJ100) and part, or paste a part number, and it opens the search of about 40 shops and marketplaces that sell car parts: Amazon, Dubizzle and OpenSooq car parts sections, Haraj, eBay in many countries, Yahoo Auctions Japan, Mercari, Rakuten, Kleinanzeigen, AliExpress, Alibaba and more. Sites that mostly show whole cars, and catalogues that need a part number, appear only once a part number is typed. Search words are translated into English, Japanese, Arabic and German, and each source is tagged left- or right-hand drive, with warnings where a part may not fit a GCC car or needs a UAE conformity certificate to import.

**Use it:** https://daadbonmw.github.io/parts-finder/

## Automatic eBay results

`ebay_search.py` pulls live listings from eBay in 12 countries into one page, through eBay's official Browse API. Python 3 only, no extra packages.

1. Make a free account at https://developer.ebay.com and create a Production keyset.
2. In PowerShell, with your own keys, then open a new PowerShell window:
   ```
   setx EBAY_CLIENT_ID "your App ID"
   setx EBAY_CLIENT_SECRET "your Cert ID"
   ```
3. Copy the command Parts Finder shows under "Automatic eBay results" and run it in the folder with the script, for example:
   ```
   python ebay_search.py --en "Land Cruiser 100 Clutch kit" --de "Land Cruiser 100 Kupplungssatz" --car "Land Cruiser 100"
   ```

`python ebay_search.py --selftest` checks the script without contacting eBay. Never put your keys in this repository.
