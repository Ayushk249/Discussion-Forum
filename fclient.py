"""
    Python 3
    Usage: python3 client_udp.py localhost 12000
    coding: utf-8
"""
from socket import *
import sys,os


if len(sys.argv) != 3:
    print("\n===== Error usage, python3 client_udp.py SERVER_IP SERVER_PORT ======\n")
    exit(0)

serverHost = "127.0.0.1"
serverPort = int(sys.argv[2])
serverAddress = (serverHost, serverPort)

clientSocket = socket(AF_INET, SOCK_DGRAM)
counter = 0
authenticated = False



# helper functions on client side

def upload(thread_title, filename):
    if not os.path.exists(filename):
        print(f"File {filename} does not exist in current directory")
        return f"upload_failed: File {filename} does not exist in current directory"
    
    request = f"UPD {thread_title} {filename}"
    clientSocket.sendto(request.encode(), serverAddress)
    
    clientSocket.settimeout(5)
    try:
        data, _ = clientSocket.recvfrom(1024)
        response = data.decode()
        if not response.startswith("PROCEED"):
            print(f"Error in uploading file {filename}")
            return f"upload_failed: {response}"
        
        TCPSocket = socket(AF_INET, SOCK_STREAM)
        TCPSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
        TCPSocket.connect(serverAddress)
        
        print("Uploading file...")
        with open(filename, "rb") as file:
                data = file.read(4096)
                while data:
                    TCPSocket.sendall(data)
                    data = file.read(4096)
        
        TCPSocket.close()

        data, _ = clientSocket.recvfrom(1024)
        response = data.decode()
        return response
    except socket.timeout:
        print("Timeout occurred while waiting for server response")
        return f"upload_failed"
    except Exception as e:
        print(f"Error occurred in uploading file: {e}")
        return f"upload_failed"
    finally:
        clientSocket.settimeout(None)



def download(thread_title, filename):
    request = f"DWN {thread_title} {filename}"

    if os.path.exists(filename):
        return f"download_failed: File {filename} exist in the client directory" 
    clientSocket.sendto(request.encode(),serverAddress)
    clientSocket.settimeout(5)
    try:
        data, _ = clientSocket.recvfrom(1024)
        response = data.decode()
        if response.startswith("PROCEED"):
            TCPSocket = socket(AF_INET, SOCK_STREAM)
            TCPSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
            TCPSocket.connect(serverAddress)
            
            print("Downloading file...")
            with open(filename, "wb") as file:
                data = TCPSocket.recv(4096)
                while data:
                    file.write(data)
                    data = TCPSocket.recv(4096)

            TCPSocket.close()
            data, _ = clientSocket.recvfrom(1024)
            response = data.decode()  
            return response
        else:
            print(f"Error in downloading file {filename}")
            return f"download_failed: {response}"
    except socket.timeout:
        print("Timeout occurred while waiting for server response")
        return f"download_failed"

    except Exception as e:
        print(f"Error occurred in downloading file: {e}")
        return f"download_failed"
    finally:
        clientSocket.settimeout(None)


# -------------------------------------------------------------------------------------------------------------------------------------

while True:
    if counter == 0:
        print("===== sign in to Ed forum: =====")
        username = input("Username: ")
        clientSocket.sendto("login".encode(), serverAddress)
    
    data, serverAddress = clientSocket.recvfrom(1024)
    receivedMessage = data.decode()
    

    if receivedMessage == "Cannot understand this message. Try Again!!!":
        print("[recv] Cannot understand this message. Try Again!!!")
        continue


        

    elif receivedMessage == "user credentials request":
        print("[recv] You need to provide valid username and password to login")
        clientSocket.sendto(f"username:{username}".encode(),serverAddress)

    elif receivedMessage == "enter_password":
        password = input("Password: ")
        clientSocket.sendto(f"password:{password}".encode(),serverAddress)
    
    elif receivedMessage == "authentication_success":
        print(f"Correct Password! Successfully logged in.....")
        print("============ Welcome to the forum ==========")
        authenticated = True
        break
    
    elif receivedMessage == "authentication_failed":
        print(f"Incorrect Password! Try again.")
        username = input("Username: ")
        clientSocket.sendto("login".encode(),serverAddress)
        

    elif receivedMessage == "new_user_success":
        print(f"Successfully created New user, Logging In.....")
        print("============ Welcome to the forum ==========")
        authenticated = True
        break

    elif receivedMessage == "new_user_failed":
        print(f"Error in signing up new user.\n Please Try Again.")
        username = input("Username: ")
        clientSocket.sendto("login".encode(),serverAddress)
    

    elif receivedMessage == "create_password":
        print(f"User not Found! Set a new password for this username")
        password = input("Password: ")
        clientSocket.sendto(f"new_password:{password}".encode(),serverAddress)

    
    elif receivedMessage == "download filename":
        print("[recv] You need to provide the file name you want to download")
    else:
        print("[recv] Message makes no sense")
    

    counter+=1


# initializing variables
upload_msg = "upload_failed"
download_msg = "download_failed"

if authenticated:
    while True:
        command = input("Enter one of the following commands: CRT, MSG, DLT, EDT, LST, RDT, UPD, DWN, RMV, XIT:")
        cmd = command.split()
        if not cmd and not cmd[0].isupper():
            print("Enter a valid command")
            continue
        
        elif cmd[0] == "CRT":
            user_input = command.split(" ",1)
            if len(user_input)<2 or not user_input[1].isalnum():
                print("Invalid request. Provide a thread title: CRT threadtitle")
                continue
            clientSocket.sendto(command.encode(),serverAddress)
            
        elif cmd[0] == "MSG":
            user_input = command.split(" ",2)
            if len(user_input) < 3:
                print("Invalid request. Provide a thread tile and a message:\n MSG threadtitle sample_message")
                continue
            clientSocket.sendto(command.encode(),serverAddress)
        
        elif cmd[0] == "DLT":
            user_input = command.split()
            if len(user_input) != 3:
                print("Invalid request. Provide a thread title and message number:\n DLT threadtitle message_number")
                continue
            clientSocket.sendto(command.encode(),serverAddress)
        
        elif cmd[0] == "EDT":
            user_input = command.split(" ",3)
            if len(user_input) < 4:
                print("Invalid request. Provide a thread title and message number:\n EDT threadtitle message_number new_message")
                continue
            clientSocket.sendto(command.encode(),serverAddress)
        
        elif cmd[0] == "LST":
            clientSocket.sendto(cmd[0].encode(),serverAddress)
        
        elif cmd[0] == "RDT":
            clientSocket.sendto(command.encode(),serverAddress)

        
        elif cmd[0] == "UPD":
            user_input = command.split(" ",2)
            if len(user_input) != 3:
                print("Invalid request. Provide a thread title and a file name:\n UPD threadtitle filename")
                continue
            thread_title,filename = user_input[1], user_input[2]
            upload_msg = upload(thread_title,filename)
        
        elif cmd[0] == "XIT":
            clientSocket.sendto(cmd[0].encode(),serverAddress)
            print("Logging out....Goodbye!")
            break

        elif cmd[0] == "DWN":
            user_input = command.split(" ",2)
            if len(user_input) != 3:
                print("Invalid request. Provide a thread title and a file name:\n DWN threadtile filename")
                continue
            thread_title,filename = user_input[1], user_input[2]
            download_msg = download(thread_title,filename)

            
        elif cmd[0] == "RMV":
            user_input = command.split(" ", 1)
            if len(user_input) < 2:
                print("Invalid request. Provide a thread title:\n RMV threadtitle")
                continue
            clientSocket.sendto(command.encode(), serverAddress)
        else:
            continue





        if cmd[0] == "UPD":
            receivedMessage = upload_msg 
        elif cmd[0] == "DWN":
            receivedMessage = download_msg
        else:
            data,_ = clientSocket.recvfrom(1024)
            receivedMessage = data.decode()






        if receivedMessage == "message_success":
            thread_title = user_input[1]
            print(f"Message added to thread {thread_title}")
        
        elif receivedMessage == "thread_success":
            thread_title = user_input[1]
            print(f"Thread {thread_title} created successfully")

        elif receivedMessage == "thread_failed":
            thread_title = user_input[1]
            print(f"thread {thread_title} already exists. Try a different name")

        elif receivedMessage == "message_failed":
            thread_title = user_input[1]
            print(f"Error in adding message to thread {thread_title}. Try creating a thread first")
        
        elif receivedMessage.startswith("delete_success "):
            _,result_msg = receivedMessage.split(" ",1)
            print(result_msg)

        elif receivedMessage.startswith("delete_failed "):
            _,result_msg = receivedMessage.split(" ",1)
            print(result_msg)
        
        elif receivedMessage.startswith("edit_success "):
            _,result_msg = receivedMessage.split(" ",1)
            print(result_msg)
        
        elif receivedMessage.startswith("edit_failed "):
            _,result_msg = receivedMessage.split(" ",1)
            print(result_msg)
        
        elif receivedMessage.startswith("list_success "):
            thread_list = receivedMessage.split()
            print("The list of active threads:")
            for i in range(1,len(thread_list)):
                print(f"{thread_list[i]}")    
        
        elif receivedMessage.startswith("list_failed"):
            print("No threads to list")


        elif receivedMessage.startswith("read_success "):
            _,msg = receivedMessage.split(" ",1)
            final = msg.split("\n")
            for i in final:
                print(i)
        

        elif receivedMessage.startswith("read_failed"):
            print(result_msg)
        

        elif receivedMessage.startswith("update_success "):
            _,result_msg = receivedMessage.split(" ",1)
            print(result_msg)
        
        elif receivedMessage.startswith("update_failed "):
            _,result_msg = receivedMessage.split(" ",1)
        
        elif receivedMessage.startswith("upload_failed: ") or receivedMessage == "upload_failed":
            _,result_message = receivedMessage.split(":",1)
            print(result_message)
        
        elif receivedMessage == "upload_success":
            print("File upload complete")
        
        elif receivedMessage.startswith("download_failed: ") or receivedMessage == "download_failed":
            _,result_message = receivedMessage.split(":",1)
            print(result_message)
        elif receivedMessage == "download_success":
            print("File download complete")

        elif receivedMessage.startswith("delete_failed "):
            _,result_msg = receivedMessage.split(" ",1)
            print(result_msg)
        elif receivedMessage.startswith("delete_success "):
            _,result_msg = receivedMessage.split(" ",1)
            print(result_msg)



# close the socket
clientSocket.close()