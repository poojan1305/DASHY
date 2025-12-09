# TWS API Integration Guide for Monitor Jobstreams

## New Design Structure

The monitor jobstreams feature has been redesigned to use:
1. **5 Hardcoded UKBA Schedules** - Defined in the `ukba_jobstreams_api` function
2. **TWS API Calls** - Made for each schedule via `fetch_tws_schedule_details()` function

## Implementation Steps

### Step 1: Add Helper Function
Add this function before `ukba_jobstreams_api`:

```python
def fetch_tws_schedule_details(system, schedule_name):
    """
    Fetch schedule details from TWS API for a specific schedule
    """
    # TODO: Replace with actual TWS API call
    # Example:
    # tws_api_url = "YOUR_TWS_API_ENDPOINT"
    # tws_headers = {
    #     "Authorization": "Bearer YOUR_TOKEN",
    #     "Content-Type": "application/json"
    # }
    # response = requests.get(tws_api_url, headers=tws_headers, params={
    #     "system": system,
    #     "schedule": schedule_name
    # })
    # tws_data = response.json()
    # 
    # Parse and return schedule details
    
    # Current implementation uses sample data
    # Replace with actual API parsing
```

### Step 2: Update ukba_jobstreams_api Function
Replace the hardcoded jobstreams array with:

```python
# Hardcoded 5 schedules for UKBA system
ukba_schedules = [
    'CCRAPSCWUKBCMDLY',
    'CCRAPSCWUKBCMDD',
    'CCRAPSCWUKBDAILY',
    'CCRAPSCWUKBDLYDT',
    'CCRAPSCWUKBOTM'
]

# Fetch details for each schedule from TWS API
jobstreams = []
for schedule_name in ukba_schedules:
    # Make TWS API call for each schedule
    schedule_details = fetch_tws_schedule_details('UKBA', schedule_name)
    jobstreams.append(schedule_details)
```

## Current Status
- Helper function structure is ready
- Function needs to be added to views.py
- Main function needs to be updated to use the new structure

