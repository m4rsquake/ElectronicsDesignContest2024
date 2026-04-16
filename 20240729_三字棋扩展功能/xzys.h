//#ifndef __XZYS_H__
//#define __XZYS_H__
//#include <math.h>
//#include "uart.h"

//#define PI  3.14159265358979323846264338327950288419716939937510	//圆周率，50位小数 
//#define PI2 6.28318530717958647692528676655900576839433879875021
//#define N_FFTsecond			128						//傅里叶变换的点数 1024
//#define M_of_N_FFTsecond		7					//蝶形运算的级数，N = 2^M 10
//#define Npart2_of_N_FFTsecond	64			//创建正弦函数表时取PI的1/2 512
//#define Npart4_of_N_FFTsecond	32			//创建正弦函数表时取PI的1/4 256

////typedef float ElemType;					//原始数据序列的数据类型,可以在这里设置
//typedef struct									//定义复数结构体 
//{
//	float real,imag;
//}complex_of_N_FFTsecond,*ptr_complex_of_N_FFTsecond;

//extern complex_of_N_FFTsecond data_of_N_FFTsecond[N_FFT];			//定义存储单元，原始数据与负数结果均使用之 
//extern float xdata SIN_TABLE_of_N_FFTsecond[Npart4_of_N_FFT+1];


////创建正弦函数表 
//void CREATE_SIN_TABLEsecond(void)
//{
//	int xdata i=0; 
//	for(i=0; i<=Npart4_of_N_FFTsecond; i++)
//	{
//		SIN_TABLE_of_N_FFTsecond[i] = sin(PI*i/Npart2_of_N_FFTsecond);//SIN_TABLE[i] = sin(PI2*i/N);
//	}
//}
// 

//#endif