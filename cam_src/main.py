# nano2放置测试程序

import cv2
import numpy as np

import time

import config
import serial_communication as sc
import utlis
import ai

cap = cv2.VideoCapture(config.cam2)

# 预定义位置，已经过坐标系变换
predefined_white_chess_position = [(162,207), (126,207),(90,207),(54,207),(18,207)]
predefined_black_chess_position = [(162,20), (126,20),(90,20),(54,20),(18,20)]

# variable definition
chessboard_positions = []       # 棋盘格位置
chess_positions = []            # 棋子位置(棋盘外)
chessboard_status = []         # 棋子状态(棋盘上)
prev_chessboard_status = []         # 棋子状态(棋盘上)


scale = 4.25
wP = 980
hP = 980

process_status = 0              # 运行状态(0:未运行 1:执行命令1 2:人机对弈(机器先手) 3:人机对弈(人类先手))


obj_chess = 0                   # 目标棋子(1:黑棋 2:白棋)
obj_chess_board = 0             # 目标棋盘格(1-9)
# 流程进行 变量定义
wait_to_begin = True
####################################################################################
def getActualCoordinates(point, matrix):
    global scale

    (x, y) = point
    center = (360,490)
    max_correction_factor = 0.18

    # 计算离屏幕中心的距离
    distance_from_center = np.linalg.norm([x - center[0], y - center[1]])
    max_distance = np.linalg.norm([center[0], center[1]])
    
    # 计算误差矫正因子（0到1之间）
    correction_factor = (distance_from_center / max_distance) * max_correction_factor

    if np.linalg.matrix_rank(matrix) == 3:
        inv_matrix = np.linalg.inv(matrix)
    # Map pixel coordinates to actual coordinates in mm
    point = np.array([x, y, 1])
    actual_point = np.dot(matrix, point)
    actual_point /= actual_point[2]

    # Convert the coordinates from the chessboard's perspective to the camera's perspective
    camera_point = np.dot(inv_matrix, np.array([actual_point[0], actual_point[1], 1]))
    camera_point /= camera_point[2]
    # 应用误差矫正
    # 应用误差矫正，使矫正后的坐标比矫正前的坐标距离中心点更远
    direction_vector = np.array([camera_point[0] - center[0], camera_point[1] - center[1]])
    camera_point[0] += direction_vector[0] * correction_factor
    camera_point[1] += direction_vector[1] * correction_factor

    return (round(camera_point[0]/scale,0), round(camera_point[1]/scale,0))
def getChessBoard(img):
    global chessboard_positions
    global chessboard_status

    imgCopy = img.copy()
    imgContours, conts = utlis.getContours(img, minArea=20000, filter=4, showCanny=False, draw=True)

    chessboard_positions_origin = []
    chessboard_contour = None
    matrix = None
    if len(conts) != 0:
        chessboard_contour = conts[0]

        cv2.polylines(imgContours, [chessboard_contour[2]], True, (0, 255, 0), 2)
        nPoints = utlis.reorder(chessboard_contour[2])

        # 透视变换，用于计算每个棋盘格位置
        pts1 = np.float32(nPoints)
        pts2 = np.float32([[0, 0], [wP, 0], [0, hP], [wP, hP]])
        matrix = cv2.getPerspectiveTransform(pts1, pts2)

        # 计算棋盘格坐标
        chessboard_positions = []
        for i in range(3):
            for j in range(3):
                center_x = (j * (wP / 3) + (wP / 6))
                center_y = (i * (hP / 3) + (hP / 6))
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
    chessboard_positions = chessboard_positions_origin

    hsv = cv2.cvtColor(imgCopy, cv2.COLOR_BGR2HSV)
    # lower_black = np.array([0, 0, 0])
    # upper_black = np.array([180, 150, 150])
    # lower_white = np.array([0, 0, 180])
    # upper_white = np.array([180, 50, 255])
    # mask_chess_white = cv2.inRange(hsv, lower_white, upper_white)
    # mask_chess_black = cv2.inRange(hsv, lower_black, upper_black)
    lower_black = np.array([0, 0, 0])
    upper_black = np.array([180, 255, 100])
    lower_white = np.array([0, 0, 180])
    upper_white = np.array([180, 50, 255])
    kernel = np.ones((9, 9), np.uint8)

    mask_chess_black = cv2.inRange(hsv, lower_black, upper_black)
    mask_chess_black = cv2.morphologyEx(mask_chess_black, cv2.MORPH_CLOSE, kernel)
    mask_chess_black = cv2.morphologyEx(mask_chess_black, cv2.MORPH_ERODE, kernel)
    mask_chess_white = cv2.inRange(hsv, lower_white, upper_white)
    mask_chess_white = cv2.morphologyEx(mask_chess_white, cv2.MORPH_CLOSE, kernel)
    mask_chess_white = cv2.morphologyEx(mask_chess_white, cv2.MORPH_ERODE, kernel)

    # 根据识别到的棋子位置更新棋盘状态
    for (x, y) in chessboard_positions:
        if mask_chess_black[y, x]:
            chessboard_status.append(1)
        elif mask_chess_white[y, x]:
            chessboard_status.append(2)
        else:
            chessboard_status.append(0) 
            
    if chessboard_contour is not None:
        return chessboard_contour[2], matrix    # 返回棋盘轮廓
    else:
        return None, None
def getChessPositions(img, chessboard_contour, color=False):
    global chess_positions
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    if color is False:
        # 对于黑色棋子，使用阈值法
        # 将图像转换到HSV颜色空间
        # 对于黑色棋子，使用HSV颜色空间进行检测
        lower_black = np.array([0, 0, 0])
        upper_black = np.array([180, 255, 100])
        mask_chess = cv2.inRange(hsv, lower_black, upper_black)
    else:
        lower_white = np.array([0, 0, 180])
        upper_white = np.array([180, 50, 255])
        mask_chess = cv2.inRange(hsv, lower_white, upper_white)
        # 对于白色棋子，使用阈值法
        # _, mask_chess = cv2.threshold(gray, 210, 255, cv2.THRESH_BINARY)

    # cv2.imshow('origin_mask', mask_chess)
    # 对白色和黑色棋子掩码进行闭运算
    kernel = np.ones((9, 9), np.uint8)
    mask_chess = cv2.morphologyEx(mask_chess, cv2.MORPH_CLOSE, kernel)
    mask_chess = cv2.morphologyEx(mask_chess, cv2.MORPH_ERODE, kernel)
    # 查找棋子的外轮廓
    contours_chess, _ = cv2.findContours(mask_chess, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 提取棋子坐标
    chess_positions = []
    for contour in contours_chess:
        area = cv2.contourArea(contour)
        if area > 2300:
            # 计算每个棋子的矩形边界框
            x, y, w, h = cv2.boundingRect(contour)
            # 计算棋子中心坐标
            center_x = x + w // 2
            center_y = y + h // 2
            # 检查棋子中心是否在棋盘轮廓内
            if cv2.pointPolygonTest(chessboard_contour, (center_x, center_y), False) <= 0:
                chess_positions.append((center_x, center_y))
    for p in chess_positions:
            cv2.circle(img, p, 25, (0,255,0), -1)
    cv2.imshow('chess', img)

    # 按照x轴递减排序
    chess_positions = sorted(chess_positions, key=lambda pos: -pos[0])
    # chess_positions = sorted(chess_positions, key=lambda pos: pos[0])
def playGame(matrix):
    global prev_chessboard_status
    global chessboard_status
    global chessboard_positions
    global chess_positions
    global obj_chess
    global obj_chess_board
    global process_status
    global wait_to_begin

    game_over = False
    # 起手情况，棋盘上没有黑棋
    if (1 in chessboard_status) is False:
        # 这种情况参数已经在首次命令给出，所以不需要进行任何操作
        print('我方起手！')    
    # 对弈情况 根据对手位置进行对弈
    else:
        print('我方反击！')
        obj_chess_board = 0         # 防止发送的数据干扰了自己需要处理所得的
        # 传入当前棋盘情况和己方颜色，该函数会修改目标位置和目标棋子颜色，后续直接进行相同的放置工作
        obj_chess_board, game_over = ai.next_move(chessboard_status, obj_chess)

    # 更新我的棋盘理应的数据
    prev_chessboard_status = chessboard_status
    prev_chessboard_status[obj_chess_board-1] = obj_chess
    # 机器抓取己方棋子
    if len(chess_positions) != 0:
        obj_coordinate = getActualCoordinates(chess_positions[0], matrix)
        print('命令抓取，抓取坐标为', obj_coordinate)
        sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
    else:   # 未识别到黑棋，退出函数，此为异常情况
        print('严重错误！')
        return 
    # 串口等待确认
    while True:
        ret, data = sc.uart_read(timeout=True)
        if ret and data[0] == b'\x03':
            print('对方确认收到')
            break
        else:
            print('*********************************************对方未确认，重发')
            sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
    # 串口等待抓取结束
    while True:
        ret, data = sc.uart_read()
        if ret and data[0] == b'\x04':
            print('抓取完成')
            time.sleep(0.5)
            # cv2.waitKey(0)
            obj_coordinate = getActualCoordinates(chessboard_positions[obj_chess_board-1], matrix)
            sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
            print('发送放置命令，放置坐标为：', chessboard_positions[obj_chess_board-1], obj_coordinate)
            break

    # 串口等待确认
    while True:
        ret, data = sc.uart_read(timeout=True)
        # 放置完成 重置相关变量并等待下次启动指令
        if ret and data[0] == b'\x03':
            print('对方确认收到，默认先手放置完成！')
            wait_to_begin = True
            chessboard_positions = []
            chess_positions = []
            chessboard_status = []
            obj_chess_board = 0
            break
        else:
            print('*********************************************对方未确认，重发')
            sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
    if game_over:
        print('游戏结束！')
        wait_to_begin = True

        chessboard_positions = []
        chess_positions = []
        chessboard_status = []
        prev_chessboard_status = []
        obj_chess = 0
        obj_chess_board = 0
        process_status = 0
def detectIllegalMove():
    global chessboard_status
    global prev_chessboard_status
    global obj_chess

    moved_from = None
    moved_to = None

    if len(prev_chessboard_status) == 0:
        return None
    
    for i in range(9):
        if prev_chessboard_status[i] == obj_chess and chessboard_status[i] == 0:
            moved_from = i
        elif prev_chessboard_status[i] == 0 and chessboard_status[i] == obj_chess:
            moved_to = i

    # 如果找到了移动的起始位置和结束位置，返回它们
    if moved_from is not None and moved_to is not None:
        return (moved_from + 1, moved_to + 1)  # 返回1-9的棋盘位置
    else:
        return None
    
while True:
    res, img = cap.read()
    img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)  # 逆时针旋转90度
    img = img[150:1100, :]

    if not res:
        print('cap error!')
        break
    
    if wait_to_begin:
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
            obj_chess = ord(data[1])
            obj_chess_board = ord(data[2])

            wait_to_begin = False
            process_status = 2
            print('收到命令2，我方棋子为', obj_chess, '起手棋盘格为（我方为白色请忽略）', obj_chess_board)
            time.sleep(0.5)
            continue
        elif ret and data[0] == b'\x05':

            wait_to_begin = False
            process_status = 3
            print('收到命令3，摆棋功能')
            time.sleep(0.5)
            continue
        else:
            print('未知命令！启动失败！')
            continue
    elif len(chessboard_positions) == 0:
        img_getChessBoard = img.copy()
        chessboard_contour, matrix = getChessBoard(img_getChessBoard)
        if len(chessboard_positions) != 0:
            print('已识别棋盘,像素坐标为：')
            print(chessboard_positions)
            print(chessboard_status)
            cv2.imshow('chessboard', img_getChessBoard)
        else:
            print('棋盘识别中...')
    else:
        # 无论执行什么任务，按下按钮后先识别可抓取的棋子位置
        if process_status == 3:
            getChessPositions(img.copy(), chessboard_contour, color=False) # 识别黑色棋子
            black_chess_positions = chess_positions
            print('识别黑子，坐标为', black_chess_positions)
            getChessPositions(img.copy(), chessboard_contour, color=True) # 识别白色棋子
            white_chess_positions = chess_positions
            print('识别白子，坐标为', white_chess_positions)
        elif obj_chess == 1:
            getChessPositions(img, chessboard_contour, color=False) # 识别黑色棋子
            print('识别黑子，坐标为', chess_positions)
        elif obj_chess == 2:
            getChessPositions(img, chessboard_contour, color=True) # 识别白色棋子
            print('识别白子，坐标为', chess_positions)

        # 执行基本抓取放置操作
        if process_status == 1:
            # obj_coordinate = (2,2)
            # sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标

            if len(chess_positions) != 0:
                print('棋子像素位置为：', chess_positions[0])
                obj_coordinate = getActualCoordinates(chess_positions[0], matrix)
                sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
            else:   # 重新识别棋子!!!
                print('识别棋子...', obj_chess)
                continue
            print('发送抓取命令，抓取坐标为：', obj_coordinate)

            # 串口等待确认
            while True:
                ret, data = sc.uart_read(timeout=True)
                if ret and data[0] == b'\x03':
                    print('对方确认收到')
                    break
                else:
                    print('*********************************************对方未确认，重发')
                    sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标

            # 串口等待抓取结束
            while True:
                ret, data = sc.uart_read()
                if ret and data[0] == b'\x04':
                    print('抓取完成')
                    time.sleep(0.5)
                    # cv2.waitKey(0)
                    obj_coordinate = getActualCoordinates(chessboard_positions[obj_chess_board-1], matrix)
                    sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
                    print('发送放置命令，放置坐标为：', chessboard_positions[obj_chess_board-1], obj_coordinate)
                    break

            # 串口等待确认
            while True:
                ret, data = sc.uart_read(timeout=True)
                # 放置完成 重置相关变量并等待下次启动指令
                if ret and data[0] == b'\x03':
                    print('对方确认收到')
                    print('认定放置完成，任务结束！')
                    wait_to_begin = True
                    process_status = 0
                    chessboard_positions = []
                    chess_positions = []
                    chessboard_status = []
                    obj_chess = 0
                    obj_chess_board = 0
                    break
                else:
                    print('*********************************************对方未确认，重发')
                    sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
        elif process_status == 2:
            obj_coord = detectIllegalMove()
            if obj_coord is None:
                print('没有非法移动')
                playGame(matrix)
            else:
                print('存在非法移动')
                # 机器纠正人类
                obj_coordinate = getActualCoordinates(chessboard_positions[obj_coord[1]-1], matrix)
                print('命令抓取，抓取坐标为', obj_coordinate)
                sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标

                # 串口等待确认
                while True:
                    ret, data = sc.uart_read(timeout=True)
                    if ret and data[0] == b'\x03':
                        print('对方确认收到')
                        break
                    else:
                        print('*********************************************对方未确认，重发')
                        sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                # 串口等待抓取结束
                while True:
                    ret, data = sc.uart_read()
                    if ret and data[0] == b'\x04':
                        print('抓取完成')
                        time.sleep(0.5)
                        # cv2.waitKey(0)
                        obj_coordinate = getActualCoordinates(chessboard_positions[obj_coord[0]-1], matrix)
                        sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
                        print('发送放置命令，放置坐标为：', chessboard_positions[obj_coord[0]-1], obj_coordinate)
                        break

                # 串口等待确认
                while True:
                    ret, data = sc.uart_read(timeout=True)
                    # 放置完成 重置相关变量并等待下次启动指令
                    if ret and data[0] == b'\x03':
                        print('对方确认收到，默认先手放置完成！')
                        wait_to_begin = True
                        chessboard_positions = []
                        chess_positions = []
                        chessboard_status = []
                        obj_chess_board = 0
                        break
                    else:
                        print('*********************************************对方未确认，重发')
                        sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
        elif process_status == 3:
            # 执行此任务时，只取一帧，所以不需要出去此循环
            index = 0
            # while index < 10:
            for chess_position in white_chess_positions:
                obj_coordinate = getActualCoordinates(chess_position, matrix)
                print('命令抓取，抓取坐标为', obj_coordinate)
                sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                # 串口等待确认
                while True:
                    ret, data = sc.uart_read(timeout=True)
                    if ret and data[0] == b'\x03':
                        print('对方确认收到')
                        break
                    else:
                        print('*********************************************对方未确认，重发')
                        sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                # 串口等待抓取结束
                while True:
                    ret, data = sc.uart_read()
                    if ret and data[0] == b'\x04':
                        print('抓取完成')
                        time.sleep(0.5)
                        # cv2.waitKey(0)
                        obj_coordinate = predefined_white_chess_position[index]
                        sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
                        print('发送放置命令，放置坐标为：', obj_coordinate)
                        break

                # 串口等待确认
                while True:
                    ret, data = sc.uart_read(timeout=True)
                    # 放置完成 重置相关变量并等待下次启动指令
                    if ret and data[0] == b'\x03':
                        print('对方确认收到')
                        # time.sleep(10)
                        # index += 1
                        break
                    else:
                        print('*********************************************对方未确认，重发')
                        sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                # 串口等待放置结束
                while True:
                    ret, data = sc.uart_read()
                    if ret and data[0] == b'\x04':
                        index += 1
                        print('放置完成')
                        time.sleep(0.5)
                        break
                        # time.sleep(0.5)
            index = 0
            for i, status in enumerate(chessboard_status):
                # 放回白色
                if status == 2:
                    obj_coordinate = getActualCoordinates(chessboard_positions[i], matrix)
                    print('命令抓取，抓取坐标为', obj_coordinate)
                    sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                    # 串口等待确认
                    while True:
                        ret, data = sc.uart_read(timeout=True)
                        if ret and data[0] == b'\x03':
                            print('对方确认收到')
                            break
                        else:
                            print('*********************************************对方未确认，重发')
                            sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                    # 串口等待抓取结束
                    while True:
                        ret, data = sc.uart_read()
                        if ret and data[0] == b'\x04':
                            print('抓取完成')
                            time.sleep(0.5)
                            # cv2.waitKey(0)
                            obj_coordinate = predefined_white_chess_position[4-index]
                            sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
                            print('发送放置命令，放置坐标为：', obj_coordinate)
                            break

                    # 串口等待确认
                    while True:
                        ret, data = sc.uart_read(timeout=True)
                        if ret and data[0] == b'\x03':
                            print('对方确认收到！')
                            # time.sleep(10)
                            # index += 1
                            break
                        else:
                            print('*********************************************对方未确认，重发')
                            sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                    # 串口等待放置结束
                    while True:
                        ret, data = sc.uart_read()
                        if ret and data[0] == b'\x04':
                            index += 1
                            print('放置完成')
                            time.sleep(0.5)
                            break
            index = 0
            for chess_position in black_chess_positions:
                obj_coordinate = getActualCoordinates(chess_position, matrix)
                print('命令抓取，抓取坐标为', obj_coordinate)
                sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                # 串口等待确认
                while True:
                    ret, data = sc.uart_read(timeout=True)
                    if ret and data[0] == b'\x03':
                        print('对方确认收到')
                        break
                    else:
                        print('*********************************************对方未确认，重发')
                        sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                # 串口等待抓取结束
                while True:
                    ret, data = sc.uart_read()
                    if ret and data[0] == b'\x04':
                        print('抓取完成')
                        time.sleep(0.5)
                        # cv2.waitKey(0)
                        obj_coordinate = predefined_black_chess_position[index]
                        sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
                        print('发送放置命令，放置坐标为：', obj_coordinate)
                        break

                # 串口等待确认
                while True:
                    ret, data = sc.uart_read(timeout=True)
                    if ret and data[0] == b'\x03':
                        print('对方确认收到')
                        # time.sleep(10)
                        # index += 1
                        break
                    else:
                        print('*********************************************对方未确认，重发')
                        sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                # 串口等待放置结束
                while True:
                    ret, data = sc.uart_read()
                    if ret and data[0] == b'\x04':
                        index += 1
                        print('放置完成')
                        time.sleep(0.5)
                        break
            index = 0
            for i, status in enumerate(chessboard_status):
                # 放回黑色
                if status == 1:
                    obj_coordinate = getActualCoordinates(chessboard_positions[i], matrix)
                    print('命令抓取，抓取坐标为', obj_coordinate)
                    sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                    # 串口等待确认
                    while True:
                        ret, data = sc.uart_read(timeout=True)
                        if ret and data[0] == b'\x03':
                            print('对方确认收到')
                            break
                        else:
                            print('*********************************************对方未确认，重发')
                            sc.send_command(1, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                    # 串口等待抓取结束
                    while True:
                        ret, data = sc.uart_read()
                        if ret and data[0] == b'\x04':
                            print('抓取完成')
                            time.sleep(0.5)
                            # cv2.waitKey(0)
                            obj_coordinate = predefined_black_chess_position[4-index]
                            sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送放置坐标
                            print('发送放置命令，放置坐标为：', obj_coordinate)
                            break

                    # 串口等待确认
                    while True:
                        ret, data = sc.uart_read(timeout=True)
                        if ret and data[0] == b'\x03':
                            print('对方确认收到')
                            # time.sleep(10)
                            # index += 1
                            break
                        else:
                            print('*********************************************对方未确认，重发')
                            sc.send_command(2, obj_coordinate[0], obj_coordinate[1])    # 发送抓取坐标
                        # 串口等待放置结束
                    while True:
                        ret, data = sc.uart_read()
                        if ret and data[0] == b'\x04':
                            index += 1
                            print('放置完成')
                            time.sleep(0.5)
                            break
            wait_to_begin = True
            process_status = 0
            chessboard_positions = []
            chess_positions = []
            chessboard_status = []
            prev_chessboard_status = []
            obj_chess = 0
            obj_chess_board = 0
    cv2.imshow('origin', img)
    key = cv2.waitKey(1)
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
# serial_port.close()