"""
Kill processes on common ports to free them up
"""
import subprocess
import sys

def kill_port_processes():
    """Kill processes using common ports"""
    ports = [8000, 8001, 8002, 8080, 8888, 9000]
    
    print("🔧 Freeing up ports...")
    
    for port in ports:
        try:
            # Find processes using the port
            result = subprocess.run([
                'netstat', '-ano'
            ], capture_output=True, text=True)
            
            lines = result.stdout.split('\n')
            for line in lines:
                if f':{port}' in line and 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) > 4:
                        pid = parts[-1]
                        print(f"  Killing process {pid} on port {port}")
                        subprocess.run(['taskkill', '/F', '/PID', pid], capture_output=True)
        except:
            pass
    
    print("✅ Ports cleaned!")

if __name__ == "__main__":
    kill_port_processes()