import urllib.request
URL = "https://api.paid.example.invalid/v1/embed"

def main():
    for i in range(1000):
        urllib.request.urlopen(URL)   # paid, per call

if __name__ == "__main__":
    main()
