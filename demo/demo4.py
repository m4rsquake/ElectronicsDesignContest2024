#此demo用于串口测试

import cv2
import numpy as np
import utlis
import config
import time
import serial_communication as sc
chessboard_positions = []
chessboard_status = []
square_size_mm = 98

cap = cv2.VideoCapture(config.cam2)


while True:
    res, img = cap.read()
    if not res:
        print('cap error!')
        break
    img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)  # 逆时针旋转90度
    img = img[0:900, :]
    
    # sc.send_command(1,160,90)
    print(1)
    sc.send_command(1,90,90)
    time.sleep(10)
    sc.send_command(2,90,90)

    cv2.imshow('original', img)

    key = cv2.waitKey(0)
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
