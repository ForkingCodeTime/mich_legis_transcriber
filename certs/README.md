# Why this exists

house.mi.gov serves an incomplete TLS chain (missing intermediate CA).
This bundle is passed to yt-dlp via --ca-certs for House downloads only.
To refresh after cert rotation: Firefox → padlock → View Certificate → Download PEM (chain).
