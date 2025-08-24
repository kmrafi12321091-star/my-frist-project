
import cv2, socket, pickle, struct, pyaudio, threading, sys 

 

CHUNK = 1024 

FORMAT = pyaudio.paInt16 

CHANNELS = 1 

RATE = 44100 

HOST = "0.0.0.0" 

PORT = 9999 

pa = pyaudio.PyAudio() 

try: 

    mic = pa.open(format=FORMAT, channels=CHANNELS, rate=RATE, 

                  input=True, frames_per_buffer=CHUNK) 

except Exception as e: 

    print("ERROR: Microphone open failed ->", e) 

    sys.exit(1) 

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM) 

sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) 

sock.bind((HOST, PORT)) 

sock.listen(1) 

print(f"[SERVER] Waiting for client on {HOST}:{PORT} ...") 

conn, addr = sock.accept() 

print(f"[SERVER] Client connected from {addr}") 

 

stop_flag = False 

 

def stream_av(): 

    global stop_flag 

    cap = cv2.VideoCapture(0) 

    if not cap.isOpened(): 

        print("ERROR: Cannot open webcam.") 

        return 

 

    try: 

        while not stop_flag: 

            ok, frame = cap.read() 

            if not ok: 

                print("WARN: Failed to read frame"); break 

            vbytes = pickle.dumps(frame, protocol=pickle.HIGHEST_PROTOCOL) 

            # send: 1 byte type + 4 byte size + payload 

            conn.sendall(struct.pack("!cI", b"V", len(vbytes)) + vbytes) 

            abytes = mic.read(CHUNK, exception_on_overflow=False) 

            conn.sendall(struct.pack("!cI", b"A", len(abytes)) + abytes) 

    except (BrokenPipeError, ConnectionResetError): 

        print("[SERVER] Client disconnected.") 

    except Exception as e: 

        print("[SERVER] Error:", e) 

    finally: 

        cap.release() 

 

def main(): 

    global stop_flag 

    t = threading.Thread(target=stream_av, daemon=True) 

    t.start() 

    try: 

        t.join() 

    except KeyboardInterrupt: 

        pass 

    finally: 

        stop_flag = True 

        try: conn.close() 

        except: pass 

        try: sock.close() 

        except: pass 

        try: 

            mic.stop_stream(); mic.close(); pa.terminate() 

        except: pass 

        print("[SERVER] Stopped.") 

 

if __name__ == "__main__": 

    main() 

 

 

