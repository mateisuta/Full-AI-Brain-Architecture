import threading

# Create a Thread-Local storage object.
# Data stored here is completely isolated per CPU thread. 
# This guarantees that two Telegram users messaging Pablo at the same time 
# will never overwrite each other's Chat ID.
local_data = threading.local()
