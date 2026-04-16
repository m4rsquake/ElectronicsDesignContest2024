#ifndef __FFT_H__
#define __FFT_H__
 
#include <math.h>
 
#define IFFT_RESULT(x)	(data_of_N_FFT[x].real/N_FFT)
 
#define PI  3.14159265358979323846264338327950288419716939937510	//圆周率，50位小数 
#define PI2 6.28318530717958647692528676655900576839433879875021
#define N_FFT			64		//傅里叶变换的点数 
#define M_of_N_FFT		6			//蝶形运算的级数，N = 2^M 
#define Npart2_of_N_FFT	32			//创建正弦函数表时取PI的1/2 
#define Npart4_of_N_FFT	16			//创建正弦函数表时取PI的1/4 
 
typedef float ElemType;		//原始数据序列的数据类型,可以在这里设置
 
typedef struct				//定义复数结构体 
{
	ElemType real,imag;
}complex_of_N_FFT,*ptr_complex_of_N_FFT;
 

extern xdata complex_of_N_FFT data_of_N_FFT[N_FFT];			//定义存储单元，原始数据与负数结果均使用之 
//extern xdata ElemType SIN_TABLE_of_N_FFT[Npart4_of_N_FFT+1];
extern xdata complex_of_N_FFT Result_of_N_FFT[N_FFT];			//定义存储单元，存放计算后的幅值及相位角
 
//创建正弦函数表 
//extern void CREATE_SIN_TABLE(void);
//8点采样
//extern float code SIN_TABLE_of_N_FFT[3];
////16点采样
//extern float code SIN_TABLE_of_N_FFT[5];
////32点采样
//extern float code SIN_TABLE_of_N_FFT[9];
//64点采样
extern float code SIN_TABLE_of_N_FFT[17];
////128点采样
//extern float code SIN_TABLE_of_N_FFT[33];
////256点采样
//extern float code SIN_TABLE_of_N_FFT[65];

ElemType Sin_find(ElemType x);
ElemType Cos_find(ElemType x);
//变址 
void ChangeSeat(complex_of_N_FFT *DataInput);
//FFT运算函数 
extern void FFT(void);
//初始化FFT程序 
//extern void Init_FFT(void);
//结束 FFT运算，释放相关内存 
void Close_FFT(void);
//计算幅值
extern void Result(void); 
#endif

