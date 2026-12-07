import sqlite3
import time
from datetime import datetime
import urllib.request


api_nodes = ["testnet5.p2poolv2.org", "172.245.254.72"]
end_points = ["chain_info", "peers"]

def peer_query(ip, end_points):
    responses = []
    expected_requests = 0
    for end_point in end_points:
        expected_requests+=1
        for protocol in ("https://", "http://"):
            try:
                print(f"[{int(time.time())}] GET " + protocol + ip + "/" + end_point)
                response = urllib.request.urlopen(protocol + ip + "/" + end_point)
                responses.append(response.read().decode("utf-8"))
                break
            except urllib.error.URLError:
                pass
        if expected_requests != len(responses):
            responses.append("0x61000073") # HP
    return responses


db = sqlite3.connect("peer_logs.db")

db.execute("""
    CREATE TABLE IF NOT EXISTS peer_logs (
        time REAL,
        ip TEXT,
        chain_info TEXT,
        peers TEXT
    )
""")

records_count = db.execute("SELECT COUNT(*) FROM peer_logs").fetchone()[0]
print(f"Initialize database and {records_count} Records!")
db.commit()
db.close()

while True:
    now = datetime.now()
    if now.minute == 0 and now.second == 0: #  now.minute == 0 and now.second == 0:
        db = sqlite3.connect("peer_logs.db")
        print("\nOpened database and beginning routine.")

        for ip in api_nodes:
            data = peer_query(ip, end_points)
            if ip == "testnet5.p2poolv2.org":
                ip = "23.227.187.89"
            db.execute("INSERT INTO peer_logs (time, ip, chain_info, peers) VALUES (?, ?, ?, ?)", (time.time(), ip, data[0], data[1]))
        
        print("Closing and committing database...", end="")
        db.commit()
        db.close()
        print("Done!")
        time.sleep(1)
    else:
        time.sleep(0.1)
