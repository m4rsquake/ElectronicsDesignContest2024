#此demo用于顶部摄像头的识别棋盘外棋子的功能测试

import cv2
import numpy as np
import utlis
import config

chessboard_positions = []
chessboard_status = []
scale = 4.25
wP = 980
hP = 980

cap = cv2.VideoCapture(config.cam2)
def getActualCoordinates(point, matrix):
    global scale

    (x, y) = point
    center = (360,490)
    max_correction_factor = 0.2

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
    lower_black = np.array([20, 0, 0])
    upper_black = np.array([165, 180, 150])
    lower_white = np.array([0, 0, 180])
    upper_white = np.array([180, 50, 255])
    mask_chess_white = cv2.inRange(hsv, lower_white, upper_white)
    mask_chess_black = cv2.inRange(hsv, lower_black, upper_black)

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
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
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

    cv2.imshow('origin_mask', mask_chess)
    # 对白色和黑色棋子掩码进行闭运算
    kernel = np.ones((9, 9), np.uint8)
    mask_chess = cv2.morphologyEx(mask_chess, cv2.MORPH_CLOSE, kernel)
    mask_chess = cv2.morphologyEx(mask_chess, cv2.MORPH_ERODE, kernel)
    cv2.imshow('mask', mask_chess)
    # 查找棋子的外轮廓
    contours_chess, _ = cv2.findContours(mask_chess, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # 提取棋子坐标
    chess_positions = []
    for contour in contours_chess:
        area = cv2.contourArea(contour)
        # print(area)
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
            cv2.circle(img, p, 20, (0,255,0), -1)
    cv2.imshow('q', img)

    # 按照x轴递减排序
    chess_positions = sorted(chess_positions, key=lambda pos: -pos[0])
while True:
    res, img = cap.read()
    # img = img[:,280:1000]
    # img = cv2.flip(img, 0)
    # img = cv2.flip(img, 1)
    cv2.circle(img, (640, 360), 5, (0, 0, 255), -1)
    img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)  # 逆时针旋转90度
    img = img[150:1100, :]

    if not res:
        print('cap error!')
        break

    chessboard_contour, matrix = getChessBoard(img.copy())
    if chessboard_contour is not None:
        getChessPositions(img, chessboard_contour, color=False) # 识别黑色棋子
        # getChessPositions(img, chessboard_contour, color=False) # 识别黑色棋子
        print('*******************************')
        for chess_position in chess_positions:
            print(getActualCoordinates(chess_position, matrix))
        # print('*******************************')
        # for chess_position in chess_positions:
        #     print(getActualCoordinates(chess_position, matrix))

    # if chessboard_contour is not None:
    
    #     gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    #     # 对于黑色棋子，使用阈值法
    #     _, mask_chess = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY_INV)
    #     # 对于白色棋子，使用阈值法
    #     # _, mask_chess = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
    #     # 对白色和黑色棋子掩码进行闭运算
    #     kernel = np.ones((9, 9), np.uint8)
    #     mask_chess = cv2.morphologyEx(mask_chess, cv2.MORPH_CLOSE, kernel)
    #     # kernel = np.ones((25, 25), np.uint8)
    #     mask_chess = cv2.morphologyEx(mask_chess, cv2.MORPH_ERODE, kernel)
    #     cv2.imshow('mas', mask_chess)

    #     # 查找棋子的外轮廓
    #     contours_chess, _ = cv2.findContours(mask_chess, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    #     # 提取棋子坐标
    #     chess_positions = []
    #     for contour in contours_chess:
    #         area = cv2.contourArea(contour)
    #         # print(area)
    #         if area > 3000:
    #             # 计算每个棋子的矩形边界框
    #             x, y, w, h = cv2.boundingRect(contour)
    #             # 计算棋子中心坐标
    #             center_x = x + w // 2
    #             center_y = y + h // 2
    #             # 检查棋子中心是否在棋盘轮廓内
    #             if cv2.pointPolygonTest(chessboard_contour, (center_x, center_y), False) <= 0:
    #                 chess_positions.append((center_x, center_y))

    #     # 按照y轴递增排序
    #     chess_positions = sorted(chess_positions, key=lambda pos: pos[1])

    #     for p in chess_positions:
    #         cv2.circle(img, p, 50, (0,255,0), -1)
    #     # 打印棋子的坐标
    #     print(chess_positions)

    # # img = cv2.resize(img, (0, 0), None, 0.6, 0.6)
    # cv2.imshow('original', img)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
