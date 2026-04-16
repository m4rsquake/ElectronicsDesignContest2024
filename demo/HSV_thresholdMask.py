import cv2
import numpy as np
import image_processing as ip
import config
# 初始化摄像头
# 确保您的摄像头连接在正确的端口上。通常情况下，第一个摄像头是0。


cap = cv2.VideoCapture(config.cam2)

# ip.cam_config(2,1)

if not cap.isOpened():
    print("Cannot open camera")
    exit()

def Hl_update(x):
    global Hl
    Hl = x
def Hh_update(x):
    global Hh
    Hh = x
def Sl_update(x):
    global Sl
    Sl = x
def Sh_update(x):
    global Sh
    Sh = x
def Vl_update(x):
    global Vl
    Vl = x
def Vh_update(x):
    global Vh
    Vh = x

Hl=0
Hh=179
Sl=0
Sh=255
Vl=0
Vh=255
cv2.namedWindow('result')
cv2.createTrackbar('Hl','result',Hl,179,Hl_update)
cv2.createTrackbar('Hh','result',Hh,179,Hh_update)
cv2.createTrackbar('Sl','result',Sl,255,Sl_update)
cv2.createTrackbar('Sh','result',Sh,255,Sh_update)
cv2.createTrackbar('Vl','result',Vl,255,Vl_update)
cv2.createTrackbar('Vh','result',Vh,255,Vh_update)



while True:
    # 捕获一帧图像
    ret, frame = cap.read()

    # 如果正确读取了帧，ret为True
    if not ret:
        print("Can't receive frame (stream end?). Exiting ...")
        break
    cv2.imshow('orign_img', frame)

    hsv = cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)

    LowerBound = np.array([Hl,Sl,Vl])
    UpperBound = np.array([Hh,Sh,Vh])
    # LowerBound = np.array([0,0,0])
    # UpperBound = np.array([180,150,255])
    hsvMask = cv2.inRange(hsv, LowerBound, UpperBound)

    # lower_red1 = np.array([0, 100, 100])  # 降低饱和度下限，提高亮度下限
    # upper_red1 = np.array([10, 255, 255])
    # lower_red2 = np.array([170, 100, 100])  # 降低饱和度下限，提高亮度下限
    # upper_red2 = np.array([180, 255, 255])
    # mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
    # mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
    # red_mask = cv2.bitwise_or(mask1, mask2)


    hsv = cv2.bitwise_and(hsv,hsv,mask = hsvMask)
    result = cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)    
    cv2.imshow('hsvMask', hsvMask)

    cv2.imshow('img', result)
    # cv2.imshow('o', red_mask)
    # cv2.moveWindow('result', 0, 0)
    # 按 'q' 键退出循环
    if cv2.waitKey(1) == ord('q'):
        break

# 完成所有操作后，释放捕获器
cap.release()
cv2.destroyAllWindows()
