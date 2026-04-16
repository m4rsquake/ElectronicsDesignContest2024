#此demo用于顶部摄像头的识别棋盘的功能测试

import cv2
import numpy as np

import time
import math

import config
import utlis


cap = cv2.VideoCapture(config.cam2)

# 标定纸片的实际尺寸（毫米）
square_size_mm = 98

while True:
    res, img = cap.read()
    img = img[:,280:1000]
    if not res:
        print('cap error!')
        break

    imgContours, conts = utlis.getContours(img, minArea=20000, filter=4, showCanny=False, draw=True)

    if len(conts) != 0:
        cont = conts[0]
        cv2.polylines(imgContours, [cont[2]], True, (0, 255, 0), 2)
        nPoints = utlis.reorder(cont[2])

        # 透视变换
        pts1 = np.float32(nPoints)
        pts2 = np.float32([[0, 0], [square_size_mm, 0], [0, square_size_mm], [square_size_mm, square_size_mm]])
        matrix = cv2.getPerspectiveTransform(pts1, pts2)
        imgWarp = cv2.warpPerspective(img, matrix, (square_size_mm, square_size_mm))
        cv2.imshow('imgWarp', imgWarp)

        # 图像中的宽高（像素）
        wP = round((utlis.findDis(nPoints[0][0],nPoints[1][0])),1)
        hP = round((utlis.findDis(nPoints[0][0],nPoints[2][0])),1)


        # # 计算每个像素对应的毫米数
        pixel_per_mm_x = wP / square_size_mm
        pixel_per_mm_y = hP / square_size_mm

        print(pixel_per_mm_x, pixel_per_mm_y)

        # 计算棋盘格坐标
        chessboard_positions = []
        for i in range(3):
            for j in range(3):
                center_x = (j * (square_size_mm / 3) + (square_size_mm / 6))
                center_y = (i * (square_size_mm / 3) + (square_size_mm / 6))
                chessboard_positions.append((int(center_x), int(center_y)))
        print(chessboard_positions)
        # 将中心点转换回原始图像坐标
        chessboard_positions_origin = []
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
                    # print(chessboard_positions_origin)

    # img = cv2.resize(img, (0, 0), None, 0.6, 0.6)
    cv2.imshow('original', img)


    key = cv2.waitKey(1)
    if key == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
