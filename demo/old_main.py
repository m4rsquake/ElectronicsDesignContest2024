# 此为备份

import cv2
import numpy as np
import imutils

import time
import math

import config
import serial_communication as sc
import utlis

cap = cv2.VideoCapture(config.cam2)

# variable definition
square_size_mm = 98

chessboard_positions = []       # 棋盘格位置
chess_positions = []            # 棋子位置(棋盘外)
chessboard_status = []         # 棋子状态(棋盘上)
pixel_per_mm = None             # scale

process_status = 0              # 运行状态(0:未运行 1:执行命令1 2:人机对弈(机器先手) 3:人机对弈(人类先手))


obj_chess = 0                   # 目标棋子(1:黑棋 2:白棋)
obj_chess_board = 0             # 目标棋盘格(1-9)
# 流程进行 变量定义
wait_to_begin = True
####################################################################################
# 超时计时器

####################################################################################

def getChessBoardPositions(img):
    global chessboard_positions
    global pixel_per_mm
    imgContours, conts = utlis.getContours(img, minArea=20000, filter=4, showCanny=False, draw=True)

    chessboard_positions_origin = []
    chessboard_contour = None
    pixel_per_mm_x = None
    pixel_per_mm_y = None

    if len(conts) != 0:
        chessboard_contour = conts[0]
        cv2.polylines(imgContours, [chessboard_contour[2]], True, (0, 255, 0), 2)
        nPoints = utlis.reorder(chessboard_contour[2])

        # 图像中的宽高（像素）
        wP = round((utlis.findDis(nPoints[0][0],nPoints[1][0])),1)
        hP = round((utlis.findDis(nPoints[0][0],nPoints[2][0])),1)
        # 计算每个像素对应的毫米数
        pixel_per_mm_x = wP / square_size_mm
        pixel_per_mm_y = hP / square_size_mm
        print('scale为:', pixel_per_mm_x, pixel_per_mm_y)


        # 透视变换，用于计算每个棋盘格位置
        pts1 = np.float32(nPoints)
        pts2 = np.float32([[0, 0], [square_size_mm, 0], [0, square_size_mm], [square_size_mm, square_size_mm]])
        matrix = cv2.getPerspectiveTransform(pts1, pts2)
        imgWarp = cv2.warpPerspective(img, matrix, (square_size_mm, square_size_mm))

        # 计算棋盘格坐标
        chessboard_positions = []
        for i in range(3):
            for j in range(3):
                center_x = (j * (square_size_mm / 3) + (square_size_mm / 6))
                center_y = (i * (square_size_mm / 3) + (square_size_mm / 6))
                chessboard_positions.append((int(center_x), int(center_y)))

        # 将中心点转换回原始图像坐标
        for idx, pos in enumerate(chessboard_positions):
            # 检查矩阵是否可逆
            if matrix is not None and matrix.shape == (3, 3):
                # 检查矩阵是否可逆
                if np.linalg.matrix_rank(matrix) == 3:
                    # 计算逆矩阵
                    inv_matrix = np.linalg.inv(matrix)
                    # 应用透视变换
                    original_pos = cv2.perspectiveTransform(np.array([[pos]], dtype='float32'), inv_matrix)
                    original_pos = original_pos[0][0]
                    chessboard_positions_origin.append((int(original_pos[0]), int(original_pos[1])))
                    cv2.circle(imgContours, (int(original_pos[0]), int(original_pos[1])), 5, (0, 0, 255), -1)
                    cv2.putText(imgContours, str(idx + 1), (int(original_pos[0]) - 10, int(original_pos[1]) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
    pixel_per_mm = pixel_per_mm_x
    chessboard_positions = chessboard_positions_origin
    return chessboard_contour    # 返回棋盘位置与棋盘轮廓
def getChessPositions(img, chessboard_contour, color=False):
    global chess_positions
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    if color is False:
        # 对于黑色棋子，使用阈值法
        _, mask_chess = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY_INV)
    else:
        # 对于白色棋子，使用阈值法
        _, mask_chess = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)

    # 对白色和黑色棋子掩码进行闭运算
    kernel = np.ones((5, 5), np.uint8)
    mask_closed = cv2.morphologyEx(mask_chess, cv2.MORPH_CLOSE, kernel)

    # 查找棋子的外轮廓
    contours_chess, _ = cv2.findContours(mask_closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 提取棋子坐标
    chess_positions = []
    for contour in contours_chess:
        # 计算每个棋子的矩形边界框
        x, y, w, h = cv2.boundingRect(contour)
        # 计算棋子中心坐标
        center_x = x + w // 2
        center_y = y + h // 2
        # 检查棋子中心是否在棋盘轮廓内
        if cv2.pointPolygonTest(chessboard_contour, (center_x, center_y), False) >= 0:
            chess_positions.append((center_x, center_y))

    # 按照y轴递增排序
    chess_positions = sorted(chess_positions, key=lambda pos: pos[1])
def getChessBoardState(img):
    global chessboard_status
    global chessboard_positions

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # 根据识别到的棋子位置更新棋盘状态
    for (x, y) in chessboard_positions:
        if gray[y, x] < 50:
            chessboard_status.append(1)
        elif gray[y, x] > 200:
            chessboard_status.append(2)
        else:
            chessboard_status.append(0) 
def playBlackFirst(img):
    global chessboard_status

    # 起手情况，棋盘上没有黑棋
    if len(black_positions) == 0:
        # 机器抓取第一颗黑棋
        if len(chess_positions) != 0:
            obj_coordinate = (round(chess_positions[0][0]/pixel_per_mm, 0),
                            round(chess_positions[0][1]/pixel_per_mm, 0))
            sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
        else:   # 重新识别棋子!!!
            return False
        
        # 机器放置第一颗黑棋到指定位置
        obj_chess_board = 5  # 示例：放置到第5号格
        # 串口等待确认
        while True:
            ret, data = sc.uart_read()
            if ret and data[0] == b'\x03':
                print('抓取完成')
                time.sleep(0.5)
                obj_coordinate = (round(chessboard_positions[obj_chess_board-1][0]/pixel_per_mm, 0),
                                    round(chessboard_positions[obj_chess_board-1][0]/pixel_per_mm, 0))
                sc.send_command(2,obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
                break
        # 串口等待放置结束
        while True:
            ret, data = sc.uart_read()
            # 放置完成 等待下次启动指令
            if ret and data[0] == b'\x04':
                print('机器先手放置完成')
                break
    # 对弈情况 根据白棋位置进行对弈
    # else:
    #     _, white_positions = getChessPositions(img, color=True)  # 识别白棋位置
    #     if len(white_positions) > 0:
    #         # 根据白棋落子位置进行放置
    #         if not is_fine_white_move(white_positions[0]):
    #             print("白棋放置失误")
    #             sc.uart_write(2, 'error') 
    #         else:
    #             process_status = 0
    #             break
    #     else:
    #         return False
    time.sleep(1)


while True:
    res, img = cap.read()
    img = img[:,280:1000]
    if not res:
        print('cap error!')
        break
    
    while(wait_to_begin):
        print('等待命令...')
        ret, data = sc.uart_read()
        if ret and data[0] == b'\x01':
            obj_chess = ord(data[1])
            obj_chess_board = ord(data[2])

            wait_to_begin = False
            process_status = 1
            print('收到命令1，目标棋子为', obj_chess, '目标棋盘格为', obj_chess_board)
            time.sleep(0.5)
            continue

        elif ret and data[0] == b'\x02':
            wait_to_begin = False
            print('收到命令2')
            time.sleep(0.5)
            continue


    if len(chessboard_positions) == 0:
        chessboard_contour = getChessBoardPositions(img)
        if len(chessboard_positions) != 0:
            print('已识别棋盘,像素坐标为：')
            print(chessboard_positions)
            cv2.imshow('chessboard', img)
        else:
            print('棋盘识别中...')
    else:
        # 执行基本抓取放置操作
        if process_status == 1:
            
            # 识别棋子位置并发送
            # if obj_chess == 1:
            #     chess_positions = getChessPositions(img, color=False) # 识别黑色棋子
            #     print('识别黑子，像素位置为：', chess_positions[0], '\n')
            # elif obj_chess == 2:
            #     chess_positions = getChessPositions(img, color=True) # 识别白色棋子
            #     print('识别白子，像素位置为：', chess_positions[0], '\n')

            obj_coordinate = (2,2)
            sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标

            # if len(chess_positions) != 0:
            #     obj_coordinate = (round(chess_positions[0][0]/pixel_per_mm, 0),
            #                     round(chess_positions[0][1]/pixel_per_mm, 0))
            #     sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
            # else:   # 重新识别棋子!!!
            #     continue
            print('发送抓取命令，抓取坐标为：', obj_coordinate)

            # 串口等待确认
            while True:
                ret, data = sc.uart_read()
                if ret and data[0] == b'\x03':
                    print('抓取完成')
                    time.sleep(0.5)
                    obj_coordinate = (round(chessboard_positions[obj_chess_board-1][0]/pixel_per_mm, 0),
                                      round(chessboard_positions[obj_chess_board-1][0]/pixel_per_mm, 0))
                    sc.send_command(2,obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
                    print('发送放置命令，放置坐标为：', obj_coordinate)
                    break
            # 串口等待抓取结束
            while True:
                ret, data = sc.uart_read()
                # 放置完成 重置相关变量并等待下次启动指令
                if ret and data[0] == b'\x04':
                    print('放置完成，任务结束！')
                    wait_to_begin = True
                    process_status = 0
                    chessboard_positions = []
                    chess_positions = []
                    obj_chess = 0
                    obj_chess_board = 0
                    break
        elif process_status == 2:
            chessboard_status = getChessBoardState(img)

            pass
    cv2.imshow('origin', img)
    key = cv2.waitKey(1)
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
# serial_port.close()