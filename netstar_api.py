import requests



#NetSTAR API client for fetching webpage title, SSL certificate info, and IP information for a given host.
BASE_URL = "https://w4.netstar.dev" 


def get_title(host):
    '''Fetches the title of the webpage for the given host using NetSTAR API.'''
    try:
        endpoint = f"{BASE_URL}/title"
        r = requests.post(endpoint, json={"host": host})
        print("Successfully fetched title data")
        print(r.status_code)
        return r.json()
    except Exception as e:
        print(f"error in title api: {e}")


def get_cert(host):
    '''Fetches the SSL certificate information for the given host using NetSTAR API.'''
    try:
        endpoint = f"{BASE_URL}/cert"
        r = requests.post(endpoint, json={"host": host})
        print("Successfully fetched certificate data")
        return r.json()
    except Exception as e: 
        print(f"error in certificate api: {e}")


def get_ip_info(host):
    '''Fetches the IP information for the given host using NetSTAR API.'''
    try:
        endpoint = f"{BASE_URL}/ip-info"
        r = requests.post(endpoint, json={"host": host})
        print("Successfully fetched IP info data")  
        return r.json()
    except Exception as e:
        print(f"error in ip info api: {e}")