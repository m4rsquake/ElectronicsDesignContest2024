#include "stc8a8k64d4.h"
#include <intrins.h>	//汇编代码
/********头文件*********/
#include "config.h"
#include "portinit.h"
#include "oled.h"
#include "timer.h"
#include "steer.h"
#include "delay.h"
#include "uart.h"
#include "intn.h"
/*********宏定义********/
//
//
/*********函数声明******/
void XH_Init(void)
{
	/*--------端口模式设置---------------*/
	/*  PxM1  PxM0       模式            */
	/*    0     0     准双向口(弱上拉)   */
	/*    0     1     强推挽输出         */
	/*    1     0     高阻输入           */
	/*    1     1     开漏输出   				 */
	/*---------------------------	-------*/
	P1M1 = 0x00;P1M0 = 0xff;
	P2M1 = 0x00;P2M0 = 0xff;
	P0M1 = 0x00;P0M0 = 0xff;		//将P0设置为强推挽输出
	
	P3M1 &=0xfb;P3M0 &=0xfb;		//将P3.2设置为准双向口
		// 清除P1M0中P1.7的位，通常设置为0以选择输入模式  
	P1M0 &= ~(1 << 7);  
	// 设置P1M1中P1.7的位，通常设置为1以选择高阻输入模式  
	P1M1 |= (1 << 7);
	P4M1 = 0x00;P4M0 = 0xff;		//将P4设置为强推挽输出
	
	P1M0 &=0xfe;P1M1&=0xfe;			//P1.0设置为准双向口	
	P1M0 &=0xfd;P1M1&=0xfd;			//P1.1设置为准双向口
	
	P1M1 &=0xef;P1M0|=0x10;   	//P1.4 P1.5强推挽输出
	P1M1 &=0xdf;P1M0|=0x20;
	
	//设置P0.7  P1.2  P1.3  P4.0为强推挽输出模式
	P0M1 &= 0x7f;P0M0 |= 0x80;
	P1M1 &= 0xfb;P1M0 |= 0x04;
	P1M1 &= 0xf7;P1M0 |= 0x08;
	P4M1 &= 0xfe;P4M0 |= 0x01;

	//设置P1.6  P4.4  P3.4  P4.1为准双向模式
	P1M1 &=0xbf;P1M0 &=0xbf;
	P4M1 &=0xef;P4M0 &=0xef;
	P3M1 &=0xef;P3M0 &=0xef;
	P4M1 &=0xfd;P4M0 &=0xfd;
	
	//设置P4.3  P0.4  P0.5  P0.6为强推挽输出模式
	P4M1 &= 0xf7;P4M0 |= 0x08;
	P0M1 &= 0xef;P0M0 |= 0x10;
	P0M1 &= 0xdf;P0M0 |= 0x20;
	P0M1 &= 0xbf;P0M0 |= 0x40;
	//设置P3.5 P3.3为强推挽输出（使能端）
	P3M1 &= 0xf7;P3M0 |= 0x08;
	P3M1 &= 0xdf;P3M0 |= 0x20;
	
	//设置P1.0  P1.4为准双向模式（限位开关）
	P1M1 &= 0xfe;P1M0 &= 0xfe;
	P1M1 &= 0xef;P1M0 &= 0xef;
	
}

// 7654 3210    10 11 12 13 14 15 
// 8421 8421     a  b  c  d  e  f
// 0000 0000

/********变量***********/
//X轴DM542两相四线直流电机
sbit PUL_X = P0^3;   //PWM信号控制引脚
sbit DIR_X = P0^2;   //方向

float Distance_X;    //运动距离（mm）
xdata long int SumOfPluse_X;    //脉冲数（Distance/5*1600*2）
xdata long int SumOfTime1_X=0;
bit flag_X=0;
xdata uchar Timer0OfX=0;

//Y轴DM542两相四线直流电机
sbit PUL_Y = P0^1;   //PWM信号控制引脚
sbit DIR_Y = P0^0;   //方向

float Distance_Y;    //运动距离（mm）
xdata long int SumOfPluse_Y;    //脉冲数（Distance/5*1600*2）
xdata long int SumOfTime1_Y=0;
bit flag_Y=0;
xdata uchar Timer0OfY=0;

//按键类
sbit F1 = P1 ^ 6;		
sbit F2 = P4 ^ 4;
sbit F3 = P3 ^ 4;		
sbit F4 = P4 ^ 1;
uchar UintOfChange=1; //按键控制指令顺序
uchar FlagOfChange=0; //指令确认执行标志
uchar GoalOfColor=0;  //目标旗子颜色  0-黑 1-白
uchar GoalOfNumberOfStation=0;//0无设置目标点  1-9 放置到对应格子  

//电磁铁类
sbit Electromagnet = P1 ^ 5;
//限位开关
sbit  UINT_Y= P1 ^ 0;
uchar FlagOfUnit_Y=0;
sbit  UINT_X= P1 ^ 4;
uchar FlagOfUnit_X=0;

//控制标志位类
//其他
uchar FlagOfGoalOfObject=0;  //0-未指定目标  1-棋子  2-放置方格
uchar FlagOfReturn=0;//0-不返回  1-返回
//X轴
uchar FlagOfCommandOfX=0;//X轴控制标志位
uchar Diration_X;//X轴方向控制标志位-1正方向 2-负方向
xdata float Parameter_X;//X轴运动距离参数
uchar FlagOfFinishOfX=0;//X轴运动完成标志位
xdata float Coordinate_Goal_X=0;//X轴目标坐标
xdata float Coordinate_Current_X=0;//X轴当前坐标
//Parameter_X = |Coordinate_Goal_X - Coordinate_Current_X|
//Diration_X=1(Parameter_X>0)  =2(Parameter_X<0)

//Y轴
//控制标志位类
uchar FlagOfCommandOfY=0;//X轴控制标志位
uchar Diration_Y;//X轴方向控制标志位-1后退 2-前进
xdata float Parameter_Y;//X轴运动距离参数
uchar FlagOfFinishOfY=0;//X轴运动完成标志位
xdata float Coordinate_Goal_Y=0;//Y轴目标坐标
xdata float Coordinate_Current_Y=0;//Y轴当前坐标
//Parameter_Y = |Coordinate_Goal_Y - Coordinate_Current_Y|
//Diration_Y=1(Parameter_Y>0)  =2(Parameter_Y<0)

//串口握手标志
uchar FlagOfYES=0;
uchar	FlagOfReach=0;

//过程变量
uchar FlagOfProcess=0;   //抓取1  放置过程2  捣乱3  空闲0  5启动完成（按下F1）
uchar FlagOfFinishCrash=0;//抓取完成标志位

//计时器
uchar CountOf1s=0;
uchar Timers=0;
uchar FlagOfClock=0;  //=1计时中  =0不计时

uchar FlagOffinish_X_QZ=0;
uchar FlagOffinish_X_QG=0;
uchar FlagOffinish_Y_QZ=0;
uchar FlagOffinish_Y_QG=0;
uchar FlagOffinish_X_Back=0;
uchar FlagOffinish_Y_Back=0;

uchar FlagOfX_1=0;
uchar FlagOfX_2=0;
uchar FlagOfY_1=0;
uchar FlagOfY_2=0;

uchar FlagOfBack=0;
uchar	FlagOfX_3=0;
uchar FlagOfY_3=0;
//调试参数
uchar Degrees=90; 
uchar UintOfBlack0fNum=1;
//LED灯亮指示
sbit LED = P3^5;
uchar FlagOfStartOf4or5=0;

//扩展功能
uchar FlagOfOther=0;
/*******外部中断（A）*******/
void INT0_A(void) interrupt 0
{

}
/*****定时器0中断-控制X、Y轴运动*****/
void timer0(void) interrupt 1  //编码器电机控制
{		
	//X轴控制
	if(SumOfTime1_X<=SumOfPluse_X) //SumOfPluse  200  1600
	{
		SumOfTime1_X++;
		if(flag_X)
		{
			PUL_X = 1;
			flag_X = ~flag_X;
		}
		else
		{
			PUL_X = 0;
			flag_X = ~flag_X;
		}
	}
	else if(SumOfTime1_X==(SumOfPluse_X+1))
	{
		SumOfTime1_X++;
		FlagOfFinishOfX=1;  //X移动达到指定位置完成
		if(FlagOfX_1==1)
		{
			FlagOfX_1=0;
			FlagOffinish_X_QZ=1;
		}
		if(FlagOfX_2==1)
		{
			FlagOfX_2=0;
			FlagOffinish_X_QG=1;
		}
//		if(FlagOfX_3==1)
//		{
//			FlagOfX_3=0;
//			FlagOffinish_X_Back=1;
//		}
		
			
	}
	
	
}
/*******定时器3控制主横杆差速*********/
void timer3(void) interrupt 19
{
	CountOf1s++;
	if(CountOf1s>=200)
	{
		CountOf1s=0;
		if(FlagOfClock==1)
		{
			Timers++;
			OLED_ShowString(1,5,"Times:",16);
			OLED_ShowNum(55,5,Timers,2,16);
			OLED_ShowString(75,5,"s",16);
		}
		else
		{
			Timers=0;
		}
	
	}
	
	AUXINTIF &= ~0x02; //清除中断标志位
	
}

/****定时器1控制转盘转速*****/
void timer1(void) interrupt 3
{
	//Y轴控制
	if(SumOfTime1_Y<=SumOfPluse_Y) //SumOfPluse  200  1600
	{
		SumOfTime1_Y++;
		if(flag_Y)
		{
			PUL_Y = 1;
			flag_Y = ~flag_Y;
		}
		else
		{
			PUL_Y = 0;
			flag_Y = ~flag_Y;
		}
	}
	else if(SumOfTime1_Y==(SumOfPluse_Y+1))
	{
		SumOfTime1_Y++;
		FlagOfFinishOfY=1;  //Y移动达到指定位置完成
		if(FlagOfY_1==1)
		{
			FlagOfY_1=0;
			FlagOffinish_Y_QZ=1;
		}
		if(FlagOfY_2==1)
		{
			FlagOfY_2=0;
			FlagOffinish_Y_QG=1;
		}
//		if(FlagOfY_3==1)
//		{
//			FlagOfY_3=0;
//			FlagOffinish_Y_Back=1;
//		}
		
	}

}
/***************************自定义函数************************************/


/***************************菜单显示**************************************/
void ShowOfUint(void)
{
	switch(GoalOfColor)
	{
		case 0:OLED_ShowString(1,2,"Black",16);break;//执黑棋
		case 1:OLED_ShowString(1,2,"Write",16);break;//执白棋
		default:break;
	}
	OLED_ShowString(60,2,"COM:",16);
	OLED_ShowNum(95,2,UintOfChange,2,16);
//	OLED_ShowNum(70,0,Degrees,3,16);
	OLED_ShowNum(70,0,UintOfBlack0fNum,3,16);
	
}


/*************************Y轴运动到原点（限位开关）*****************/
void ControlOfUnit_Y(void)
{
		if(FlagOfUnit_Y==1)
		{
			if(UINT_Y==0)  //到达开关点
			{
				FlagOfUnit_Y=0;
				if(FlagOfY_3==1)
				{
					FlagOfY_3=0;
					FlagOffinish_Y_Back=1;
				}
		
				DIR_Y = 0; //  到达开关点向外移动1mm
				_nop_();
				Distance_Y=5; //运动距离
				SumOfPluse_Y = Distance_Y*80;//参数，待调
				//Distance_Y=0;
				SumOfTime1_Y=0;
				//PUL_Y = 0;	
				
			}
			else if(UINT_Y==1)  //未到达开关处
			{
				DIR_Y = 1; //  Diration_Y=1 向正方向运动(目标坐标距离-现坐标>0) //负方向
				_nop_();
				Distance_Y=1; //运动距离
				SumOfPluse_Y = Distance_Y*80;//参数，待调
				//Distance_Y=0;
				SumOfTime1_Y=0;
				//PUL_Y = 0;	
			}	
	}
}

/*************************X轴运动到原点（限位开关）*****************/
void ControlOfUnit_X(void)
{
		if(FlagOfUnit_X==1)
		{
			if(UINT_X==0)  //到达开关点
			{
				FlagOfUnit_X=0;
				if(FlagOfX_3==1)
				{
					FlagOfX_3=0;
					FlagOffinish_X_Back=1;
				}
				
				DIR_X = 1; //  到达开关点向外移动1mm
				_nop_();
				Distance_X=1; //运动距离
				SumOfPluse_X = Distance_X*80;//参数，待调
				//Distance_X=0;
				SumOfTime1_X=0;
				//PUL_X = 0;	
				
			}
			else if(UINT_X==1)  //未到达开关处
			{
				DIR_X = 0; //  Diration_Y=1 向正方向运动(目标坐标距离-现坐标>0) //负方向
				_nop_();
				Distance_X=1; //运动距离
				SumOfPluse_X = Distance_X*80;//参数，待调
				//Distance_X=0;
				SumOfTime1_X=0;
				//PUL_X = 0;	
			}	
	}
}
	

/**********************按键指令控制（表）****************************/
void ControlOfZL(void)
{
	if(FlagOfChange==1)
	{
		FlagOfChange=0;
		switch(UintOfChange)
		{
			case 1:  //串口发送数据给摄像头——放置目标旗子到第1格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x01);//放至格子1
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;
				
			case 2:  //串口发送数据给摄像头——放置目标旗子到第2格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x02);//放至格子3
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;
				
			case 3:   //串口发送数据给摄像头——放置目标旗子到第3格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x03);//放至格子3
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;	
			
			case 4:  	//串口发送数据给摄像头——放置目标旗子到第4格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x04);//放至格子4
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;
				
			case 5:   //串口发送数据给摄像头——放置目标旗子到第5格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x05);//放至格子5
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;
				
			case 6:  	//串口发送数据给摄像头——放置目标旗子到第6格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x06);//放至格子6
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;
				
			case 7:   //串口发送数据给摄像头——放置目标旗子到第7格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x07);//放至格子7
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;	
						
			case 8:  	//串口发送数据给摄像头——放置目标旗子到第8格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x08);//放至格子8
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;

			case 9:   //串口发送数据给摄像头——放置目标旗子到第9格
				UART1_SendByte(0xaa);
				UART1_SendByte(0x01);//对应要求23,放置棋子后不返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);break;//执黑棋
					case 1:UART1_SendByte(0x02);break;//执白棋
					default:break;
				}
				UART1_SendByte(0x09);//放至格子9
				UART1_SendByte(0x55);
				FlagOfReturn=0;//不返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfOther=0;
				break;
				
			case 10:   //串口发送数据给摄像头——执黑棋先行/执白棋后手——无目标值
				UART1_SendByte(0xaa);
				UART1_SendByte(0x02);//对应要求45,放置棋子后返回
				switch(GoalOfColor)
				{
					case 0:UART1_SendByte(0x01);UART1_SendByte(UintOfBlack0fNum);break;//执黑棋先行
					case 1:UART1_SendByte(0x02);UART1_SendByte(0x00);//无目标格子break;//执白棋后手
					default:break;
				}
				
				UART1_SendByte(0x55);
				FlagOfReturn=1;//返回
				Timers=0;
				FlagOfClock=1;//开始计时
				FlagOfStartOf4or5=1;//点亮LED
				FlagOfOther=0;
				break;
				
			case 11:   	//控制X,Y回限位开关处		
				Coordinate_Current_X=206;
				Coordinate_Current_Y=211;
				FlagOfUnit_X=1;
				FlagOfUnit_Y=1;
				FlagOfOther=0;
				break;
			case 12:   	//控制X,Y回限位开关处		
					UART1_SendByte(0xaa);
					UART1_SendByte(0x05);//对应要求23,放置棋子后不返回
					UART1_SendByte(0x00);
					UART1_SendByte(0x00);
					UART1_SendByte(0x55);
					FlagOfOther=1;
			
				break;

			default:break;
		}
		ShowOfUint();
	}
}

/****X轴控制（方向+距离）******/
void CommandOfX(void)  //2前进 1后退
{
	if(FlagOfCommandOfX==1)
	{
		FlagOfCommandOfX=0;
		
		if(Diration_X==1)  
		{
			DIR_X = 0; //  Diration_X=1 向正方向运动(目标坐标距离-现坐标>0) 
		}
		else if(Diration_X==2)
		{
			DIR_X = 1; //  Diration_X=2 向负方向运动(目标坐标距离-现坐标<0) 
		}
		_nop_();
		Distance_X=Parameter_X; //运动距离
		Parameter_X=0;
		SumOfPluse_X = Distance_X*80;//参数，待调
		Distance_X=0;
		SumOfTime1_X=0;
		PUL_X = 0;	

	}
}


/****Y轴控制（方向+距离）******/
void CommandOfY(void)  
{
	if(FlagOfCommandOfY==1)
	{
		FlagOfCommandOfY=0;
		
		if(Diration_Y==1)  
		{
			DIR_Y = 1; //  Diration_Y=1 向正方向运动(目标坐标距离-现坐标>0) 
		}
		else if(Diration_Y==2)
		{
			DIR_Y = 0; //  Diration_Y=2 向负方向运动(目标坐标距离-现坐标<0) 
		}
		_nop_();
		Distance_Y=Parameter_Y; //运动距离
		Parameter_Y=0;
		SumOfPluse_Y = Distance_Y*80;//参数，待调
		Distance_Y=0;
		SumOfTime1_Y=0;
		PUL_Y = 0;	
	}
}

//拾取(电磁铁吸合)棋子+舵机向上抬升+串口发送动作完成指令（摄像头"工作"）
void ControlOfCapture(void)
{
	if((FlagOffinish_Y_QZ==1)&&(FlagOffinish_X_QZ==1))//控制对象为棋子&&X轴运动完成&&Y轴运动完成
	{
		FlagOffinish_Y_QZ=0;
		FlagOffinish_X_QZ=0;
		FlagOfGoalOfObject=0;//清除控制对象
		Delay_1ms(500);
		//控制电磁铁吸合
		Electromagnet=1;//0松开  1吸合
		Delay_1ms(3000);
		//控制舵机向上抬升
		Degrees=65;  //40
		setPWM1(Degrees);//停放状态
		setPWM0(Degrees);//停放状态
		Delay_1ms(500);

//			//发送串口确认完成（摄像头"工作"）
			UART1_SendByte(0xaa);
			UART1_SendByte(0x04);
			UART1_SendByte(0x00);
			UART1_SendByte(0x00);
			UART1_SendByte(0x55);

//		FlagOfClock=0;//结束计时
	}
}

//放置(电磁铁释放)棋子+舵机向下转动+串口发送动作完成指令（摄像头"工作"）
void ControlOfRelease(void)
{
	if((FlagOffinish_Y_QG==1)&&(FlagOffinish_X_QG==1))//控制对象为格子&&X轴运动完成&&Y轴运动完成
	{
		FlagOffinish_Y_QG=0;
		FlagOffinish_X_QG=0;
		FlagOfGoalOfObject=0;//清除控制对象
		Delay_1ms(1000);
		//控制舵机向下转动
		Degrees=170;
		setPWM1(Degrees);//停放状态
		setPWM0(Degrees);//停放状态
		Delay_1ms(6000);
		//控制电磁铁释放
		Electromagnet=0;//0松开  1吸合
		Delay_1ms(1000);
		
		if(FlagOfOther==0)
		{
			FlagOfBack=1;//控制回原点
//			FlagOfClock=0;//结束计时
//			FlagOfStartOf4or5=0;
		}
		else
		{
				UART1_SendByte(0xaa);
				UART1_SendByte(0x04);
				UART1_SendByte(0x00);
				UART1_SendByte(0x00);
				UART1_SendByte(0x55);
		}
		FlagOfClock=0;//结束计时
		FlagOfStartOf4or5=0;
	}

}


//爪子移动回原始点（-50，-50）
void ControlOfBack(void)
{
	if(FlagOfBack==1)
	{
		FlagOfBack=0;
		//状态标志位置1
		FlagOfX_3=1;
		FlagOfY_3=1;
		//坐标更新
		Coordinate_Goal_X = 207; //读取目标X轴坐标
		Coordinate_Goal_Y = 211; //读取目标Y轴坐标
		Coordinate_Current_X = Coordinate_Goal_X;//更新X轴坐标
		Coordinate_Current_Y = Coordinate_Goal_Y;//更新X轴坐标
		//控制X,Y回限位开关处
		FlagOfUnit_X=1;
		FlagOfUnit_Y=1;

	}


}

//回到原始点后，需要发送的串口信息
void ControlOfUartAfterBack(void)
{
	if((FlagOffinish_Y_Back==1)&&(FlagOffinish_X_Back==1))//X轴运动完成&&Y轴运动完成
	{
		FlagOffinish_Y_Back=0;
		FlagOffinish_X_Back=0;
		
		if(FlagOfStartOf4or5==1)
		{FlagOfStartOf4or5=0;}

		//不返回则不发送信号
		FlagOfClock=0;//结束计时
		
	}


}

/*****************************串口信号控制**************************/
void ControlOfUart(void)
{
	/*******串口1-摄像头通信*******/
	switch(UART1_Data1)//目标对象
	{	
		case 1: //控制对象为棋子——到达指定地点后需要抓取棋子，然后舵机向上抬升
			FlagOfX_1=1;
			FlagOfY_1=1;
		
			UART1_Data1=0;//清除接收位
			//发送串口确认-摄像头“关闭”
			UART1_SendByte(0xaa);
			UART1_SendByte(0x03);
			UART1_SendByte(0x00);
			UART1_SendByte(0x00);
			UART1_SendByte(0x55);
			
			//串口数据处理：
			Coordinate_Goal_X = UART1_Data2; //读取目标X轴坐标
			UART1_Data2=0;
			Coordinate_Goal_Y = UART1_Data3; //读取目标Y轴坐标
			UART1_Data3=0;
		
			//X轴
			Parameter_X = Coordinate_Goal_X - Coordinate_Current_X;
			if(Parameter_X>=0)
			{
				Diration_X=1;//运动方向为正方向
			}
			else
			{
				Diration_X=2;//运动方向为负方向
				Parameter_X = -Parameter_X;//负数取绝对值
			}
			FlagOfFinishOfX=0;//X轴运动完成标志位
			Coordinate_Current_X = Coordinate_Goal_X;//更新X轴坐标
			FlagOfCommandOfX=1;//执行X轴运动控制函数
			
			//Y轴
			Parameter_Y = Coordinate_Goal_Y - Coordinate_Current_Y;
			if(Parameter_Y>=0)
			{
				Diration_Y=1;//运动方向为正方向
			}
			else
			{
				Diration_Y=2;//运动方向为负方向
				Parameter_Y = -Parameter_Y;//负数取绝对值
			}
			FlagOfFinishOfY=0;//Y轴运动完成标志位
			Coordinate_Current_Y = Coordinate_Goal_Y;//更新Y轴坐标
			FlagOfCommandOfY=1;//执行Y轴运动控制函数
			
			FlagOfGoalOfObject=1;//控制对象为棋子
			break;
			
		case 2: //控制对象为放置方格——到达指定地点后需要抓取棋子，然后舵机向上抬升
			FlagOfX_2=1;
			FlagOfY_2=1;

			UART1_Data1=0;//清除接收位
			//发送串口确认-摄像头“关闭”
			UART1_SendByte(0xaa);
			UART1_SendByte(0x03);
			UART1_SendByte(0x00);
			UART1_SendByte(0x00);
			UART1_SendByte(0x55);
			
			//串口数据处理：
			Coordinate_Goal_X = UART1_Data2; //读取目标X轴坐标
			UART1_Data2=0;
			Coordinate_Goal_Y = UART1_Data3; //读取目标Y轴坐标
			UART1_Data3=0;
		
			//X轴
			Parameter_X = Coordinate_Goal_X - Coordinate_Current_X;
			if(Parameter_X>=0)
			{
				Diration_X=1;//运动方向为正方向
			}
			else
			{
				Diration_X=2;//运动方向为负方向
				Parameter_X = -Parameter_X;//负数取绝对值
			}
			FlagOfFinishOfX=0;//X轴运动完成标志位
			Coordinate_Current_X = Coordinate_Goal_X;//更新X轴坐标
			FlagOfCommandOfX=1;//执行X轴运动控制函数
			
			//Y轴
			Parameter_Y = Coordinate_Goal_Y - Coordinate_Current_Y;
			if(Parameter_Y>=0)
			{
				Diration_Y=1;//运动方向为正方向
			}
			else
			{
				Diration_Y=2;//运动方向为负方向
				Parameter_Y = -(Parameter_Y);//负数取绝对值
			}
			FlagOfFinishOfY=0;//Y轴运动完成标志位
			Coordinate_Current_Y = Coordinate_Goal_Y;//更新Y轴坐标
			FlagOfCommandOfY=1;//执行Y轴运动控制函数
			FlagOfGoalOfObject=2;//控制对象为方格
			
			break;
		
		default:break;	
	}		
}

/*******************主函数*******************/
void main(void)
{ 
	Port_Init();
	XH_Init();
	PWM0_Init(); //上拉舵机
	
	INT0OfInit();
	UART_Init();//串口初始化
	
	initialTimer0_4();	//定时器初始化	
	Init_Time3();//定时器3初始化
	
	Degrees=170;
	setPWM1(Degrees);//停放状态
	setPWM0(Degrees);//停放状态
	
	
	OLED_Init();	//初始化OLED
	OLED_Clear();		
	OLED_ShowString(0,0,"START",24);
	//初始化显示计时时间
	OLED_ShowString(1,5,"Times:",16);
	OLED_ShowNum(55,5,Timers,2,16);
	OLED_ShowString(75,5,"s",16);
	
	//初始化X轴Y轴坐标点
	Coordinate_Current_X=207;
	Coordinate_Current_Y=211;
	
	DIR_Y = 0; //  Diration_Y=1 向正方向运动(目标坐标距离-现坐标>0) 
	_nop_();
	Distance_Y=0; //运动距离
	SumOfPluse_Y = Distance_Y*80+1;//参数，待调
	SumOfTime1_Y=0;
	PUL_Y = 0;	
	
	DIR_X = 0; //  Diration_Y=1 向正方向运动(目标坐标距离-现坐标>0) 
	_nop_();
	Distance_X=0; //运动距离
	SumOfPluse_X = Distance_X*80+1;//参数，待调
	SumOfTime1_X=0;
	PUL_X = 0;	
	
	LED=0;//LED灭
	
	Electromagnet=0;//0松开  1吸合

	/***指令标志位初始化****/
	
	ShowOfUint();//显示菜单
	EA = 1;	
	
	while( 1 ) 
	{  
		
		/****按键****/
		if(~F1)
		{
			Delay_1ms(15);   //设置目标对象为白棋or黑棋
			while(~F1);
			if(GoalOfColor==0)
			{
				GoalOfColor=1; //放置白棋
			}
			else
			{
				GoalOfColor=0; //放置黑旗
			}
			ShowOfUint();
			
		}
		if(~F2)
		{
			Delay_1ms(15);
			while(~F2);      //下一条指令
			UintOfChange++;
			if(UintOfChange==13){UintOfChange=1;}
			ShowOfUint();
		}
		if(~F3)
		{
			Delay_1ms(15);    //上一条指令
			while(~F3);
			UintOfBlack0fNum++;
//			UintOfChange--;
//			if(UintOfChange==0){UintOfChange=17;}
			if(UintOfBlack0fNum==10){UintOfBlack0fNum=1;}
			ShowOfUint();
		}
		if(~F4)
		{                  //指令确认并执行
			Delay_1ms(15);
			while(~F4);
			FlagOfChange=1;
		}
		
		/*****状态执行函数*****/
		ControlOfZL();//按键指令菜单
		CommandOfX();//X轴控制
		CommandOfY();//Y轴控制
		ControlOfCapture();//拾取(电磁铁吸合)棋子+舵机向上抬升+串口发送动作完成指令（摄像头"工作"）
		ControlOfRelease();//放置(电磁铁释放)棋子+舵机向下转动+串口发送动作完成指令（摄像头"工作"）
		ControlOfUart();//串口控制
		ControlOfBack();
		ControlOfUartAfterBack();
		ControlOfUnit_X();//X轴移到原点（限位开关处）
		ControlOfUnit_Y();//Y轴移到原点（限位开关处）
		
		//LED控制
		if(FlagOfStartOf4or5==1)
		{
			LED=0;//灭
		}
		else
		{
			LED=1;//亮
		}
		
		
	}
	
}




