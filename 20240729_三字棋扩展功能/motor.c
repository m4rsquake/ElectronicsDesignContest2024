//用于控制电机
#include "stc8a8k64d4.h"
#include "config.h"
#include "motor.h"



u8 Car_Stop = 1;
char DutyRatioR = 0;  //0~128
char DutyRatioL = 0;
char DutyRatioFix;

