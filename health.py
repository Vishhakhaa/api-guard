import requests
import time
from datetime import datetime
import json
import os

# userUrl=input("Enter URL: ")
urls = ["https://google.com", "https://github.com", "https://invalid-url-example.com", "https://httpbin.org/status/404"]

health_history=[]
path="history.json"

def check_url(userUrl):
    health_details={}
    try:
        health=""
        start_time=time.time()
        response = requests.get(userUrl, timeout=5)
        checked_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        end_time=time.time()
        response_time=end_time-start_time 

        total_response_time=round(response_time, 2)

        # print(f"For {userUrl}")
        if response.status_code>=200 and response.status_code<300:
            health="Healthy"
            # print("Healthy")
        else:
            health="Unhealthy"
            # print("Unhealthy")
        # print(response.status_code,'res')
        # print(f"Response time: {total_response_time} seconds")
        health_details["url"]=userUrl
        health_details["status_code"]=response.status_code
        health_details["health"]=health
        health_details["response_time"]=total_response_time
        health_details["checked_at"]=checked_at
        health_details["error"]=None

        return health_details
    except requests.exceptions.RequestException as e:
        checked_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        health_details["url"]=userUrl
        health_details["status_code"]=None
        health_details["health"]="Unhealthy"
        health_details["response_time"]=None
        health_details["checked_at"]=checked_at
        health_details["error"]=str(e)

        print(f"Unexpected error for url {userUrl}: {e}")
        return health_details
        
def load_history():
    if not os.path.exists(path):
        return []

    try:
        with open(path, "r") as file:
            data = json.load(file)
            return data
    except json.JSONDecodeError as e:
        print(f"Error: History file is corrupted: {e}")
        return None

def save_history(data):
    with open(path, "w") as file:
        json.dump(data, file, indent=4)
        print("Data updated successfully")

def generate_summary(health_history):
    total_urls_checked = len(health_history)
    total_healthy_count=sum(1 for num in health_history if num["health"]=="Healthy")
    total_unhealthy_count=sum(1 for num in health_history if num["health"]=="Unhealthy")
    total_requests=sum(1 for num in health_history if num["status_code"] is not None )

    if total_requests>0:
        average_response_time=sum(num["response_time"] for num in health_history if num["status_code"]is not None )/total_requests
    else:
        average_response_time=None

    if total_urls_checked>0:
        health_percentage=(total_healthy_count/total_urls_checked)*100
    else:
        health_percentage=0

    return{
        "total": total_urls_checked,
        "healthy":total_healthy_count,
        "unhealthy":total_unhealthy_count,
        "health_percentage": round(health_percentage, 2),
        "average_response_time": round(average_response_time, 2)
            if average_response_time is not None
            else None
    }

    # print("===== Monitoring Summary =====")
    # print(f"Total URLs checked: {total_urls_checked}")
    # print(f"Healthy: {total_healthy_count}")
    # print(f"Unhealthy: {total_unhealthy_count}")
    # print(f"Health percentage: {health_percentage:.2f}%")
    # if average_response_time is not None:
    #     print(f"Average response time: {average_response_time:.2f} seconds")
    # else:
    #     print("Average response time: N/A")


# health_details={
#     "url":"https://www.google.com",
#     "status_code": 200,
#     "health":"Healthy",
#     "response_time":0.35,
#     "checked_at":"2026-10-12 10:30:00",
#     "error":None
# }

def main():
    for userUrl in urls:
        url_details=check_url(userUrl)
        health_history.append(url_details)
        # print(f"Unexpected error for url {userUrl}: {e}")

    data=load_history()
    print(data)
    if data is not None:
        data.extend(health_history)
        save_history(data)
    else:
        print("History was not saved to protect the corrupted file.")
        
    summary=generate_summary(health_history)
    print(summary)

if __name__ == "__main__":
    main()