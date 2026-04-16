# 此程序用于摄像头标定位置
# 用法：将摄像头的四个边角对准

import cv2
import numpy as np
import config
import utlis
# 打开第一个摄像头
cap = cv2.VideoCapture(config.cam2)

square_size_mm =98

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
        print('scale为:', pixel_per_mm_x, pixel_per_mm_y, pixel_per_mm_x-pixel_per_mm_y)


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

while True:
    
    res, img = cap.read()
    img = cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)  # 逆时针旋转90度

    # img = cv2.flip(img, 0)
    # img = cv2.flip(img, 1)

    if not res:
        print('cap error!')
        break
    getChessBoardPositions(img)
    cv2.imshow('cap', img)

    key = cv2.waitKey(1)
    if key == ord('q'):
        break
cap.release()
cv2.destroyAllWindows()