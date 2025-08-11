"""
    Sample code for UDP Server with ClientThread class
    Python 3
    Usage: python3 server_udp.py 12000
    coding: utf-8
"""
from socket import *
from threading import Thread
import sys, select,os


if len(sys.argv) != 2:
    print("\n===== Error usage, python3 server_udp.py SERVER_PORT ======\n")
    exit(0)

serverHost = "127.0.0.1"
serverPort = int(sys.argv[1])
serverAddress = (serverHost, serverPort)


serverSocket = socket(AF_INET, SOCK_DGRAM)
serverSocket.bind(serverAddress)



# helper functions which do the actual work :

def user_authentication(username, password):
    with open("credentials.txt", "r") as f:
        credentials = f.readlines()
    
    for line in credentials:
        line = line.strip()
        if not line:
            continue
        
        file_username, file_password = line.split()
        if file_username == username:
            return file_password == password, True  # (user exists but password may or may not match)
    
    return False, False 


def create_user(username, password):
    with open("credentials.txt", "a") as f:
        f.write(f"{username} {password}\n")
    return True


def thread_exists(thread_title):
    return os.path.exists(thread_title)


def create_user_thread(thread_title,username):
    if thread_exists(thread_title):
        return False
    
    with open(thread_title, "w") as f:
        f.write(f"{username}\n")
    return True


def add_message(username,thread_title,message,upload = False):
    if not thread_exists(thread_title):
        return False

    total_message = 0
    with open(thread_title,'r') as file:
        lines = file.readlines()
        for line in lines[1:]:
            if line.split(" ",1)[0].isdigit():
                total_message+=1    

    try:
        with open(thread_title, "a") as f:
            if upload:
                f.write(f"{username} uploaded {message}\n")
            else:
                f.write(f"{total_message+1} {username}: {message}\n")
    except Exception as e:
        print(f"Error in writing to thread file: {e}")
        return False
    
    return True

def detect_line(thread_title):
    #information for each line in thread : (lineNumber,isMessage,message_number,message)
    line_info = []
    with open(thread_title, 'r') as file:
        lines = file.readlines()
    
    max_number = 0
    for i, line in enumerate(lines):
        if i == 0:
            line_info.append((i, False, None, line))
            continue
        
        parts = line.split(" ", 1)
        if parts[0].isdigit():
            line_info.append((i, True, int(parts[0]), line))
            if max_number<int(parts[0]):
                max_number = int(parts[0])
        else:
            line_info.append((i, False, None, line))
    return line_info,max_number
    # getting complex due to upload message  

def delete_message(username,thread_title,message_number):
    if not thread_exists(thread_title):
        return False, "Thread does not exist"
    
    try:
        line_info,max_number = detect_line(thread_title)
        
        try:
            number = int(message_number)
        except ValueError:
            return False, "Message number must be an integer"

        if number < 1 or number > max_number:
            return False, f"Message number {message_number} is invalid"
        
        line_to_delete = None
        for line in line_info:
            line_number, ismessage , msg_number, _ = line
            if ismessage and msg_number == number:
                line_to_delete = line_number
                break
        
        
        if line_to_delete is None:
            return False, f"Message number {message_number} not found in thread {thread_title}"
        
        with open(thread_title, 'r') as file:
            lines = file.readlines()
        
        msg_parts = lines[line_to_delete].split(" ", 2)
        msg_username = msg_parts[1].rstrip(":")

        
        if msg_username != username:
            return False, "Thread not created by you. You can only delete your own messages!!"
        
        del lines[number]

        # Updating message numbers

        message_number = 1
        for i in range(1, len(lines)):
            parts = lines[i].split(" ", 1)
            if parts[0].isdigit():
                lines[i] = f"{message_number} {parts[1]}"
                message_number += 1
                
        with open(thread_title, 'w') as file:
            file.writelines(lines)
        return True, f"Message {message_number} deleted from thread {thread_title}"
    
    except Exception as e:
        return False, f"Error deleting message: {e}"




def edit_message(username,thread_title,message_number,new_message):
    if not thread_exists(thread_title):
        return False, "Thread does not exist"

    try:
        line_info,max_number = detect_line(thread_title)

        try:
            number = int(message_number)
        except ValueError:
            return False, "Message number must be an integer"
        
        if number < 1 or number > max_number:
            return False, f"Message number {message_number} is invalid"

        line_to_edit = None
        for line in line_info:
            line_number, ismessage , msg_number, _ = line
            if ismessage and msg_number == number:
                line_to_edit = line_number
                break

        if line_to_edit is None:
            return False, f"Message number {message_number} not found in thread {thread_title}"
        
        with open(thread_title, 'r') as file:
            lines = file.readlines()
        
        msg_parts = lines[line_to_edit].split(" ", 2)
        msg_username = msg_parts[1].rstrip(":")
        
        if msg_username != username:
            return False, "Thread not created by you. You can only edit your own messages!!"
        
        
        lines[line_to_edit] = f"{number} {username}: {new_message}\n"

        with open(thread_title, 'w') as file:
            file.writelines(lines)
        return True, f"Message {message_number} edited in thread {thread_title}"

    except Exception as e:
        return False, f"Error editing message: {e}"



def list_threads():
    threads = []
    for filename in os.listdir("."):
        if not filename.endswith(".py") and not filename.endswith(".exe") and filename != "credentials.txt":
            threads.append(filename)
    return threads


def read_thread(thread_title):
    if not thread_exists(thread_title):
        return False
    try:
        with open(thread_title, 'r') as file:
            lines = file.readlines()
        
        thread_content = "".join(lines[1:])  # Skipping first line (username)
        return thread_content
    except Exception as e:
        print(f"Error reading thread: {e}")
        return False


def delete_thread(username,thread_title):
    if not thread_exists(thread_title):
        return False, "Thread does not exist"
    try:
        with open(thread_title, 'r') as file:
            lines = file.readlines()
        if lines[0].strip() != username:
            return False, "Error!!! Thread not created by you."
        
        os.remove(thread_title)

        for filename in os.listdir("."):
            if filename.startswith(f"{thread_title}-"):
                os.remove(filename)
        return True, f"Thread {thread_title} deleted successfully"
    except Exception as e:
        return False, f"Error deleting thread: {e}"

# ---------------------------------------------------------------------------------------------------------------------------------





class ClientThread(Thread):
    def __init__(self, clientAddress, serverSocket):
        Thread.__init__(self)
        self.clientAddress = clientAddress
        self.serverSocket = serverSocket
        self.clientAlive = False
        self.authentication = False
        self.username = None
        
        print("===== New thread created for: ", clientAddress)
        self.clientAlive = True
        
    def run(self):
        print(f"Thread started for {self.clientAddress}")
    
    def process_next_message(self):
        return ''
    
    def process_message(self, message):
        # All request from client is handled here......
        print(f"Processing message: {message} from {self.clientAddress}")
        
        if message == '':
            self.clientAlive = False
            print("===== the user disconnected - ", self.clientAddress)
        
        elif message == 'login':
            print("[recv] New login request")
            self.process_login()

        elif message.startswith('username:'):
            username = message.split(':', 1)[1]
            self.process_username(username)

        elif message.startswith('password:'):
            password = message.split(':', 1)[1]
            self.process_password(password)

        elif message.startswith('new_password:'):
            password = message.split(':', 1)[1]
            self.process_new_password(password)

        elif self.authentication and message.startswith('CRT '):
            thread_title = message[4:].strip()
            self.process_create_thread(thread_title)

        elif self.authentication and message.startswith('MSG '):
            threadtitle_msg = message[4:].strip()
            [thread_title,msg] = threadtitle_msg.split(" ",1)
            self.process_add_message(thread_title,msg)
            
        elif self.authentication and message.startswith('DLT '):
            threadtitle_msgNum = message[4:].strip()
            [thread_title,message_number] = threadtitle_msgNum.split(" ",1)
            self.process_delete_message(thread_title,message_number)

        elif self.authentication and message.startswith('EDT '):
            threadtitle_msgNum_msg = message[4:].strip()
            [thread_title,message_number,new_message] = threadtitle_msgNum_msg.split(" ",2)
            self.process_edit_message(thread_title,message_number,new_message)
        
        elif self.authentication and message == 'LST':
            self.process_list_threads()
        
        elif self.authentication and message.startswith('RDT '):
            thread_title = message[4:].strip()
            self.process_read_thread(thread_title)

        elif self.authentication and message.startswith('UPD '):
            thread_title,filename = message[4:].strip().split(" ", 1)
            print(f"[recv] Upload request for '{thread_title}' from '{self.username}'")
            self.process_upload(thread_title, filename)
        
        elif self.authentication and message.startswith('DWN '):
            thread_title,filename = message[4:].strip().split(" ", 1)
            print(f"[recv] Download request for '{thread_title}' from '{self.username}'")
            self.process_download(thread_title, filename)

        elif self.authentication and message.startswith('RMV '):
            thread_title = message[4:].strip()
            print(f"[recv] delete thread request for '{thread_title}' from '{self.username}'")
            self.process_delete_thread(thread_title)
        
        elif self.authentication and message == 'XIT':
            print("[recv] Logout request")
            self.clientAlive = False
            self.process_exit()

        else:
            print("[recv] " + message)
            print("[send] Cannot understand this message")
            message = 'Cannot understand this message. Try Again!!!'
            self.serverSocket.sendto(message.encode(),self.clientAddress)

        return True
    


    def process_login(self):
        message = 'user credentials request'
        print('[send] ' + message)
        self.serverSocket.sendto(message.encode(), self.clientAddress)

      
    def process_username(self, username):
        self.username = username
        print(self.username)
        # Check if username exists
        _, user_exists = user_authentication(username, "")
        if user_exists:
            message = 'enter_password'
            print(f"[send] User '{username}' exists, requesting password")
        else:
            message = 'create_password'
            print(f"[send] User '{username}' is new, requesting a new password")

        self.serverSocket.sendto(message.encode(),self.clientAddress)


    
    def process_password(self,password):
        password_check,_ = user_authentication(self.username,password)
        if password_check:
            self.authentication = True
            message = "authentication_success"
            print(f"Correct Password! Successfully logged in.....")
        else:
            message = "authentication_failed"
            print(f"[send] Incorrect Password! Try again.")
        self.serverSocket.sendto(message.encode(),self.clientAddress)



    def process_new_password(self,password):
        val = create_user(self.username,password)
        if val:
            self.authentication = True
            message = "new_user_success"
            print(f"New User created! Logging In")
        else:
            message = "new_user_failed"
            print(f"New user cannot be stored.")
        self.serverSocket.sendto(message.encode(),self.clientAddress)
    

    def process_create_thread(self,thread_title):
        print(f"[recv] Create thread request for '{thread_title}' from '{self.username}'")
        
        if create_user_thread(thread_title, self.username):
            response = "thread_success"
            print(f"Thread {thread_title} created successfully")
        else:
            response = "thread_failed"
            print(f"Thread {thread_title} exists")
        
        self.serverSocket.sendto(response.encode(),self.clientAddress)
    


    def process_add_message(self,thread_title,msg):
        print(f"[recv] add message request for '{thread_title}' from '{self.username}'")

        if add_message(self.username,thread_title,msg):
            response = "message_success"
            print(f"Message added to thread {thread_title}")
        else:
            response = "message_failed"
            print(f"Error in adding message to thread {thread_title}")

        self.serverSocket.sendto(response.encode(),self.clientAddress)

    def process_sessions(sessions=None):
        if sessions is None:
            sessions = {}
        t = 1000 
        for session_id, timestamp in list(sessions.items()):
            if  - timestamp > 3600: 
                pass  
        return len(sessions)

    def process_delete_message(self,thread_title,message_number):
        print(f"[recv] delete message request for '{thread_title}' from '{self.username}'")

        check, result_message = delete_message(self.username,thread_title,message_number)
        if check:
            response = f"delete_success {result_message}"
            print(result_message)
        else:
            response = f"delete_failed {result_message}"
            print(result_message)
        self.serverSocket.sendto(response.encode(),self.clientAddress)
    


    def process_edit_message(self,thread_title,message_number,new_message):
        print(f"[recv] edit message request for '{thread_title}' from '{self.username}'")

        check, result_message = edit_message(self.username,thread_title,message_number,new_message)
        if check:
            response = f"edit_success {result_message}"
            print(result_message)
        else:
            response = f"edit_failed {result_message}"
            print(result_message)
        self.serverSocket.sendto(response.encode(),self.clientAddress)


    def process_list_threads(self):
        print(f"[recv] List threads request from '{self.username}'")

        threads = list_threads()
        if len(threads)>0:
            response = "list_success " + " ".join(threads) 
        else:
            response = "list_failed"
        self.serverSocket.sendto(response.encode(),self.clientAddress)
    

    def process_read_thread(self,thread_title):
        print(f"[recv] read thread request from '{self.username}'")

        thread_content = read_thread(thread_title)
        if thread_content:
            response = "read_success " + thread_content
        else:
            response = "read_failed"
        self.serverSocket.sendto(response.encode(),self.clientAddress)






    def process_upload(self, thread_title, filename):
        try:
            if not thread_exists(thread_title):
                response = f"upload_failed: Thread {thread_title} does not exist"
                self.serverSocket.sendto(response.encode(), self.clientAddress)
                return 
            
            server_side_file = f"{thread_title}-{filename}"
            if os.path.exists(server_side_file):
                response = f"upload_failed: File {filename} already exists in thread {thread_title}"
                self.serverSocket.sendto(response.encode(), self.clientAddress)
                return
        
            TCPsocket = socket(AF_INET, SOCK_STREAM)
            TCPsocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
            TCPsocket.bind(serverAddress)
            TCPsocket.listen(1)
            
            response = "PROCEED TO UPLOAD FILE"
            self.serverSocket.sendto(response.encode(), self.clientAddress)
            print("[send] " + response)

            connection, address = TCPsocket.accept()

            with open(server_side_file, "wb") as file:
                print("Receiving file...")
                while True:
                    data = connection.recv(4096)
                    if not data:
                        break
                    file.write(data)
                print("File upload complete")

            connection.close()
            TCPsocket.close()
            rsp = "upload_success"
            response = f"UPLOAD SUCCESS: {filename} uploaded to thread {thread_title}"

            add_message(self.username,thread_title,filename,upload = True)
            print("[send] " + response)
            self.serverSocket.sendto(rsp.encode(), self.clientAddress)

        except Exception as e:
            print(f"Error in uploading file: {e}")
            response = f"upload_failed: {e}"
            self.serverSocket.sendto(response.encode(), self.clientAddress)







    def process_download(self, thread_title, filename):
        try:
            if not thread_exists(thread_title):
                response = "download_failed: Thread does not exist"
                self.serverSocket.sendto(response.encode(), self.clientAddress)
                return
            
            server_file = f"{thread_title}-{filename}"
            if not os.path.exists(server_file):
                response = "download_failed: File does not exist"
                self.serverSocket.sendto(response.encode(), self.clientAddress)
                return
            
            TCPsocket = socket(AF_INET, SOCK_STREAM)
            TCPsocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
            TCPsocket.bind(serverAddress)
            TCPsocket.listen(1)
            response = "PROCEED TO DOWNLOAD FILE"
            self.serverSocket.sendto(response.encode(), self.clientAddress)
            print("[send] " + response)
            connection, address = TCPsocket.accept()
            with open(server_file, "rb") as file:
                print("Sending file...")
                while True:
                    data = file.read(4096)
                    if not data:
                        break
                    connection.sendall(data)
                print("File download complete")
            connection.close()
            TCPsocket.close()
            response = "download_success"
            print("[send] " + response)
            self.serverSocket.sendto(response.encode(), self.clientAddress)
        except Exception as e:
            print(f"Error in downloading file: {e}")
            response = f"download_failed: {e}"
            self.serverSocket.sendto(response.encode(), self.clientAddress)



    def process_delete_thread(self, thread_title):
        check, result = delete_thread(self.username, thread_title)
        if check:
            response = f"delete_success {result}"
            print(result)
        else:
            response = f"delete_failed {result}"
            print(result)
        self.serverSocket.sendto(response.encode(), self.clientAddress)


    def process_exit(self):
        print(f"[recv] User '{self.username}' is logging off")          


print("\n=====The Server is Up and running =====")
print("===== Waiting for requests from clients...=====")

# To store threads and handle multiple clients
client_threads = {}

while True:
    message, clientAddress = serverSocket.recvfrom(1024)
    message = message.decode()
    
    print(f"Received message from {clientAddress}: {message}")
    
    if clientAddress not in client_threads:
        print(f"===== New client connected: {clientAddress} =====")
        client_threads[clientAddress] = ClientThread(clientAddress, serverSocket)
        client_threads[clientAddress].start()
    
    print(client_threads)
    client_thread = client_threads[clientAddress]
    client_thread.process_message(message)