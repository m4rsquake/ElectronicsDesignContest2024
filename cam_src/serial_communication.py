import serial
import struct
import time

serial_port = serial.Serial(
    port="/dev/ttyUSB0",
    baudrate=115200,
    bytesize=serial.EIGHTBITS,
    parity=serial.PARITY_NONE,
    stopbits=serial.STOPBITS_ONE,
    timeout=0.1,
)

def send_command(obj, cmd, msg):    # 对象 命令 信息
    byte_obj = struct.pack('B', int(abs(obj)))
    byte_cmd = struct.pack('B', int(abs(cmd)))
    byte_msg = struct.pack('B', int(abs(msg)))
    serial_port.write(b'\xaa')
    serial_port.write(byte_obj)
    serial_port.write(byte_cmd)
    serial_port.write(byte_msg)
    serial_port.write(b'\xff')
def close():
    serial_port.close()
def uart_read(timeout = False, oneshot = False):
    success = False
    collecting = False
    byte_start = b'\xaa'
    byte_end = b'\x55'
    collected_data = []

    time_begin = time.time()
    while True:
        # print('1')
        if timeout:     # timeout handle
            time_passed = time.time()-time_begin
            if time_passed > 0.5:
                print('waiting too long.')
                success = False
                # print(2)
                return success, collected_data   

        if serial_port.in_waiting > 0:
            byte = serial_port.read(1)
            # print(byte)
            if byte == byte_start:
                collecting = True
                collected_data = []
            elif byte == byte_end and collecting:
                success = True
                # print(3)
                return success, collected_data    # receive right data
            elif collecting:
                collected_data.append(byte)
        elif oneshot:
            success = False
            # print(3)
            return  success, collected_data
def clear():
    serial_port.reset_input_buffer()   
