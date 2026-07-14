from ItemData import ItemData
import time
import requests


# Processing of data
def process_data(data):
    print('Procesing...')

    # get all information about the Items
    items = data['auctions']
    item = ItemData(items)
    
    print(item[0])

    return item


# Fetches Data after every update
timestamp_old = 0
while True:
    print('Fetching...')
    data = requests.get('https://api.hypixel.net/v2/skyblock/auctions_ended').json()
    timestamp = data['lastUpdated']

    if timestamp != timestamp_old:  # True if theres new data
        item = process_data(data)   # processes Information about Items
        timestamp_old = timestamp   # Updates the old Timestamp
        time.sleep(60)

    else:   # If theres no new data
        print('Waiting...')
        time.sleep(10)