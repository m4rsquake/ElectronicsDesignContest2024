#此demo用于顶部摄像头的识别棋盘上棋子的功能测试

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
def get_actual_coordinates(point, matrix):
    global scale

    (x, y) = point
    if np.linalg.matrix_rank(matrix) == 3:
        inv_matrix = np.linalg.inv(matrix)
    # Map pixel coordinates to actual coordinates in mm
    point = np.array([x, y, 1])
    actual_point = np.dot(matrix, point)
    actual_point /= actual_point[2]

    # Convert the coordinates from the chessboard's perspective to the camera's perspective
    camera_point = np.dot(inv_matrix, np.array([actual_point[0], actual_point[1], 1]))
    camera_point /= camera_point[2]
    # return (camera_point[0]/scale, camera_point[1]/scale)
    return (round(camera_point[0]/scale,0), round(camera_point[1]/scale,0))
def getChessBoard(img):
    global chessboard_positions
    global chessboard_status

    imgCopy = img.copy()
    imgContours, conts = utlis.getContours(img, minArea=20000, filter=4, showCanny=True, draw=True)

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

    # gray = cv2.cvtColor(imgCopy, cv2.COLOR_BGR2GRAY)
    # # 根据识别到的棋子位置更新棋盘状态
    # for (x, y) in chessboard_positions:
    #     print(gray[y, x])
    #     if gray[y, x] < 65:
    #         chessboard_status.append(1)
    #     elif gray[y, x] > 210:
    #         chessboard_status.append(2)
    #     else:
    #         chessboard_status.append(0) 

    hsv = cv2.cvtColor(imgCopy, cv2.COLOR_BGR2HSV)
    # lower_black = np.array([20, 0, 0])
    # upper_black = np.array([165, 180, 150])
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
while True:
    res, img = cap.read()
    cv2.circle(img, (640, 360), 5, (0, 0, 255), -1)
    img = cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)  # 逆时针旋转90度
    img = img[150:1100, :]

    # img = cv2.flip(img, 0)
    # img = cv2.flip(img, 1)

    if not res:
        print('cap error!')
        break

    if len(chessboard_positions) == 0:
        img_getChessBoard = img.copy()
        chessboard_contour, matrix = getChessBoard(img_getChessBoard)

        # if (1 in chessboard_status) is False:
        #     # 这种情况参数已经在首次命令给出，所以不需要进行任何操作
        #     print('我方起手！')
        if len(chessboard_positions) != 0:
            # print('已识别棋盘,像素坐标与实际坐标为：')
            print(chessboard_positions)
            # print(get_actual_coordinates(chessboard_positions[4][0], chessboard_positions[4][1], matrix))
            # print(get_actual_coordinates(chessboard_positions[1], matrix)[1]-get_actual_coordinates(chessboard_positions[7], matrix)[1])
            # print(get_actual_coordinates(chessboard_positions[5], matrix)[0]-get_actual_coordinates(chessboard_positions[3], matrix)[0])

            # print(get_actual_coordinates(chessboard_positions[0], matrix))
            print(get_actual_coordinates(chessboard_positions[4], matrix))
            # print(get_actual_coordinates(chessboard_positions[7], matrix))

            print(chessboard_status)
            cv2.imshow('chessboard', img_getChessBoard)

        else:
            print('棋盘识别中...')

    chessboard_positions = []
    chessboard_status = []
    cv2.imshow('original', img)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
