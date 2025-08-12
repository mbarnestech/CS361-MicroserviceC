# external imports
import os
import zmq
from dotenv import load_dotenv
import sys

success = "success"
invalid_input = "invalid input"

def get_env_variables():
    load_dotenv()
    socket_number = os.getenv("PORT_C")
    return socket_number

def set_up_server(socket_number):
    context = zmq.Context()
    socket = context.socket(zmq.REP)  # REP is the reply socket
    socket.bind(f"tcp://*:{socket_number}")
    print(f"Statistics Service listening on tcp://*:{socket_number}...")
    return socket
    
def parse_message(message):
    time = 0
    completed = 0
    task_names = []
    if message["action"] == "stats":
        tc_lists = message["lists"]
        for list in tc_lists:
            if len(list) != 3:
                continue
            if list[2] == "Completed":
                time += float(list[1])
                completed += 1
                task_names.append(list[0])
        status = success
    elif message["action"] == "exit":
        print("Goodbye")
        sys.exit(0)
    else:
        status = invalid_input
    return status, time, completed, task_names


if __name__ == "__main__":
    socket_number = get_env_variables()
    socket = set_up_server(socket_number)

    while True:
        # get and parse message
        message = socket.recv_pyobj()
        status, time, completed, task_names = parse_message(message)
        socket.send_pyobj({"status": status, "time": time, "completed": completed, "task_names": task_names})